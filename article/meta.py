"""Article-level text and test expectations the engine needs beyond content_pN.py."""
from engine.config import SERIES
from data import V, Y, U, M, T
from traces import NUMBERS as TRACE_NUMBERS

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

# The whole series as ONE Medium story (medium/story-vN.html); each section links to its full version on the site.
STORY = dict(
    title="When Is a Regression Coefficient an Effect? Causal Inference Worked by Hand on Twelve Users",
    subtitle="One push-notification launch, four answers from the same twelve rows: {naive}, {b_dev}, {b_long} and {b_bad}. Selection bias, regression weights, the omitted-variable formula and bad controls, each checked on paper.",
    intro=[
        "A product team ships push notifications. A week later someone pulls the numbers: users who turned pushes on had fewer sessions than users who didn't. Another analyst adds a device control to a regression and the sign flips: pushes now add {b_dev} sessions a week. Both numbers come from the same twelve rows.",
        "This story works through that disagreement by hand, in three steps. First, where the naive gap goes wrong and what a regression with controls is really averaging. Then, when that average deserves to be called an effect. Last, which controls help the estimate and which quietly break it.",
        "The data: twelve users, one week after launch. Each has a device (4 on iOS, 6 on Android, 2 on the web), a yes-or-no for push notifications and a count of sessions that week. Web users can't receive pushes at all. Two more columns arrive later: how many of the two months before launch each user spent as a heavy user, and how many pushes they opened this week. The first was fixed before anyone saw the opt-in prompt; the second exists only because of the pushes. That difference decides whether a column belongs in a regression.",
        "Each user has a name so you can follow them through every By-hand table. Three are tinted blue throughout: Ava, the one iOS user with pushes; Eli, an Android user with pushes; and Kai, a web user who can't get them.",
    ],
    bridges={
        2: ["That {b_dev} is a careful comparison, but a comparison is not yet an effect. The next four sections ask what has to be true for it to be one, and put an exact number on what goes wrong when it isn't."],
        3: ["Adding U made the estimate more believable. Not every control does. Add one more column, the number of pushes each user opened, and the coefficient turns into {b_bad}: pushes now appear to cost a session."],
    },
    closing=[
        "Four numbers came out of the same twelve rows: {naive} from the raw gap, {b_dev} after controlling for device, {b_long} after adding heavy use before launch, and {b_bad} after a control that never belonged in the model. Only {b_long} compares like with like and is free of the confounder we could measure, and even it rests on an assumption you argue for rather than one the data proves.",
        "The checklist this leads to, in the order I'd use it on a real analysis:",
        "1. Write the treatment, the outcome and the time at which treatment was decided. 2. List candidate controls and keep only those fixed before that time. 3. Draw the arrows: a control is needed if it moves both treatment and outcome. 4. Check overlap: every group you control for needs treated and untreated rows. 5. Read the coefficient as an n·p·(1 − p)-weighted average, and fit interactions if the groups might differ. 6. For each confounder you couldn't measure, write the signs of π and γ and say which way the estimate moves.",
        "With twelve users nothing here is statistically significant; the standard error on {b_long} is {se_u}. The arithmetic is the point, and it is the same arithmetic a library runs on twelve million rows.",
        "Go deeper: [Shinkre and Hazlett on the OLS weighting problem (arXiv 2403.03299)](https://arxiv.org/abs/2403.03299) for the weights; [Cinelli and Hazlett, \"Making sense of sensitivity\" (JRSS-B, 2020)](https://ideas.repec.org/a/bla/jorssb/v82y2020i1p39-67.html) for bounding a confounder you can't measure; [Cinelli, Forney and Pearl on good and bad controls](https://ftp.cs.ucla.edu/pub/stat_ser/r493.pdf) for which controls help; and [the CUPED paper (WSDM 2013)](https://exp-platform.com/cuped/) for using pre-period data to tighten experiments.",
    ],
    tags=["Causal Inference", "Data Science", "Statistics", "Regression", "AB Testing"],
)

SPOTLIGHT = ["Ava", "Eli", "Kai"]   # tinted in every By-hand table: iOS push user, Android push user, web user
AUDIT_ALLOW = AUDIT_ALLOW + TRACE_NUMBERS   # table cells are computed in traces.py from data.py
