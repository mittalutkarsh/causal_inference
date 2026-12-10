import numpy as np, matplotlib.pyplot as plt, math
from engine import style as S
from engine import Fig, main_ax, plane, arrow, dot, cross, wrongbox, note, cells, blank_ax
from data import V, C, EM, SP, DS, DH, PEAK, UNI, Ps, Qs
from figs_common import roadmap

def f_coin():
    ks = np.arange(11); pk = [math.comb(10, k)/1024 for k in ks]
    caps = ["Toss a fair coin 10 times. How many heads?", f"Tempting: exactly 5. It is the most likely count, but P(5) = {V['p5']} = {V['p5d']}",
            "Probability is about the long run: over many sets of 10, the counts spread around 5"]
    def draw(fig, k):
        ax = fig.add_axes((0.08, 0.12, 0.56, 0.66)); ax.set_facecolor(S.PAPER); ax.grid(axis="y", color=S.GRID)
        if k == 0:
            ax.axis("off"); ax2 = blank_ax(fig, (0.08, 0.15, 0.6, 0.6), xr=(0, 10), yr=(0, 4))
            seq = "HTTHHTHTHH"
            for i, c in enumerate(seq):
                ax2.add_patch(plt.Circle((0.5+i, 2), 0.42, color=S.AMBER if c == "H" else S.GRAY)); ax2.text(0.5+i, 2, c, fontsize=24, ha="center", va="center", color="white", fontweight="bold")
            ax2.text(5, 0.8, "one run of 10 tosses: 6 heads", fontsize=22, ha="center", color=S.MUTED)
        else:
            cols = [S.AMBER if kk == 5 else S.BLUE for kk in ks]; ax.bar(ks, pk, color=cols); ax.set_xticks(ks); ax.set_xlabel("number of heads in 10 tosses", fontsize=20); ax.set_ylabel("probability", fontsize=20)
            ax.text(5, pk[5]+0.01, V['p5d'], fontsize=24, ha="center", color=S.AMBER, fontweight="bold")
            if k == 1: wrongbox(fig, 0.63, 0.55, "\"you will get 5\"", "only about 1 run in 4 gives exactly 5", w=0.35)
            if k == 2:
                ax2 = blank_ax(fig, (0.66, 0.2, 0.32, 0.55), xr=(0, 6), yr=(0, 6))
                ax2.text(0, 5, "P(5 heads) = 252 / 1024", fontsize=22); ax2.text(0, 4.0, "252 of the 1,024 equally", fontsize=20, color=S.MUTED); ax2.text(0, 3.4, "likely sequences", fontsize=20, color=S.MUTED)
    return Fig("fig-p4-01-coin", "What a probability promises", caps, draw,
               alt=f"Bar chart of the number of heads in 10 fair tosses; exactly 5 has probability {V['p5d']}.",
               caption=f"P(exactly 5 heads in 10) = {V['p5']} = {V['p5d']}. Probability describes the long run, not one run.")

