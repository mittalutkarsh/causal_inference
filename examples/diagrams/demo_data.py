"""Numbers for the three demo explainer diagrams. Every value a diagram shows is computed here and checked."""
import math
from pathlib import Path
import numpy as np

# ---------------------------------------------------------------- (a) one split, two scores
# 8 users, one feature (visits last week), label = renewed (1) or not (0). First boosting round: p = 0.5 for all,
# so log-loss gradient g = p - y = ±0.5 and curvature h = p(1 - p) = 0.25 per row.
VISITS = np.array([1, 2, 3, 5, 6, 8, 9, 12])
Y = np.array([0, 1, 1, 0, 0, 0, 0, 1])
P0 = 0.5; LAM = 1.0
G = P0 - Y; H = np.full(len(Y), P0 * (1 - P0))
N = len(Y)

def leaf_terms(s, lam=LAM):
    """Split before row s (rows [:s] left). Returns G, H, n per side."""
    return (G[:s].sum(), H[:s].sum(), s), (G[s:].sum(), H[s:].sum(), N - s)

def gbm_score(s):
    """Plain GBM fits each leaf to the mean residual: loss change ∝ -(G_L²/n_L + G_R²/n_R). Lower is better."""
    (gl, _, nl), (gr, _, nr) = leaf_terms(s); return -(gl ** 2 / nl + gr ** 2 / nr)

def xgb_score(s, lam=LAM):
    """XGBoost: -(G_L²/(H_L+λ) + G_R²/(H_R+λ)). Lower is better."""
    (gl, hl, _), (gr, hr, _) = leaf_terms(s); return -(gl ** 2 / (hl + lam) + gr ** 2 / (hr + lam))

SPLITS = list(range(1, N))
THRESH = {s: (VISITS[s - 1] + VISITS[s]) / 2 for s in SPLITS}
GBM = {s: gbm_score(s) for s in SPLITS}; XGB = {s: xgb_score(s) for s in SPLITS}
S_GBM = min(SPLITS, key=GBM.get); S_XGB = min(SPLITS, key=XGB.get)
assert S_GBM == 7 and S_XGB == 3                                    # the two rules disagree
assert sorted(GBM.values())[1] > GBM[S_GBM] and sorted(XGB.values())[1] > XGB[S_XGB]   # unique winners
# -G alone cannot rank splits: G_L + G_R is the parent's G for every split
assert len({round(leaf_terms(s)[0][0] + leaf_terms(s)[1][0], 12) for s in SPLITS}) == 1
# with λ = 0 the XGBoost score is 4 × the GBM score (h = 0.25 per row), so λ alone changes the choice
assert all(math.isclose(xgb_score(s, 0.0), 4 * gbm_score(s)) for s in SPLITS)
(GL3, HL3, NL3), (GR3, HR3, NR3) = leaf_terms(S_XGB); (GL7, HL7, NL7), (GR7, HR7, NR7) = leaf_terms(S_GBM)

# ---------------------------------------------------------------- (b) four features searched in parallel
FEATS = {"visits": VISITS,
         "tenure (months)": np.array([14, 3, 6, 20, 11, 25, 5, 4]),
         "support tickets": np.array([0, 3, 2, 1, 0, 1, 0, 2]),
         "discount (%)": np.array([0, 10, 5, 0, 5, 0, 0, 20])}

def best_split(x, lam=LAM):
    """Sort rows by x, scan every threshold between distinct values, return (gain, threshold, rows left)."""
    o = np.argsort(x, kind="stable"); xs, gs, hs = x[o], G[o], H[o]; Gt, Ht = gs.sum(), hs.sum(); best = None
    for s in range(1, N):
        if xs[s] == xs[s - 1]: continue
        gl, hl = gs[:s].sum(), hs[:s].sum(); gr, hr = Gt - gl, Ht - hl
        gain = 0.5 * (gl ** 2 / (hl + lam) + gr ** 2 / (hr + lam) - Gt ** 2 / (Ht + lam))
        if best is None or gain > best[0]: best = (gain, (xs[s - 1] + xs[s]) / 2, s)
    return best

LANES = {k: best_split(v) for k, v in FEATS.items()}
WINNER = max(LANES, key=lambda k: LANES[k][0])
assert sorted(g for g, _, _ in LANES.values())[-2] < LANES[WINNER][0] and WINNER == "support tickets"   # unique argmax
assert math.isclose(LANES["visits"][0], 0.5 * (-XGB[S_XGB] - (G.sum() ** 2) / (H.sum() + LAM)))   # same split as (a)

# ---------------------------------------------------------------- (c) learning rate, from the Math-for-ML example
import importlib.util   # noqa: E402  load the example's data.py by path (both folders have their own modules)
_spec = importlib.util.spec_from_file_location("mfm_data", Path(__file__).resolve().parents[1] / "math-for-ml" / "data.py")
mfm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(mfm)   # the example's own numbers: two users, 12 steps
TR_BAD = [t[3] for t in mfm.C["trB"]]; TR_OK = [t[3] for t in mfm.C["trG"]]
LR_BAD, LR_OK, LR_MAX, EIG_MAX = mfm.LR_BAD, mfm.LR_OK, mfm.C["lrmax"], mfm.C["eH2"][1]
assert LR_OK < LR_MAX < LR_BAD and math.isclose(LR_MAX, 2 / EIG_MAX)
assert all(b < a for a, b in zip(TR_OK, TR_OK[1:])) and not all(b < a for a, b in zip(TR_BAD, TR_BAD[1:]))
UPS_BAD = sum(b > a for a, b in zip(TR_BAD, TR_BAD[1:]))

f2 = lambda v: f"{v:.2f}".replace("-", "−")
f3 = lambda v: f"{v:.3f}".replace("-", "−")
