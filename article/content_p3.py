# Part 3 text. Numbers come from data.V through {placeholders}. Written for this series in the author's own words and example.
from traces import TR   # 'By hand': real rows of the named users, computed from data.py
PART = dict(
 n=3, slug="part-3-controls", title="Which Controls Help Your Estimate, and Which Ones Hurt It?",
 subtitle="Causal Inference, by Hand (part 3 of 3): post-treatment controls, standard errors, what residuals can and can't show, and effects that differ by group.",
 tags=["Causal Inference", "Data Science", "Statistics", "AB Testing", "Machine Learning"],
 hook=[
  "\"Add more controls\" sounds like the safe default. In part 2, adding pre-launch heavy use moved the push coefficient from {b_short} to a more believable {b_long}. Add one more column, the number of pushes each user opened, and the coefficient becomes {b_bad}: pushes now appear to cost a session.",
  "This part sorts controls by what they do to the estimate and to its precision, then checks what residuals can tell you and what a single average hides.",
 ],
 model_intro=[
  "The same twelve users, now with all five columns: device, push, sessions, U (heavy months before launch) and M, the number of pushes opened this week. M is zero for everyone without pushes, because there was nothing to open.",
  "The reference model from part 2 is sessions on device, push and U, with a push coefficient of {b_long}.",
 ],
 closing=[
  "The checklist this series leads to, in the order I'd use it on a real analysis:",
  "1. Write the treatment, the outcome and the time at which treatment was decided. 2. List candidate controls and keep only those fixed before that time. 3. Draw the arrows: a control is needed if it moves both treatment and outcome. 4. Check overlap: every group you control for needs treated and untreated rows. 5. Read the coefficient as an n·p·(1 − p)-weighted average, and fit interactions if the groups might differ. 6. For each confounder you couldn't measure, write the signs of π and γ and say which way the estimate moves.",
  "With twelve users nothing here is statistically significant; the standard error on {b_long} is {se_u}. The arithmetic is the point, and it is the same arithmetic a library runs on twelve million rows.",
  "Go deeper: [Cinelli, Forney and Pearl on good and bad controls (Sociological Methods & Research)](https://ftp.cs.ucla.edu/pub/stat_ser/r493.pdf) walks through a series of causal graphs, including the mediator case from this part, and says for each whether controlling helps or hurts.",
  "Go deeper: [Deng, Xu, Kohavi and Walker, \"Improving the Sensitivity of Online Controlled Experiments by Utilizing Pre-Experiment Data\" (WSDM 2013)](https://exp-platform.com/cuped/) is the CUPED paper: a pre-period covariate cut variance by about half on a Bing metric, the experimental version of the standard-error section.",
 ],
 sections=[
 dict(id="bad-control", n="10", title="A control that eats the effect",
  eq=[r"$\mathrm{control\ for\ }X\mathrm{\ only\ if\ }X\mathrm{\ was\ fixed\ before\ }T$"],
  eq_alt="Control for a variable X only if X was fixed before treatment T was assigned.",
  idea="Pushes opened is caused by pushes; controlling for it blocks part of the effect and flips the sign to {b_bad}.",
  story=['With pushes opened in the model, push gets {b_bad} and each opened push gets {g_m}: opening pushes looks good and receiving them looks bad. The trouble is timing. Opens exist only because of pushes; they are one of the ways pushes work. Holding opens fixed compares push users with no-push users who opened just as many pushes, and every no-push user opened zero. Control only for what was fixed before treatment was decided.'],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p3-01-bad-control",
  body=[
   "Add M, pushes opened, to the model with device, push and U. The push coefficient goes from {b_long} to {b_bad}, and M gets a coefficient of {g_m} sessions per opened push. Read naively: opening pushes is good, receiving them is bad.",
   "The problem is timing. M didn't exist before the push decision; it is one of the ways pushes work. Pushes lead to opens, opens lead to sessions. A coefficient on push \"holding opens fixed\" compares push users with no-push users who opened just as many pushes, and no such users exist: every no-push user opened zero. The number comes from extending a straight line in opens, not from a like-with-like comparison, and it answers a different question from the one we asked.",
   "In graph terms, M is a mediator on the path push → M → sessions. Controlling for it closes that path, so the coefficient keeps only what flows around it. This is called overcontrol bias. The rule that avoids it is simple to state and easy to break in practice: only control for variables fixed before treatment was decided.",
  ],
  trace=TR["bad-control"],
  why="Feature stores mix pre- and post-treatment columns freely. Engagement during a campaign, clicks after a recommendation and tickets after a support change are all mediators of the thing you're trying to measure.",
  cannot="Good controls change more than the estimate. They also change how sure you can be of it.",
  widget="badcontrol"),
 dict(id="standard-errors", n="11", title="Controls and standard errors",
  eq=[r"$\mathrm{SE}(\hat\beta)=\dfrac{\hat\sigma_e}{\sqrt{n}\;\mathrm{sd}(\tilde{T})}$"],
  eq_alt="The standard error of beta hat equals the residual standard deviation sigma e, divided by the square root of n times the standard deviation of T tilde, the part of the push flag not explained by the other controls.",
  idea="A control helps precision by shrinking the residual noise σ̂ₑ and hurts it by explaining away variation in push, sd(T̃).",
  story=["Adding device cuts the leftover noise: R² jumps from {r2_none} to {r2_dev}, and the standard error drops from {se_none} to {se_dev}. Adding U lifts R² again, to {r2_u}, yet the standard error rises to {se_u}, because U predicts push and leaves less push variation to learn from. A higher R² doesn't mean a tighter estimate. We keep U anyway: a wider interval around the right quantity beats a tight one around a biased one."],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p3-02-se",
  body=[
   "The standard error of the push coefficient has three ingredients: the leftover noise σ̂ₑ, the sample size n, and sd(T̃), the spread of push after the other controls are regressed out of it. Regression only learns from the part of push that the controls don't predict.",
   "With no controls, σ̂ₑ is huge (device differences sit in the noise) and the standard error is {se_none}. Add device: σ̂ₑ falls to {sig_dev}, R² jumps from {r2_none} to {r2_dev}, and the standard error drops to {se_dev}. Device was mostly a noise-cutter here.",
   "Add U and something different happens. R² rises again, to {r2_u}, and σ̂ₑ falls to {sig_u}, but the standard error rises to {se_u}. U predicts push (that is what made it a confounder), so it takes away push variation: sd(T̃) shrinks from {sdt_dev} to {sdt_u}. The tempting rule \"higher R², tighter estimate\" fails. We keep U anyway, because a less precise estimate of the right quantity beats a precise estimate of a biased one.",
   "Copy the twelve users 100 times and refit. The coefficient stays {b_long}, and the standard error falls from {se_u} to {se100}, about {se_ratio} times smaller. √100 gives 10; the rest comes from the five coefficients using up 5 of 12 rows' worth of freedom but only 5 of 1,200.",
  ],
  trace=TR["standard-errors"],
  why="This is the logic of variance reduction in A/B tests: a pre-period covariate that predicts the outcome but not the (random) assignment shrinks σ̂ₑ without touching sd(T̃), so it only helps.",
  cannot="Standard errors say how noisy the estimate is, not whether a confounder is missing. Residuals are often used for that, with mixed success.",
  widget="se"),
 dict(id="residuals", n="12", title="What residuals can and can't show",
  eq=[r"$\sum_i e_i\,x_{ij}=0\quad\mathrm{for\ every\ regressor\ }x_j\mathrm{\ in\ the\ model}$"],
  eq_alt="The residuals multiplied by any regressor in the model sum to zero.",
  idea="Residuals are uncorrelated with everything you included by construction, so they can only point at what you left out.",
  story=["The short model's residuals average exactly zero on every device and are exactly uncorrelated with push. That is least squares at work, not evidence of a good model. Plot them against something you left out and they speak: against U, the residual means are {res0}, {res1} and {res2} at zero, one and two heavy months. They rise, which is the γ > 0 half of the omitted-variable formula. A confounder you never logged leaves no such trace."],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p3-03-residuals",
  body=[
   "Take the residuals of the short model, sessions on device and push. Their average is exactly 0 on every device, and they are exactly uncorrelated with push. That is not a sign of a good model. Least squares forces it: the residuals are orthogonal to every column in the model.",
   "So plotting residuals against the controls you used tells you nothing. Plot them against a variable you didn't use and they can talk. Against U, the residual means are {res0} at U = 0 ({n_u0} users), {res1} at U = 1 ({n_u1} users) and {res2} at U = 2 ({n_u2} user). They rise with U: heavy users have more sessions than device and push explain, which is the γ > 0 half of the omitted-variable formula.",
   "The limit is obvious once stated. You can only plot residuals against variables you have. The confounder you never logged leaves no trace you can check this way.",
  ],
  trace=TR["residuals"],
  why="Error analysis on a model (slicing residuals by segment) finds missing features the same way. It works only on the segments you think to slice by.",
  cannot="One coefficient still describes everyone. If the effect differs by device, a single number hides it.",
  widget="residuals"),
 dict(id="interactions", n="13", title="One average, two effects",
  eq=[r"$Y=\alpha+\delta_d+\beta\,T+\theta\,(T\times\mathrm{iOS})+\gamma\,U+e$"],
  eq_alt="Sessions equal a constant plus a device shift plus beta times push plus theta times push times the iOS dummy plus gamma times U plus an error.",
  idea="With an interaction, the push effect is {ixu_ios} on iOS and {ixu_and} on Android; the single average of {b_long} described neither.",
  story=['Add push × iOS and the single {b_long} splits into {ixu_ios} on iOS and {ixu_and} on Android. Without U, the same model returns the device gaps from part 1 exactly, {tau_ios} and {tau_and}: an interaction is how a regression stops averaging. With one iOS push user nothing here is statistically clear, but the shape is the lesson: a team that ships on the average ships a gain on one platform and a loss on the other.'],  # the one-story Medium import (medium/story-vN.html)
  fig="fig-p3-04-interaction",
  body=[
   "Add one column, push × iOS, to the model with device, push and U. Now push gets one coefficient for Android, β = {ixu_and}, and iOS adds θ = {ixu_int} on top: {ixu_ios} on iOS. The model without the interaction had reported {b_long} for everyone.",
   "Without U, the same interaction model gives {ix_and} on Android and {ix_and} + {ix_int} = {tau_ios} on iOS: exactly the device gaps from part 1. The interaction is how a regression stops averaging and reports each group's own comparison.",
   "With one iOS push user, the iOS estimate rests on a single person, and nothing here is statistically distinguishable from zero. The structure is still worth seeing: an average effect of {b_long} can sit on top of a clear gain on one platform and a small loss on another, and a team that ships on the average ships both.",
  ],
  trace=TR["interactions"],
  why="Heterogeneous effects are what targeting models (uplift models, CATE estimators) try to learn. Fitting one interaction by hand shows what they are estimating, and how little data each group may have.",
  cannot="This is the last section. The checklist below collects the rules from all three parts.",
  widget="interaction"),
 ])
