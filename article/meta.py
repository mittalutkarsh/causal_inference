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
    title="Push Users Used the App Less. That Doesn't Mean the Push Hurt.",
    subtitle="A product review, a slide that says pushes hurt, and twelve users who say otherwise. Selection bias, regression weights, omitted variables and bad controls, worked by hand.",
    intro=[
        "Two numbers came out of that week: the slide's {naive}, and a regression with a device control that flips the sign to {b_dev} sessions a week. Both come from the same twelve rows, and neither is the effect yet.",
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

# The business question and the end-to-end process (engine/arch.py): site stepper, per-section map, Medium GIF.
CASE = dict(
    hook="Monday's product review. Push notifications have been live for three weeks, opt-in only, and the slide on screen says push users averaged {m1} sessions last week while everyone else averaged {m0}. Someone says what half the room is thinking: the pushes aren't working, so let's turn them off.",
    stakes="Nobody in that room is going to fit a regression. They will act on the slide. If the slide is wrong, a feature that helps gets switched off for everyone, and nobody finds out, because once pushes are off there is nothing left to compare.",
    punch="The slide is wrong, and the same twelve rows show it. Compare users on the same device and pushes add sessions on every device that has them. The {naive_abs}-session gap was never about pushes. It was about who opted in.",
    kind="effect", kind_note="Did pushes raise weekly sessions?", also={"target": "Part 3: iOS {ixu_ios} vs Android {ixu_and} per push"}, rung="doing",
    who="The growth team that launched push notifications three weeks ago, to users who opted in.",
    decision="Turn pushes on by default for every user, keep them opt-in, or switch them off.",
    worth="Default-on changes the app for everyone at once. Get the sign right and weekly engagement rises across the user base. Get it wrong and you either annoy every user or throw away a feature that works.",
    metric="Weekly sessions per user, the number the team reports every Monday.",
    data="One week of sessions for twelve users, with each user's device and whether they opted in. Later we add how heavily each one used the app before launch. There has been no experiment yet.",
    question="If we turned pushes on for a user, how many more sessions would that user have in a week?",
    trap=["The slide compares users who opted in with users who didn't, and those are different people. Most push users are on Android, where everyone uses the app less, so the comparison measures who chose pushes, not what pushes do.",
          "The process below is the route this series takes instead, one box per section. It walks the naive read first, then the careful one."],
)
_n = lambda id, label, sub, x, y, w=200: dict(id=id, label=label, sub=sub, x=x, y=y, w=w)
ARCH = dict(
    title="From the business question to a decision", h=570,
    groups=[dict(label="BUSINESS QUESTION", x=10, y=6, w=1180, h=106), dict(label="DATA", x=10, y=128, w=250, h=416),
            dict(label="ANALYSIS", x=280, y=128, w=910, h=252), dict(label="DECISION", x=280, y=440, w=910, h=104)],
    nodes=[_n("claim", "The claim", "{m1} vs {m0}: turn pushes off", 30, 34, 320), _n("q", "The question", "effect of pushes · doing rung", 400, 34, 440),
           _n("users", "Twelve users", "device · push · sessions", 30, 160, 210), _n("pre", "Heavy use before", "U · pre-treatment", 30, 300, 210),
           _n("post", "Pushes opened", "M · post-treatment", 30, 440, 210),
           _n("raw", "Raw gap", "{naive}", 300, 160, 190), _n("within", "Within device", "iOS {tau_ios} · Android {tau_and}", 510, 160, 190),
           _n("reg", "Regression", "+ device: β = {b_dev}", 720, 160, 190), _n("addu", "+ heavy use U", "β = {b_long}", 930, 160, 240),
           _n("ix", "By device", "iOS {ixu_ios} · Android {ixu_and}", 300, 300, 190), _n("resid", "Residual check", "rises with U", 510, 300, 190),
           _n("se", "Standard error", "SE = {se_u}", 720, 300, 190), _n("addm", "+ pushes opened", "β = {b_bad} · rejected", 930, 300, 240),
           _n("punch", "The punch", "{b_long} per push, not {naive}", 300, 466, 250), _n("exp", "A/B test", "randomise, iOS first", 590, 466, 260),
           _n("dec", "The decision", "test before default-on", 890, 466, 280)],
    edges=[dict(a="claim", b="q"), dict(a="q", b="users", label="pull the data", via=[(620, 120), (135, 120)]), dict(a="users", b="raw"),
           dict(a="raw", b="within"), dict(a="within", b="reg"),
           dict(a="reg", b="addu"),
           dict(a="pre", b="addu", label="pre-treatment: allowed", via=[(262, 262), (1000, 262)]),
           dict(a="post", b="addm", label="post-treatment: not allowed", dash=True, via=[(262, 410), (1100, 410)]),
           dict(a="addu", b="addm", label="✗", dash=True, lx=14), dict(a="addu", b="se", label="precision", lx=-14, ly=24),
           dict(a="se", b="resid"), dict(a="resid", b="ix"),
           dict(a="ix", b="punch"), dict(a="punch", b="exp"), dict(a="exp", b="dec")],
    scenarios=[
        dict(name="Naive read", steps=[
            dict(on=["claim"], note="You hear: push users averaged {m1} sessions, everyone else {m0}. Turn pushes off."),
            dict(on=["q"], edges=["claim>q"], note="The team asks: do pushes raise sessions, and should they be on for everyone?"),
            dict(on=["users"], edges=["q>users"], note="Pull the twelve users: device, push flag, sessions."),
            dict(on=["raw"], edges=["users>raw"], note="Compare push users with the rest: {naive} sessions a week."),
            dict(on=["dec"], note="Jump to a decision: the claim, repeated. Wrong: the gap is mostly who opted in.")]),
        dict(name="Careful read", steps=[
            dict(on=["claim"], note="Same claim: {m1} vs {m0} sessions, so turn pushes off."),
            dict(on=["q"], edges=["claim>q"], note="Same question, named: the effect of pushes, on the doing rung."),
            dict(on=["users"], edges=["q>users"], note="Same twelve users."),
            dict(on=["raw"], edges=["users>raw"], note="Raw gap {naive}: the effect on push users plus a selection term of {sel}."),
            dict(on=["within"], edges=["raw>within"], note="Within each device: +{tau_ios} on iOS, +{tau_and} on Android; the web has no push users to compare."),
            dict(on=["reg"], edges=["within>reg"], note="Regression with device: β = {b_dev}, the n·p(1−p)-weighted average of those gaps."),
            dict(on=["addu", "pre"], edges=["reg>addu", "pre>addu"], note="Add heavy use before launch, fixed before the opt-in: β = {b_long}."),
            dict(on=["addm", "post"], edges=["addu>addm", "post>addm"], note="Pushes opened is caused by pushes; adding it gives {b_bad}. Rejected."),
            dict(on=["se"], edges=["addu>se"], note="Standard error {se_u}: twelve users can't pin the effect down."),
            dict(on=["resid"], edges=["se>resid"], note="Residuals still rise with U: look for what is missing."),
            dict(on=["ix"], edges=["resid>ix"], note="By device: iOS {ixu_ios}, Android {ixu_and}. One average hid two effects."),
            dict(on=["punch"], edges=["ix>punch"], note="The punch: a push adds about {b_long} a week, not {naive}; the raw gap measured who opted in."),
            dict(on=["exp"], edges=["punch>exp"], note="Randomise pushes in an A/B test, iOS first: nothing left to argue about selection."),
            dict(on=["dec"], edges=["exp>dec"], note="Decision: don't turn pushes off; test before turning them on by default.")])],
    where={"naive-gap": ["raw"], "selection-bias": ["raw"], "like-with-like": ["within"], "three-averages": ["reg"], "regression": ["reg"],
           "experiment": ["exp"], "confounders": ["addu"], "ovb": ["addu"], "signs": ["addu"], "bad-control": ["addm"],
           "standard-errors": ["se"], "residuals": ["resid"], "interactions": ["ix"]},
)
