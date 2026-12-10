"""Article-level text and test expectations the engine needs beyond content_pN.py."""
from engine.config import SERIES
from data import V, Y, U, M, T

EMOJI = "🎯"
# Roadmap figure: one column per part.
TOPICS = [
 ("Part 1", "A weighted average", ["The naive gap", "Selection bias", "Like with like", "Three averages", "Regression"]),
 ("Part 2", "When is it causal?", ["A coin flip", "Confounders", "The OVB formula", "Signing the bias"]),
 ("Part 3", "Controls that help or hurt", ["Bad controls", "Standard errors", "Residuals", "Interactions"]),
]
COMBINED_TITLE = f"{SERIES}: What a Regression Coefficient Means, Worked on Twelve Users"
COMBINED_SUB = "Selection bias, overlap, regression weights, the omitted-variable formula, bad controls, standard errors and interactions, every number computed by hand on one push-notification launch."
COMBINED_OG_FIG = "fig-p1-01-users"
INDEX_KICKER = "A three-part series"
INDEX_DESC = "Causal inference with regression, worked by hand on twelve users and one push-notification launch."
INDEX_SUB = "What a regression coefficient means, when it is a causal effect, and which controls help or hurt, worked on twelve users you can check with a pencil."
INDEX_FIG = "fig-p1-01-users"
INDEX_LEAD = "Twelve users, one push-notification launch. The naive gap says pushes cost {naive} sessions a week; a regression with device controls says they add {b_dev}; adding pre-launch heavy use gives {b_long}; adding pushes opened gives {b_bad}. Each part of the series explains one of those moves."
CAST = [("users", "4 iOS, 6 Android, 2 Web"), ("push users", "1 iOS, 3 Android"), ("naive gap", "{m1} − {m0} = {naive}"),
        ("device gaps", "iOS {tau_ios}, Android {tau_and}"), ("regression β", "{b_dev} (device), {b_long} (+ U), {b_bad} (+ opens)"),
        ("OVB", "{b_short} − {b_long} = {pi} × {gamma}")]
FOOTER = "Every number on this page is computed from one data module and checked two ways in Python (exact fractions and least squares); the panels recompute them live."

# Browser test: panel id -> strings its default output must contain (from data.V).
PANELS = {
 "naive": [V["m1"], V["m0"], V["naive"]], "selection": [V["att"], V["sel"]], "strata": [V["tau_ios"], V["tau_and"], "no comparison"],
 "weights": [V["simple"], V["bysize"], V["byvar"]], "regression": [V["b_dev"], V["a_web"]],
 "experiment": [V["byvar"], V["b_coin"]], "graphs": [V["ovb"]], "ovb": [V["b_short"], V["b_long"], V["pi"], V["gamma"]],
 "signs": ["too high"], "badcontrol": [V["b_long"], V["b_bad"]], "se": [V["se_u"], V["r2_u"]],
 "residuals": [V["res1"], V["res2"]], "interaction": [V["ixu_ios"], V["ixu_and"]],
}
SANDBOX = ("part-1-weighted-average.html", "weights", V["byvar"])
PHONE_ANCHOR = ("part-1-weighted-average.html", "three-averages")

# Number audit: arrays whose entries may appear in prose, and quoted constants, sizes and years.
AUDIT_ARRAYS = (Y, U, M, T)
AUDIT_ALLOW = ["0.75", "1.5", "1.50", "2.25", "4.5", "5.5", "95", "100", "1200", "1,200", "2013", "2020", "2403.03299", "0.5", "0.25"]
