# Part 2 text. Numbers come from data.V through {placeholders}. Written for this series in the author's own words and example.
from traces import TR   # 'By hand': real rows of the named users, computed from data.py
PART = dict(
 n=2, slug="part-2-when-causal", title="When Is a Regression Coefficient a Causal Effect?",
 subtitle="Causal Inference, by Hand (part 2 of 3): randomisation, conditional independence, the omitted-variable formula, and how to sign a bias you can't measure.",
 tags=["Causal Inference", "Data Science", "Statistics", "Econometrics", "Machine Learning"],
 hook=[
  "Part 1 ended with a push coefficient of {b_dev}: within each device, push users had more sessions, and regression averaged the device gaps with weights n·p·(1 − p). That number is a careful comparison. It is not yet an effect.",
  "This part asks what has to be true for it to be one, and what happens when that fails. The answer comes with a formula that turns a vague worry (\"maybe heavy users opt in more\") into an exact number: the bias equals how much the missing variable moves with treatment, times how much it moves the outcome.",
 ],
 model_intro=[
  "The same twelve users. One new column: U, the number of the two months before launch in which the user was a heavy user (0, 1 or 2). It was recorded before the opt-in prompt appeared, so pushes can't have changed it.",
  "Push users had U = {u1} on average; everyone else had U = {u0}. Heavy users opted in more. If heavy users also have more sessions for reasons unrelated to pushes, part 1's {b_dev} is carrying some of that.",
 ],
 closing=[
  "The coefficient is causal when, after the controls, treatment is as good as random. A coin flip guarantees it; without one, it is an assumption you argue for. When a confounder is missing, the omitted-variable formula says by how much the estimate moves: here {b_short} − {b_long} = {pi} × {gamma}. When it can't be measured, the signs of the two pieces still say which way you are wrong.",
  "Adding U made the estimate more believable. It also made it less precise, and some variables make an estimate worse in every way. Part 3 sorts controls into the ones that help and the ones that hurt.",
  "Go deeper: [Cinelli and Hazlett, \"Making sense of sensitivity: extending omitted variable bias\" (JRSS-B, 2020)](https://ideas.repec.org/a/bla/jorssb/v82y2020i1p39-67.html) turns this section's formula into a sensitivity analysis: how strong an unmeasured confounder would have to be to change your conclusion.",
  "Go deeper: [sensemakr](https://carloscinelli.com/sensemakr/) implements that analysis in R, with Stata and Python versions.",
 ],
 sections=[
 dict(id="experiment", n="06", title="What a coin flip buys",
  eq=[r"$T\perp(Y_0,Y_1)\;\Rightarrow\;\bar{Y}_1-\bar{Y}_0\;\to\;\mathrm{ATE}$"],
  eq_alt="If treatment T is independent of the potential outcomes Y0 and Y1, the difference in means converges to the average treatment effect.",
  idea="Randomising push makes the opt-in share the same everywhere, so selection bias disappears and the weights stop surprising you.",
  story=['Had the team flipped a coin for each iOS and Android user, getting pushes would have nothing to do with how much anyone used the app anyway, and the selection term would average to zero. The coin also sets the opt-in share to one half on every device, so the regression weights become proportional to device size. With the same device gaps, regression would return {b_coin}, the size-weighted average, instead of {b_dev}.'],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p2-01-experiment",
  body=[
   "Suppose the team had flipped a coin for each iOS and Android user instead of letting them opt in. Then whether a user gets pushes has nothing to do with how much they would have used the app anyway. In symbols, T is independent of the two potential outcomes Y₀ (sessions without pushes) and Y₁ (with). The selection term from part 1 averages to zero, and the gap in means estimates the average treatment effect.",
   "A fair coin also sets the expected opt-in share to ½ on every device. Then p(1 − p) = ¼ everywhere, and the regression weights n·p·(1 − p) become proportional to n. Keep the same device gaps, {tau_ios} on iOS and {tau_and} on Android, with 2 of 4 iOS users and 3 of 6 Android users pushed: the weights are {wc_ios} and {wc_and}, and the regression returns {b_coin}, the size-weighted average from part 1.",
   "In our observational data the opt-in shares were ¼ and ½, and regression gave {b_dev}. The two rules agree only when the opt-in shares do.",
  ],
  trace=TR["experiment"],
  why="This is why A/B tests are the default for product decisions. Randomisation removes the selection term by design, which no amount of modelling on observational logs can promise.",
  cannot="Most data was not randomised. We need a weaker condition that can hold after controls, and a way to see what goes wrong when it fails.",
  widget="experiment"),
 dict(id="confounders", n="07", title="Conditional independence, and what makes a confounder",
  eq=[r"$T\perp(Y_0,Y_1)\mid X$"],
  eq_alt="Treatment T is independent of the potential outcomes Y0 and Y1 given the controls X.",
  idea="After the controls, treatment must be as good as random; a variable breaks that only if it moves both treatment and outcome.",
  story=['Without a coin, the claim that rescues {b_dev} is conditional independence: inside each device, opting in is unrelated to the sessions a user would have had anyway. A variable breaks it only if it moves both opt-in and sessions. Heavy use before launch, U, plausibly does both: push users had {u1} heavy months on average against {u0} for everyone else.'],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p2-02-graphs",
  body=[
   "The condition that justifies part 1's {b_dev} is weaker than randomisation: inside each device, opting in must be unrelated to the sessions a user would have had anyway. This is conditional independence (also called unconfoundedness or selection on observables). It can't be tested from the data alone; it is a claim about how users came to opt in.",
   "What breaks it is a confounder: a variable that changes the chance of opting in and, separately, changes sessions. Draw it as a graph with arrows for causes. If U only affects sessions, push users and others have the same U on average, and leaving it out costs precision but not correctness. If U only affects opting in, it doesn't touch sessions, so leaving it out is harmless. Only when U points at both does it open a back door from push to sessions that isn't the effect of push.",
   "Our U, heavy use before launch, plausibly points at both. Push users had {u1} heavy months on average against {u0} for the rest, and heavy users plausibly keep using the app more. The next section measures how much of {b_dev} that explains.",
  ],
  trace=TR["confounders"],
  why="Feature attributions in a model trained on logs inherit this. A feature that is chosen by the user (opt-ins, settings, clicks) is almost always tangled with who the user already was.",
  cannot="The graph says whether there is bias, not how much. The omitted-variable formula gives the amount.",
  widget="graphs"),
 dict(id="ovb", n="08", title="The omitted-variable formula, computed",
  eq=[r"$\beta_{\mathrm{short}}-\beta_{\mathrm{long}}=\pi\cdot\gamma\qquad 2.0-0.5=1.0\times1.5$"],
  eq_alt="Beta short minus beta long equals pi times gamma; here 2.0 minus 0.5 equals 1.0 times 1.5.",
  idea="Leaving out a confounder shifts the coefficient by (how the confounder moves with treatment) × (how it moves the outcome).",
  story=["Add U and the push coefficient falls from {b_short} to {b_long}. The {ovb} between them has an exact source. Push users had π = {pi} more heavy months than no-push users on the same device, and each heavy month is worth γ = {gamma} sessions: {pi} × {gamma} = {ovb}. The formula is an identity in the sample, and its real use comes when the confounder isn't in your data."],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p2-03-ovb",
  body=[
   "Add U to the regression. The push coefficient drops from {b_short} to {b_long}. Call the model without U the short regression and the one with it the long regression. The {ovb} between them has a formula.",
   "Regress U on the short model's right-hand side, device and push. The coefficient on push, π = {pi}, says push users had one more heavy month than no-push users on the same device. In the long model, U's own coefficient is γ = {gamma} sessions per heavy month. Multiply: {pi} × {gamma} = {ovb}, exactly the gap between {b_short} and {b_long}.",
   "This is an identity in the sample, not an approximation. Substitute the long model into the short regression and the algebra leaves π·γ behind; data.py checks it for twenty random versions of U as well as ours. Its practical use comes when U is not in your data, which is the next section.",
  ],
  trace=TR["ovb"],
  why="A coefficient from observational data inherits exactly this bias for every missing confounder. A \"push opt-in\" feature in a churn model gets credit for whatever heavy users have in common.",
  cannot="The formula measures the bias of a confounder after you've measured it. The next section uses its signs for confounders you can't measure.",
  widget="ovb"),
 dict(id="signs", n="09", title="Signing a bias you can't measure",
  eq=[r"$\mathrm{sign}(\beta_{\mathrm{short}}-\beta_{\mathrm{long}})=\mathrm{sign}(\pi)\cdot\mathrm{sign}(\gamma)$"],
  eq_alt="The sign of the bias equals the sign of pi times the sign of gamma.",
  idea="Even without the data, the signs of π and γ tell you whether your estimate is too high or too low.",
  story=["Take a confounder nobody logged: whether the app sits on the user's home screen. Those users likely accept pushes more (π > 0) and open the app more (γ > 0), so the bias is positive and the effect sits below {b_long}. Flip one sign and the bias flips. The signs give the direction of the error, never its size; for the size you need a sensitivity analysis."],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p2-04-signs",
  body=[
   "Suppose there is one more confounder we never logged: whether the app sits on the user's home screen. Users who keep it there are probably more likely to accept pushes (π > 0) and probably open the app more often (γ > 0). Both signs positive means the bias is positive: our {b_long} is too high, and the effect of pushes is below it.",
   "Flip one sign and the conclusion flips. A confounder that makes people more likely to opt in but less active (say, users who opt in to everything and then ignore it) has π > 0 and γ < 0. The bias is then negative, and {b_long} understates the effect.",
   "The tempting conclusion is that a positive estimate with a plausible positive bias still shows a positive effect. It doesn't: a bias of unknown size can be larger than the estimate. The signs bound the direction, not the size. To bound the size you need a sensitivity analysis, which asks how large π and γ would have to be to push the estimate to zero.",
  ],
  trace=TR["signs"],
  why="Model reviews often end with \"there may be unobserved confounders\". Writing down the sign of each one, and which way it moves the estimate, turns that sentence into something a team can argue about.",
  cannot="Everything so far adds controls to remove bias. Part 3 shows that a control can also add bias, and that controls change precision as well as the estimate.",
  widget="signs"),
 ])