def f_cond():
    rng = np.random.default_rng(3); idx = rng.permutation(EM)
    spam = np.zeros(EM, bool); spam[idx[:SP]] = True
    deal = np.zeros(EM, bool); deal[idx[:DS]] = True; deal[idx[SP:SP+DH]] = True
    gx, gy = np.meshgrid(np.arange(40), np.arange(25)); gx = gx.ravel(); gy = gy.ravel()
    caps = [f"1,000 emails. {SP} of them are spam (orange)", f"Keep only emails containing \"deal\": {DS+DH} remain",
            f"Of those {DS+DH}, {DS} are spam: P(spam | deal) = {DS}/{DS+DH} = {V['psd']}",
            f"Tempting: swap the bar. P(deal | spam) = {DS}/{SP} = {V['pds']} is a different question"]
    def draw(fig, k):
        ax = blank_ax(fig, (0.04, 0.08, 0.6, 0.74), xr=(-1, 40), yr=(-1, 25.5)); ax.set_aspect("equal")
        if k == 0:
            col = np.where(spam, S.AMBER, S.GRAY); ax.scatter(gx, gy, s=34, c=col)
        else:
            if k < 3: items = [("s", DS), ("h", DH)]; set_aside = EM-DS-DH; lab = "emails that contain \"deal\""
            else: items = [("sd", DS), ("sn", SP-DS)]; set_aside = EM-SP; lab = "spam emails"
            seq = [t for t, n in items for _ in range(n)]
            for i, t in enumerate(seq):
                cx_, cy_ = i % 20, 23 - (i // 20)*1.25
                if t in ("s", "sd"): ax.scatter([cx_], [cy_], s=70, color=S.AMBER)
                elif t == "h": ax.scatter([cx_], [cy_], s=70, color=S.GRAY)
                else: ax.scatter([cx_], [cy_], s=70, facecolors="none", edgecolors=S.AMBER, lw=1.8)
            ax.text(0, 23 - (len(seq)//20 + 1.2)*1.25, f"{len(seq)} {lab}  ·  the other {set_aside} set aside", fontsize=20, color=S.MUTED, va="center")
            if k == 3: ax.text(0, 23 - (len(seq)//20 + 2.4)*1.25, "filled = contains \"deal\",  hollow = does not", fontsize=18, color=S.MUTED, va="center")
        ax2 = blank_ax(fig, (0.66, 0.15, 0.32, 0.62), xr=(0, 6), yr=(0, 7))
        if k == 0: ax2.text(0, 6, f"P(spam) = {SP}/1000 = {V['p_s']}", fontsize=22)
        if k >= 1 and k < 3:
            ax2.text(0, 6, f"spam with \"deal\": {DS}", fontsize=22, color=S.AMBER); ax2.text(0, 5.2, f"ham with \"deal\": {DH}", fontsize=22, color=S.GRAY)
        if k == 2:
            ax2.text(0, 3.8, f"{DS} / ({DS} + {DH}) = {V['psd']}", fontsize=26, color=S.GREEN, fontweight="bold")
            ax2.text(0, 2.4, f"Bayes, same number:", fontsize=19, color=S.MUTED); ax2.text(0, 1.7, f"0.6·0.2 / (0.6·0.2 + 0.05·0.8) = {V['psd']}", fontsize=19, color=S.MUTED)
        if k == 3:
            ax2.text(0, 6, f"world = the {SP} spam emails", fontsize=22, color=S.AMBER); ax2.text(0, 5.0, f"{DS} contain \"deal\": {V['pds']}", fontsize=22)
            ax2.text(0, 3.6, f"{V['pds']} ≠ {V['psd']}", fontsize=28, color=S.RED, fontweight="bold")
    return Fig("fig-p4-02-conditioning", "Conditioning shrinks the world", caps, draw,
               alt=f"A grid of 1,000 dots with {SP} spam. Keeping the {DS+DH} emails that contain deal leaves {DS} spam, so the probability of spam given deal is {V['psd']}; the reverse probability is {V['pds']}.",
               caption=f"P(spam | deal) = {V['psd']} but P(deal | spam) = {V['pds']}. The bar says which world you are in.")

def f_expect():
    vals = C['rolls']; rm = np.cumsum(vals)/np.arange(1, len(vals)+1)
    caps = ["A die game: roll 1 or 2, win $300; roll 3 to 6, lose $200", f"Weight each payout by its probability: 300·⅓ − 200·⅔ = {V['E']} ≈ {V['Ed']}",
            f"Play 10,000 rounds: the running average settles near {V['Ed']} (seed 7)",
            f"Tempting: after three losses you are 'due' a win. After 3 losses the win rate was {V['pstreak']}, about ⅓"]
    def draw(fig, k):
        if k <= 1:
            ax = blank_ax(fig, xr=(0, 20), yr=(0, 10))
            for i in range(6):
                win = i < 2; x0 = 0.6+i*3.1
                ax.add_patch(plt.Rectangle((x0, 5.5), 2.4, 2.4, fc=S.TINT["green" if win else "red"], ec=S.GREEN if win else S.RED, lw=2.5))
                ax.text(x0+1.2, 6.7, str(i+1), fontsize=34, ha="center", va="center", fontweight="bold")
                ax.text(x0+1.2, 4.7, "+$300" if win else "−$200", fontsize=24, ha="center", color=S.GREEN if win else S.RED)
            if k == 1:
                ax.text(10, 2.8, "E[X] = 300 · 2/6  +  (−200) · 4/6  =  100 − 133.33  =  −100/3", fontsize=26, ha="center")
                ax.text(10, 1.6, f"≈ {V['Ed']} per round", fontsize=28, ha="center", color=S.RED, fontweight="bold")
        else:
            ax = fig.add_axes((0.08, 0.12, 0.58, 0.66)); ax.set_facecolor(S.PAPER); ax.grid(color=S.GRID)
            ax.semilogx(np.arange(1, len(rm)+1), rm, color=S.BLUE, lw=2.2); ax.axhline(float(C['E']), color=S.RED, lw=2.5, ls="--")
            ax.set_ylim(-200, 300); ax.set_xlabel("rounds played (log scale)", fontsize=20); ax.set_ylabel("average winnings ($)", fontsize=20)
            ax.text(12, float(C['E'])-30, f"E[X] = {V['Ed']}", color=S.RED, fontsize=22)
            ax2 = blank_ax(fig, (0.68, 0.2, 0.3, 0.55), xr=(0, 6), yr=(0, 6))
            for i, (n_, key) in enumerate(((10, 'rm10'), (100, 'rm100'), (1000, 'rm1000'), (10000, 'rm10000'))):
                ax2.text(0, 5.2-i*0.8, f"after {n_:>6,}:  {V[key]}", fontsize=21)
            if k == 3: wrongbox(fig, 0.64, 0.12, "\"I'm due a win\"", f"win rate after 3 losses: {V['pstreak']} over {V['nstreak']} cases", w=0.34)
    return Fig("fig-p4-03-expected-value", "Expected value is the long-run average", caps, draw,
               alt=f"Six die faces with payouts; the expected value is {V['Ed']} dollars; the running average over 10,000 simulated rounds settles near it.",
               caption=f"E[X] = {V['E']}. The law of large numbers pulls the running average to it; it does not owe you a win.")

def f_minibatch():
    G = C['G']
    caps = ["Each training example has its own gradient; the full-data gradient is their average", "Stochastic gradient descent averages a random minibatch instead",
            f"Bigger batches, tighter averages: spread {V['mb8']} → {V['mb64']} → {V['mb512']}"]
    def draw(fig, k):
        ax = fig.add_axes((0.08, 0.12, 0.6, 0.66)); ax.set_facecolor(S.PAPER); ax.grid(color=S.GRID)
        if k == 0:
            ax.hist(G, bins=80, color=S.TINT["blue"], ec=S.BLUE, lw=.4, density=True); ax.axvline(C['Gfull'], color=S.AMBER, lw=3); ax.set_xlabel("per-example gradient (toy, 100,000 examples)", fontsize=19)
            ax.text(C['Gfull']+0.1, 0.42, f"average {V['Gfull']}", fontsize=22, color=S.AMBER)
        else:
            sizes = [8] if k == 1 else [8, 64, 512]; cols = [S.GRAY, S.BLUE, S.GREEN]
            for s_, c_ in zip(sizes, cols):
                m = C['mbsamp'][s_]
                ax.hist(m, bins=60, histtype="stepfilled", alpha=.45, color=c_, density=True, label=f"batch {s_}")
            ax.axvline(C['Gfull'], color=S.AMBER, lw=3); ax.legend(fontsize=19, frameon=False); ax.set_xlabel("minibatch average gradient", fontsize=19); ax.set_xlim(-2, 1)
        ax2 = blank_ax(fig, (0.7, 0.2, 0.28, 0.55), xr=(0, 6), yr=(0, 6))
        if k == 2:
            for i, (bs, key) in enumerate(((8, 'mb8'), (64, 'mb64'), (512, 'mb512'))): ax2.text(0, 5-i*0.9, f"batch {bs:>3}: spread {V[key]}", fontsize=21)
            ax2.text(0, 1.8, "8× the batch, ≈ ⅓ the spread", fontsize=19, color=S.MUTED); ax2.text(0, 1.2, "(spread ∝ 1/√batch)", fontsize=19, color=S.MUTED)
    return Fig("fig-p4-04-minibatch", "Why stochastic gradient descent works", caps, draw,
               alt=f"Histograms of minibatch average gradients for batch sizes 8, 64 and 512 around the full average {V['Gfull']}; the spread shrinks from {V['mb8']} to {V['mb512']}.",
               caption="Each minibatch gradient is a sample average. The law of large numbers makes it a fair estimate of the full one.")

def f_entropy():
    caps = [f"Guess a number from 1 to 1,024 with yes/no questions: halve each time, {V['nq']} questions",
            f"Uniform over 4 classes: {V['Huni']} bits, the most uncertain", f"Peaked (0.7, 0.1, 0.1, 0.1): {V['Hpeak']} bits. Fewer questions on average",
            "Certain (1, 0, 0, 0): 0 bits. Nothing left to ask"]
    def draw(fig, k):
        if k == 0:
            ax = blank_ax(fig, xr=(0, 20), yr=(0, 11))
            lo, hi = 1, 1024
            for i in range(10):
                y_ = 10-i*1.0; ax.add_patch(plt.Rectangle((1, y_-0.35), 18*(hi-lo+1)/1024, 0.7, color=S.TINT["blue"], ec=S.BLUE))
                ax.text(0.8, y_, f"{hi-lo+1:,}", fontsize=17, ha="right", va="center", color=S.MUTED)
                mid = (lo+hi)//2; lo, hi = (lo, mid) if 700 <= mid else (mid+1, hi)
            ax.text(10, 0.2, f"1,024 → 512 → … → 1 in log₂ 1024 = {V['nq']} questions", fontsize=22, ha="center")
        else:
            P = [UNI, PEAK, [1, 0, 0, 0]][k-1]; Hs = [V['Huni'], V['Hpeak'], "0"][k-1]
            ax = fig.add_axes((0.1, 0.14, 0.5, 0.62)); ax.set_facecolor(S.PAPER); ax.grid(axis="y", color=S.GRID)
            ax.bar(range(4), P, color=[S.BLUE, S.PURPLE, S.GREEN, S.AMBER]); ax.set_ylim(0, 1.05); ax.set_xticks(range(4)); ax.set_xticklabels(["A", "B", "C", "D"])
            ax.set_ylabel("probability", fontsize=20)
            ax2 = blank_ax(fig, (0.64, 0.2, 0.34, 0.55), xr=(0, 6), yr=(0, 6))
            ax2.text(0, 5, "H(P) = −Σ pᵢ log₂ pᵢ", fontsize=24); ax2.text(0, 3.6, f"= {Hs} bits", fontsize=34, color=S.AMBER, fontweight="bold")
            if k == 2: ax2.text(0, 2.3, f"best question tree: {V['qpeak']} questions on average", fontsize=18, color=S.MUTED)
    return Fig("fig-p4-05-entropy", "Entropy counts yes/no questions", caps, draw,
               alt=f"Binary search over 1,024 numbers takes {V['nq']} questions; bar charts of a uniform, a peaked and a certain distribution with entropies {V['Huni']}, {V['Hpeak']} and 0 bits.",
               caption=f"Entropy measures how many yes/no questions a distribution leaves you: {V['Huni']}, {V['Hpeak']} and 0 bits here.")

def f_ce():
    caps = [f"Our model: truth 'clicked' (one-hot), prediction (0.5, 0.5). Cross-entropy = −ln 0.5 = {V['CE1']}, our loss",
            f"A softer truth P = (0.2, 0.8) against Q = (0.5, 0.5)", f"Cross-entropy splits: H(P) {V['HP']} + KL(P‖Q) {V['KLPQ']} = {V['CEPQ']}",
            f"Tempting: KL is a distance. But KL(Q‖P) = {V['KLQP']} ≠ {V['KLPQ']}"]
    def draw(fig, k):
        ax = fig.add_axes((0.08, 0.14, 0.46, 0.62)); ax.set_facecolor(S.PAPER); ax.grid(axis="y", color=S.GRID)
        P = [0, 1] if k == 0 else Ps; Q = [0.5, 0.5]
        xs_ = np.arange(2); ax.bar(xs_-0.18, P, 0.34, color=S.AMBER, label="truth P"); ax.bar(xs_+0.18, Q, 0.34, color=S.BLUE, label="model Q")
        ax.set_xticks(xs_); ax.set_xticklabels(["did not click", "clicked"], fontsize=19); ax.set_ylim(0, 1.1); ax.legend(fontsize=19, frameon=False)
        ax2 = blank_ax(fig, (0.58, 0.14, 0.4, 0.64), xr=(0, 8), yr=(0, 8))
        if k == 0:
            ax2.text(0, 6.8, "CE(P, Q) = −Σ pᵢ ln qᵢ", fontsize=24); ax2.text(0, 5.6, "= −1 · ln 0.5", fontsize=24); ax2.text(0, 4.3, f"= {V['CE1']}", fontsize=34, color=S.AMBER, fontweight="bold")
            ax2.text(0, 2.8, "the same 0.693 as the loss in Part 3", fontsize=19, color=S.MUTED)
        if k >= 2:
            tot = C['CEPQ']; sc = 7/1.0
            ax2.add_patch(plt.Rectangle((0.3, 1), 1.6, C['HP']*sc, color=S.PURPLE)); ax2.add_patch(plt.Rectangle((0.3, 1+C['HP']*sc), 1.6, C['KLPQ']*sc, color=S.RED))
            ax2.text(2.2, 1+C['HP']*sc/2, f"H(P) = {V['HP']}", fontsize=22, va="center", color=S.PURPLE)
            ax2.text(2.2, 1+C['HP']*sc+C['KLPQ']*sc/2, f"KL(P‖Q) = {V['KLPQ']}", fontsize=22, va="center", color=S.RED)
            ax2.text(2.2, 1+tot*sc+0.35, f"CE = {V['CEPQ']}", fontsize=24, va="center", fontweight="bold")
        if k == 3: wrongbox(fig, 0.56, 0.02, "\"KL is a distance\"", f"KL(Q‖P) = {V['KLQP']}, KL(P‖Q) = {V['KLPQ']}", w=0.4)
    return Fig("fig-p4-06-cross-entropy", "Cross-entropy is entropy plus KL", caps, draw,
               alt=f"Bar charts of truth and prediction. With a one-hot truth the cross-entropy is {V['CE1']}. With P = (0.2, 0.8) it is {V['HP']} entropy plus {V['KLPQ']} KL divergence, total {V['CEPQ']}.",
               caption=f"Cross-entropy = H(P) + KL(P‖Q): {V['HP']} + {V['KLPQ']} = {V['CEPQ']}. With a one-hot truth H(P) = 0, so CE equals the loss.")

def f_closing():
    caps = ["Every box, every number, and the part of the series that explains it"]
    def draw(fig, k):
        ax = blank_ax(fig, xr=(0, 20), yr=(0, 10))
        boxes = [("x", V['x'], "Part 1: vectors, norms"), ("h = Ax", V['h'], "Part 2: matrices"), ("z = w·h + b", V['z'], "Part 1: inner product"),
                 ("p = σ(z)", V['p'], "Part 4: probability"), ("log-loss", V['L'], "Part 4: cross-entropy")]
        for i, (nm, val, part) in enumerate(boxes):
            x0 = 0.3+i*4; ax.add_patch(plt.Rectangle((x0, 5.5), 3.3, 2.2, fc=S.TINT["blue"], ec=S.BLUE, lw=2.5))
            ax.text(x0+1.65, 6.9, nm, fontsize=22, ha="center", fontweight="bold"); ax.text(x0+1.65, 6.0, val, fontsize=22, ha="center", color=S.AMBER)
            ax.text(x0+1.65, 8.3, part, fontsize=16, ha="center", color=S.MUTED)
            if i < 4: ax.annotate("", xy=(x0+3.95, 6.6), xytext=(x0+3.35, 6.6), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=2.5))
        ax.annotate("", xy=(2, 4.3), xytext=(18, 4.3), arrowprops=dict(arrowstyle="-|>", color=S.RED, lw=3))
        ax.text(10, 4.7, "backward: chain rule (Part 3)", fontsize=20, ha="center", color=S.RED)
        ax.text(10, 3.3, f"∂L/∂z = {V['gz']}    ∂L/∂h = {V['gh']}    ∂L/∂A = {V['gA']}", fontsize=21, ha="center", color=S.RED)
        ax.text(10, 1.8, f"update: w ← w − η∇L, with η < 2/λmax = {V['lrmax']} (Part 3: Hessian)", fontsize=21, ha="center")
        ax.text(10, 0.8, "minibatches estimate ∇L by the law of large numbers (Part 4)", fontsize=21, ha="center", color=S.MUTED)
    return Fig("fig-p4-07-closing", "The tiny model, fully explained", caps, draw,
               alt="The five-box model with forward values, backward gradients and the part of the series that explains each box.",
               caption="Every box in the model, mapped to the part of the series that explains it.")

FIGS = [roadmap(3), f_coin(), f_cond(), f_expect(), f_minibatch(), f_entropy(), f_ce(), f_closing()]
