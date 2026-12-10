"""Article-level text and test expectations the engine needs beyond content_pN.py."""
from engine.config import SERIES
from data import V, x, xp, x3, A, R, B, w

EMOJI = "📐"
# Roadmap figure: one column per part.
TOPICS = [
 ("Part 1", "Vectors, length, angle", ["Vectors", "Adding and scaling", "Length in 2-D", "Length in 3-D", "Distance: L2 vs L1", "Bases"]),
 ("Part 2", "What a matrix does", ["Linear maps", "Matrix product", "Determinant", "Eigenvectors", "SVD"]),
 ("Part 3", "Fitting the model", ["Derivative", "Integral", "Loss surface", "Partials", "Gradient descent", "Hessian"]),
 ("Part 4", "Reading the output", ["Probability, Bayes", "Expectation, LLN", "Entropy, KL"]),
]
# Combined Medium import page (all parts in one story).
COMBINED_TITLE = f"{SERIES}: Linear Algebra, Calculus and Probability for Machine Learning, Worked on One Tiny Model"
COMBINED_SUB = "One model small enough to check with a pencil, opened box by box: vectors, matrices, gradients, curvature, probability and cross-entropy."
COMBINED_OG_FIG = "fig-p1-01-model"
# Site index page.
INDEX_KICKER = "A four-part series"
INDEX_DESC = "Linear algebra, calculus and probability for machine learning, worked by hand on one tiny model."
INDEX_SUB = "Linear algebra, calculus and probability for machine learning, worked on one model small enough to check with a pencil."
INDEX_FIG = "fig-p1-01-model"
INDEX_LEAD = "Two users, one 2×2 matrix and a sigmoid. The user who clicked is x = {x}; the one who did not is x′ = {xp}. Both start at p = {p}, and each part of the series explains one more box of the model until every number in it has been computed by hand."
CAST = [("x (clicked)", "{x}"), ("x′ (did not)", "{xp}"), ("A", "{A}"), ("w, b", "{w}, {b}"), ("start", "z = {z}, p = {p}, loss {L} each")]
FOOTER = "Every number on this page is computed from one data module and checked twice in Python; the panels recompute them live."

# Browser test: panel id -> strings its default output must contain (from data.V).
PANELS = {
 "vec": ["3", "4"], "add": [V["sum"], V["two_x"]], "norm": [V["n2"]], "norm3": [V["n3"]], "pnorm": [V["dL2"], "holds"],
 "ip": ["11", V["cos"]], "basis": [V["c1"], V["c2"], "(3, 4)"], "linmap": [V["Asum"]], "matmul": [V["AR"], V["ARx"]],
 "det": [V["detA"]], "eigen": ["3, 1"], "svd": [V["S1"], V["S2"]], "deriv": ["−0.5"], "integral": ["0.6667"],
 "surface": [V["L2x"]], "partials": [V["gw"]], "gd": [V["lrmax"], "bounces", "1.759"], "backprop": [V["gA"]],
 "hessian": ["minimum", V["detH2"]], "coin": ["252", V["p5d"]], "bayes": [V["psd"], V["pds"]], "dice": ["−33.33"],
 "minibatch": ["0.12"], "entropy": [V["Hpeak"]], "ce": [V["HP"], V["KLPQ"], V["CEPQ"]],
}
# Page run inside a sandboxed srcdoc iframe (Medium/claude.ai style embed): (page, panel id, string its output must contain).
SANDBOX = ("part-3-calculus.html", "gd", V["lrmax"])
PHONE_ANCHOR = ("part-1-vectors.html", "norms")

# Number audit: arrays whose entries may appear in prose, and numbers that are quoted constants of examples.
AUDIT_ARRAYS = (x, xp, x3, A.ravel(), R.ravel(), B.ravel(), w)
AUDIT_ALLOW = ["0.1","0.01","0.001","0.5","0.2","0.8","0.7","0.6","0.05","0.12","0.16","1e-6","0.25","0.35","133.33","8","7","2.24","6.71","15","756.25","1058.5","1056.25","27.5","30.25","32.5","36.5","55.25","0.034","65.47","−5.5","5.5","10.5","0.6250","0.6563","0.6641","0.6665","0.4999","−0.4999","−0.380","−0.488","−0.499","1.75","−5.000000","−5.500000",
               "25", "45", "90", "110", "121", "64", "100", "144", "169", "238", "300", "512", "768", "800", "1000", "1024", "2000", "10000", "100000", "1995"]
