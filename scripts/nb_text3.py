TEXT = {}

TEXT["title"] = r"""
# AB 1228 replication, notebook 3: putting Dube's choices to the test

Notebook 2 showed that Dube's headline results replicate with today's data. This notebook asks a different question: *would the answer change if he had made different, equally reasonable choices?* We take five of his decisions in turn and test each one.

| Section | Question |
|---|---|
| 1 | Timeline. Do the results hold with a different "before" quarter, a different start or end date, or with the COVID years brought back in? |
| 2 | The missing intercept. Does it matter that his synthetic California must match California's *level*? And once it doesn't have to, should wages get their own weights? |
| 3 | Pre-trends. Do pre-trends really separate his preferred synthetic DiD from the simpler triple differences? |
| 4 | Standard errors. With only one treated state, which ways of computing standard errors can we trust, and is his placebo method one of them? |
| 5 | Weights. Does weighting by population fix the unequal noise across states (heteroskedasticity)? |
| 6 | The regression checks from our ghost-gun project: normality, functional form, fixed effects, influential points, power. |
| 8 | The control group. Does using the 20 federal-minimum states drive the answer? We test a wider "non-increaser" group, and Dube's own earlier criticism of distant controls. |
| 9 | Scorecard |

Each section ends with a short verdict.

**A reminder of the yardstick.** The OWE is the % change in jobs divided by the % change in wages. Dube calls an OWE above −0.4 "small". His preferred estimate is about −0.04, and ours (notebook 2) is −0.08.
"""

TEXT["S0"] = r"""
## 0. Setup

Same data and code as notebook 2 (`scripts/ab1228.py`). The `headline` helper returns the two main panels for the simple DD and the synthetic DD:

- **Panel A** compares the post-period with 2023Q4.
- **Panel B** compares it with the 2022Q1–2023Q3 average.

In this notebook, placebo standard errors use the standard method: California is left out of the comparison group when other states play "fake California".
"""

TEXT["A0"] = r"""
## 1. Does the timeline matter?

Dube makes four timing choices:

1. He measures everything from 2023Q4 (Panel A) or from 2022Q1–2023Q3 (Panel B).
2. His pre-period starts in 2015.
3. His post-period runs to 2025Q3.
4. He drops the COVID quarters, 2020Q1–2021Q4.

We change each one and watch what happens to the employment effect and the OWE.

**1a. A first, surprising fact about COVID.** For the simple DD, dropping the COVID quarters changes nothing at all. With only one treated state, each event-study coefficient is just California's change since 2023Q4 minus the control states' change since 2023Q4. Quarters in 2020–21 never enter that calculation. The COVID choice can only matter for the synthetic DiD (whose state weights are chosen to fit the whole pre-period) and for estimators that pool all the pre-period quarters together.
"""

TEXT["A1"] = r"""
**What we found.**

- **1a.** Exactly as expected, the simple DD is identical with and without the COVID quarters. The synthetic DiD is not. Keeping COVID in roughly doubles its employment loss: Panel A goes from −0.6% to −1.2% and Panel B from −0.3% to −0.8%, with OWEs of −0.15 and −0.12. Dropping COVID is the choice that makes his preferred estimate look smallest.
- **1b. The base quarter matters a lot**, especially for the synthetic DiD. Depending on which single quarter we measure from, its OWE runs from −0.20 to +0.47. The simple DD's runs from −0.31 to +0.06. Measuring from one quarter is fragile, and Dube's own Panel B (the seven-quarter average) is the safer number.
- **1c. Anticipation.** Measuring from 2023Q3, just before the bill was signed, makes both estimates more negative: DD OWE −0.31, SDID −0.17. Counting 2024Q1 as treated barely changes anything.
- **1d. Start date.** Every later start date makes the synthetic DiD more negative, from −0.08 (start 2015) to −0.26 (start 2022). Synthetic California also changes: with a short pre-period, Idaho drops out and Georgia, Pennsylvania and Tennessee take over. Dube's start date gives the most favorable answer, though none of the alternatives crosses −0.4.
- **1e. End date.** The synthetic DiD's employment effect starts slightly positive (2024Q2 only) and turns more negative as quarters are added. The simple DD sits around −0.20 to −0.24 throughout.
"""

TEXT["A2"] = r"""
**1f. Bringing COVID back in.** Dropping eight quarters throws away information, and it also leaves a gap that the synthetic DiD has to "jump" across. We try four alternatives:

- **Keep them as they are.**
- **Keep them, but control for how strict each state's COVID rules were.** We use the Oxford COVID-19 Government Response Tracker's stringency index, which runs from 0 (no restrictions) to 100 (full lockdown). California's average was 51 in 2020–21, against 35 in the control states.
- **Keep them, but let each state have its own average COVID-period shift.** This is a state-by-COVID dummy.
- **Use only 2022Q1–2023Q4 as the pre-period**, so COVID never comes up.

We run each one through four estimators:

- Dube's event-study DD.
- His synthetic DiD.
- A simpler *pooled* DD, which compares all pre-period quarters with all post-period quarters using one before/after dummy.
- A pooled DD that also gives California its own straight-line trend.
"""

TEXT["A3"] = r"""
**What we found.**

- **Dube's event-study DD** is unaffected, as explained in 1a.
- **The synthetic DiD** gets more negative under every way of keeping COVID: Panel A OWE −0.11 to −0.15, Panel B −0.07 to −0.16, against −0.08 / −0.04 with COVID dropped. The post-COVID-only pre-period gives −0.26 / −0.25. All of them stay above −0.4.
- **The pooled DD** shows why Dube needed something better than a simple before/after comparison. Using all pre-period quarters, it says employment *rose* 4% (OWE +0.46), because California's long catch-up with the control states shows up as a "gain". Adding a California trend swings it the other way, to −3% to −5% (OWE −0.7 to −1.8). That line keeps rising into 2024–25 even though California's catch-up had already stopped in 2023, so it overshoots. The pooled DD only gives a sensible answer (−1.5%, OWE −0.21) when the pre-period is restricted to the post-COVID years.
- **Stringency itself:** a move from 0 to 100 on the index is linked to about 8% fewer fast-food jobs per resident.

**1g. Fake policy dates.** A good method should find nothing when nothing happened. We pretend the law took effect in 2019Q2, or in 2023Q2, and run both estimators on pre-policy data only.
"""

TEXT["A4"] = r"""
**What we found.** The 2023Q2 fake date passes for both methods: every fake effect is near zero and far from statistically significant. The 2019Q2 fake date catches the simple DD. It finds a fake employment *gain* of 0.8% (p = 0.002 by Dube's method). That is the catch-up trend again, appearing as a "policy effect" where there was no policy. The synthetic DiD passes this test for employment (+0.2%, p = 0.68), which is the case for using it. Its fake wage effect (+1.3%, p = 0.02) is a warning that its wage counterfactual is less reliable (Section 2).

**1h. QWI.** We repeat the main timeline checks for the QWI outcomes.
"""

TEXT["A5"] = r"""
**What we found in the QWI.** The QWI employment OWE stays between −0.13 and +0.20 in every version, so "small" holds. The separation effect, however, depends heavily on the base quarter:

- −12% measured from 2023Q4;
- −18% from 2023Q3;
- −20% from 2023Q2 (simple DD).

California's separation rate was already falling through 2023, so the earlier the starting point, the bigger the "effect". Some of that decline may be an early response to the bill, which was signed in September 2023. Some may have nothing to do with it. These data cannot tell the two apart, so the size of the separation effect is much less certain than the paper suggests.

**1i. Specification curve.** The chart collects all 81 QCEW estimates from this section.

**Verdict on question 1. There are two separate answers here.**

- **Does his conclusion survive? Yes.** Of the 81 OWEs, only 4 (5%) are below −0.4, and all 4 come from the pooled DD with a California trend line, an estimator that does not fit this data (see 1f). Every estimate from his own two estimators stays above −0.4.
- **Are his timing choices neutral? No.** Dropping COVID, starting the pre-period in 2015 and measuring from 2023Q4 each move his preferred estimate *toward zero*. Reasonable alternatives give OWEs of −0.1 to −0.26 instead of −0.04 to −0.08. Each choice has a defensible reason on its own, but they all point the same way.
- **Why that matters.** Dube's earlier research consistently finds small employment effects, so a reader should notice when his judgment calls line up with that prior. The fair summary is "small", not "essentially zero".
"""

TEXT["B0"] = r"""
## 2. The missing intercept

**The issue.** The textbook synthetic DiD (Arkhangelsky et al. 2021) includes an intercept. Synthetic California only has to move *in parallel* with California before the policy; it can sit at a different level. Dube's version drops the intercept, so synthetic California has to match California's actual level.

**Why he did it, and why that matters for wages.** He fits the state weights on employment and then reuses the same weights for wages. His reason: "no weighted combination of federal-minimum-wage states can match California's wage level". That is true, because every control state pays less than California. But it is only a problem *without* an intercept. With an intercept, the synthetic only has to match the wage *path*, and the level gap stops mattering. So we test all four combinations:

- with or without the intercept;
- with the wage effect using the employment weights (Dube) or its own wage weights.
"""

TEXT["B1"] = r"""
**What we found.**

- **2a. The intercept barely matters for the headline.** Dube's version gives an OWE of −0.08. Adding the intercept gives −0.07. Adding the intercept *and* letting wages have their own weights also gives −0.08. The employment effect hardly moves (−0.59 vs −0.53 in Panel A).
- **Dube's reason for sharing weights is right, but only without the intercept.** Without it, the wage-fitted weights put 100% on New Hampshire, the fit before the policy is poor (a 7.8 log-point gap) and the wage effect drops to +4.6%. With the intercept, the wage weights spread out (New Hampshire 33%, Utah 17%, Wisconsin 15%, Iowa 14%), the fit is good (1.7 log points) and the wage effect is a sensible +6.5%. The chart shows this: the green line (wage weights, no intercept) sits far from California throughout, and the purple line (with intercept) tracks it.
- **2c. The shared employment weights leave a wage pre-trend.** Before the policy, the wage gap between California and its employment-matched synthetic drifts upward by about 0.5% per year over 2015–23, because California's own minimum wage was rising. Wage weights with an intercept cut the size of the pre-period gap by about a third.
- **2d–2e.** The QWI results are the same: OWE +0.06 under all four versions in Panel A. For the triple differences, the intercept moves individual employment effects by up to half a point (for example, full-service from −0.34 to +0.20), but no OWE moves more than 0.08.

**Verdict on question 2. Dropping the intercept is a questionable choice, but here it is harmless.**

- **Why questionable.** It is not the standard version of the method, and it is the only reason his argument for reusing employment weights for wages works.
- **What the textbook version does better.** With the intercept, wage-specific weights give a better wage counterfactual.
- **Why it doesn't matter for the answer.** Every version gives an OWE between −0.07 and −0.13, so his conclusion does not depend on this choice.
"""

TEXT["C0"] = r"""
## 3. Do pre-trends justify the synthetic DiD over the triple differences?

Dube does not throw out the triple differences (DDD). He reports them, but prefers the synthetic DiD because it "matches California's pre-treatment trajectory without requiring a choice of comparison sector". His evidence on pre-trends is visual: he looks at the event-study plots. We make it formal.

**3a. The test.** For each specification we take the pre-policy event-study points and compute two numbers:

- how far they sit from zero on average (root-mean-square, %);
- how steeply they slope (% per year).

To judge whether those numbers are unusually large, we compute the same two numbers for each of the 20 control states playing "fake California". The p-value is California's rank among the 21 states. With 21 states the smallest possible p-value is 1/21 ≈ 0.05, so a p of 0.05 means California is the most extreme state of all.

We run the test over two windows:

- the whole pre-period (2015–23);
- just 2022–23, the window Panel B actually uses.
"""

TEXT["C1"] = r"""
**What we found.**

- **Over 2015–23 the pre-trend argument looks right.** The simple DD *and all three DDD versions* fail for employment: California is the most extreme state, p = 0.05, with pre-period gaps of 5–9%. The synthetic versions pass (p = 0.10–0.33). The full-service DDD, which Dube describes as flat, is flat only after 2022; over the long window it has the biggest pre-trend of all (8.8%).
- **Over 2022–23, the window Panel B relies on, the picture flips.** The simple DD and the full-service DDD pass for employment (p = 0.10–0.14). The synthetic DiD *fails*: its gap slopes upward by 1.2% a year (p = 0.05). The other two DDDs fail as well.
- **3b. Extending the pre-trend into the post-period.** If we assume the pre-trend would have continued and subtract it, the estimates swing widely with the window used to draw the line. For the fast-food synthetic DiD the employment effect ranges from −1.2% to −2.9%; for the simple DD, from −3.5% to −4.8%. Drawing the line through 2015–23 says the simple DD's job loss is really −4.8% (OWE −1.4). But that line extends a catch-up that had already ended, so it overstates the loss.

**Verdict on question 3. Only partly.**

- **What holds up.** The pre-trend argument is a fair reason to prefer the synthetic DiD over the *long* window. Every DD and DDD version, including the full-service one, has a real pre-trend from 2015 to 2023, and the synthetic DiD removes it.
- **What doesn't.** Over the two years right before the policy, the synthetic DiD has a pre-trend of its own while the simple DD and the full-service DDD do not. So pre-trends alone do not make the synthetic DiD the clear winner.
- **What the reader should take from this.** It is safer to treat the full-service DDD (OWE −0.08 in Panel A, +0.07 in Panel B) and the synthetic DiD as two equally credible estimates. Both are small.
"""

TEXT["D0"] = r"""
## 4. Which standard errors can we trust?

**The problem.** With only one treated state, the usual standard errors break down. Clustered standard errors are designed for many treated groups and get one. Dube says so, and uses the Ferman–Pinto placebo method instead:

1. Re-run the estimate pretending each control state was treated.
2. Shrink each fake effect to adjust for the fact that small states are noisier than California.
3. Use the spread of the 20 fake effects as the standard error.

We test this in three steps.

- **4a.** Compute every common type of standard error for the same effect: regular, robust (HC1/HC3), clustered by state, the wild cluster bootstrap that is standard for few treated groups, and Ferman–Pinto with and without the size adjustment. To make sure every method tests the same number, we use a simple before/after comparison over a short window (2022Q1–2023Q4 vs 2024Q2–2025Q3).
- **4b.** Run a *size test*: pretend each control state got the policy when nothing happened, and count how often each method calls the fake effect "significant". A trustworthy 5% test should do that about 5% of the time.
- **4c.** Check the size adjustment that Ferman–Pinto relies on.
"""

TEXT["D1"] = r"""
**What we found.**

- **4b. The usual standard errors fail badly.** In the 160 fake experiments (20 states × 8 outcomes), the share wrongly called significant at 5% was:
  - regular standard errors: 33%;
  - robust standard errors: 40–47%;
  - clustered standard errors: 66%;
  - the wild cluster bootstrap: 0%. With a single treated state it can never reject at all, so it is useless here.

  The placebo methods all land close to the correct 5%: Ferman–Pinto 5.6%, the unadjusted version 4.4%, and the rank versions 4.4–6.2%. Dube is right that clustered standard errors are invalid, and right that a placebo method is the better tool.
- **4c. The size adjustment is too strong.** Ferman–Pinto assumes the noise in a state's estimate shrinks one-for-one with population (a slope of −1 in the chart). In our placebo effects the slope is −0.38, with a 95% interval of −0.68 to −0.08. Small states are noisier than large ones, but by much less than the method assumes. California is by far the largest state, so shrinking every placebo all the way to California's size makes California's standard error too small.
- **4d. What that does to the results.** With the size adjustment the data support, every wage effect stays highly significant (p < 0.001). The simple DD employment effect (−1.4%) loses its significance: p rises from 0.015 to 0.21. Dube's table reports this job loss as significant at p < 0.001. Under the corrected adjustment it is no longer statistically different from zero.
- **The rank version.** With only 20 placebo states, the smallest p-value a rank test can give is 1/21 ≈ 0.048. Dube's reported p-values below 0.001 come from treating the placebo spread as if it were normally distributed, which is an extra assumption.

**Verdict on question 4. Yes, the reasoning holds, but the details need care.**

- **What holds.** Clustered standard errors really are invalid here (66% false positives), and a placebo method is the right replacement.
- **The size adjustment.** Ferman–Pinto's adjustment overstates how much quieter California should be. Correcting it roughly doubles the employment standard errors.
- **Leaving California in.** Notebook 2 found that Dube seems to have kept California in the placebo comparison group. That inflates his wage standard errors and does not affect the employment ones.
- **What it means for the paper.** The net effect *helps* his conclusion. None of the employment effects, including the simple DD's, is statistically significant under the corrected method.
"""

TEXT["E0"] = r"""
## 5. Does weighting by population fix heteroskedasticity?

Dube weights each state by its population. One reason to do this is that estimates for small states are noisier, so they should count less. Weighting by population fixes that noise problem exactly only if a state's noise variance falls one-for-one with its population.

We take the residuals from his main regression (equation 1), with and without the weights, and run four checks:

- **Breusch–Pagan test:** does the residual variance change with state size?
- **White test:** does it change with state size, time, or their squares and interactions?
- **Goldfeld–Quandt test:** are the 10 smaller control states noisier than the 10 larger ones?
- **A plot of each state's residual variance against its population.**

California is left out because its residuals are zero by construction.
"""

TEXT["E1"] = r"""
**What we found.**

- **5a. Both the weighted and unweighted residuals fail the Breusch–Pagan and White tests** (p < 0.001 everywhere). The Goldfeld–Quandt test shows why:
  - without weights, small states are about 3 times noisier than large ones (employment);
  - *with* population weights, the large states become the noisier ones (ratio 0.71 for employment, 0.32 for wages).

  The weights overcorrect.
- **5b. The variance plot gives the reason.** Before weighting, residual variance falls with population, but with a slope of about −0.5, not −1. After weighting, the slope turns positive (+0.4 to +0.7).
- **5c. Weighting by the *square root* of population** matches the data better. It roughly passes the Breusch–Pagan test for employment (p = 0.05), though wages still fail. The estimates barely move: Panel A employment −1.9% vs −1.7%, OWE −0.26 vs −0.24.
- **5d. Errors are strongly correlated over time within each state.** The AR(1) coefficient is 0.91 for employment and 0.76 for wages. Durbin–Watson statistics are far below 2 in nearly every state, and most states fail the Ljung–Box test. This is the classic problem raised by Bertrand, Duflo and Mullainathan (2004), and it is one more reason the regular standard errors in Section 4 fail.

**Verdict on question 5. No, population weights do not fix the heteroskedasticity; they over-correct it.**

- **What the data show.** Weighting by the square root of population would match the data better.
- **Why it doesn't change the conclusion.** The choice of weights moves the employment effect by only about 0.2 points, and inference relies on the placebo method rather than on the regression's own standard errors.
- **Where it does matter.** The same overcorrection shows up in the Ferman–Pinto size adjustment (Section 4c), and there it changes whether the simple DD's job loss counts as statistically significant.
"""

TEXT["F0"] = r"""
## 6. The ghost-gun regression checks

These are the checks we ran on our ghost-gun models, adapted to this setting.

**Skipped, and why.**

- **Variable-selection tools** (VIF, Boruta, best subsets): the model has no control variables to choose between.
- **Count-model checks** (Poisson, overdispersion): the outcomes here are continuous logs, not counts.
"""

TEXT["F1"] = r"""
**What we found.**

- **6a. Normality.** The employment residuals look normal (Jarque–Bera p = 0.69). The wage residuals have fat tails (kurtosis 5.4, p < 0.001), driven by a few unusual state-quarters. Fat tails do not bias the estimates, and the placebo standard errors do not assume normal residuals.
- **6b. Logs.** The Box–Cox test asks which transformation of the outcome fits best (0 = log, 1 = level).
  - *Wages:* the best fit is −0.25, closer to the log than to the level. Dube's logs are reasonable here.
  - *Employment per resident:* the best fit is 0.7, which rejects the log (p < 0.001) but not the level (p = 0.08).

  In practice, logs are what make the effects read as percentages and the OWE an elasticity, and Dube's comparisons with earlier studies rely on that. Worth noting, but not a reason to change.
- **6c. Functional form (RESET).** The long pooled DD fails RESET with regular standard errors (p < 0.001) but passes with clustered ones (p = 0.56–0.60). The failure reflects the catch-up trend that a single before/after dummy cannot capture, which is the same problem as in Section 1f.
- **6d. Trends.** In the long pooled DD, adding a California trend improves the fit a lot by BIC. But the result depends on which trend we pick: linear −4.6%, quadratic −3.1%, spline −1.8%. A trend fitted over 2015–2023 cannot tell us what would have happened in 2024–25, which is why Dube avoids this approach.
- **6e. Fixed effects.** Both state and quarter fixed effects are strongly needed (F-tests, p < 0.001).
- **6f. Influential points.** The most influential observations are all Californian (2022–23 for employment, 2015 for wages). Dropping every point above the usual 4/n cutoff moves the pooled employment effect only from +4.2% to +4.5%.
- **6g. Leave one state out.**
  - *Simple DD:* stable, employment −1.6% to −1.9% whichever control state is dropped.
  - *Synthetic DiD:* depends on Idaho. Dropping Idaho moves the employment effect from −0.6% to −1.6% (OWE −0.08 to −0.19) in Panel A, and from −0.3% to −0.9% in Panel B. No other state matters much.

  A headline estimate that rests this much on one small state should be reported with that caveat.
- **6h. Power.** With these standard errors, the smallest job loss we could reliably detect is about 1.3% (Panel A) to 1.8% (Panel B), an OWE of −0.17 to −0.26. Smaller effects than that could be present and go undetected. The data rule out *large* job losses (OWE below about −0.3), but not small ones.
"""

TEXT["H0"] = r"""
## 8. Are the 20 federal-minimum states the right control group?

Dube's control group is the 20 states that stayed at the federal \$7.25 for the whole sample. They are "clean" because their minimum wage never changed. But a state's choice not to raise its minimum wage is not random. These are mostly Southern, Mountain-West and Plains states, with faster population growth and different economies from California. State fixed effects remove differences in *levels*. If these states were on a different *trend* from California, a difference-in-differences still mixes that trend into the estimated effect. Section 3 showed that this is a real problem for the simple DD: California was steadily catching up with them from 2015 to 2023.

**8a. A wider control group.** Clemens, Edwards and Meer, whose study Dube critiques in his Appendix D, use "non-increasers": every state whose minimum wage did not change during the post-policy window, whatever its level. Using the Department of Labor's state minimum-wage history, four more states qualify for 2023Q4–2025Q3:

- Arkansas: \$11 since 2021;
- Massachusetts: \$15 since January 2023;
- New Mexico: \$12 since January 2023;
- West Virginia: \$8.75 since 2016.

Florida and Virginia were flat at the start of 2024 but raised their minimums later in the window, so they are left out. We re-run only Dube's preferred estimate: the QCEW synthetic DiD for fast food, with state weights fitted on employment.
"""

TEXT["H1"] = r"""
**What we found.** The wider control group changes almost nothing.

- **Panel A:** OWE −0.080 with Dube's 20 states, −0.077 with the 24 non-increasers.
- **Panel B:** −0.044 vs −0.038.
- **The weights:** synthetic California is nearly the same (Idaho 56%, Utah 17%, Pennsylvania 8%, Texas 7%, Georgia 7%). Arkansas is the only new state to get weight, at 4%.

So the result does not depend on drawing the line at exactly \$7.25. One caveat: Massachusetts and New Mexico raised their minimums in January 2023, inside the pre-period, but they get no weight, so this doesn't affect the result.

**8b. Dube's own earlier criticism, turned on this paper.** Before this paper, Dube's best-known work was about this exact problem:

- **Dube, Lester and Reich (2010)** compare counties on opposite sides of a state border.
- **Allegretto, Dube and Reich (2011)** compare states only with others in the same Census division.

Both argue that low-minimum-wage states, mostly in the South, grow on different trends from high-minimum-wage states. They show that using them as controls can produce fake job losses from minimum wages. Their fix is to compare like with like: nearby areas, or the same region.

AB 1228 makes that fix impossible. California's neighbours (Oregon, Washington, Nevada, Arizona) all raised their own minimum wages, so every one of Dube's controls is far from California. Half of them are in the South. His defence is the synthetic DiD, which lets the data pick the control states that track California. That is the same idea as his regional controls, but it chooses on the outcome rather than on location.

We test how much each region matters by dropping one Census region of control states at a time and re-running the preferred estimate.
"""

TEXT["H2"] = r"""
**What we found.**

- **Dropping the South, the Midwest or the Northeast changes little.** The Panel A OWE stays between −0.05 and −0.09, and the employment effect is never statistically significant. The Southern states that Dube's earlier work warned about are *not* what makes his estimate small.
- **Dropping the Mountain West changes the answer.** Without Idaho, Utah and Wyoming, synthetic California becomes Texas (64%) plus Pennsylvania (36%). The job loss grows to −1.6% in Panel A (p = 0.001) and −1.4% in Panel B (p = 0.04), an OWE of about −0.22 in both panels. That is still "small" by Dube's −0.4 cutoff, but now statistically significant. It lines up with the leave-one-state-out result for Idaho in Section 6g.

**Verdict on question 8. The \$7.25 cut-off is fine; the reliance on two Mountain-West states is the weak point.**

- **Widening the group changes nothing.** Adding the non-increaser states leaves the OWE where it was, and dropping all ten Southern states still gives a small, non-significant effect.
- **Idaho and Utah carry the result.** Dube's preferred near-zero estimate rests on two small, fast-growing Mountain-West states whose fast-food employment happened to track California's from 2015 to 2023. Swap them for the next-best match (Texas and Pennsylvania) and you get a −1.6% job loss that is statistically significant. That is exactly the "is the control group really comparable?" question Dube's own earlier work raised, and the paper does not address it.
- **Two things still hold.** The OWE stays above −0.4 even then. The within-California comparison with full-service restaurants (Section 3), which needs no control states at all, also gives a small effect.
"""

TEXT["G0"] = r"""
## 9. Scorecard
"""

TEXT["G1"] = r"""
| Dube's choice | Our verdict | Direction of Dube's choice vs the alternatives | How far does it move his answer? |
|---|---|---|---|
| **Timeline and dropping COVID** | The conclusion survives: his own estimators never give an OWE below −0.4. But the choices are not neutral: dropping COVID, starting in 2015 and measuring from 2023Q4 each push the estimate toward zero. | ⬆ **Toward zero** (smaller job loss) | Synthetic DiD OWE −0.04 to −0.08 → −0.1 to −0.26 under alternatives |
| **Dropping the intercept** | Not the standard method, and it is the only reason his case for shared wage/employment weights works. But it doesn't change the answer. | ↔ **Neutral** | OWE −0.07 to −0.13 across all four versions |
| **Preferring synthetic DiD over DDD on pre-trends** | Fair over 2015–23. Over 2022–23 the synthetic DiD has its own pre-trend and the full-service DDD does not. Treat them as equals. | ⬆ **Toward zero** compared with the simple DD and two of the DDDs; ↔ neutral compared with the full-service DDD | Simple DD OWE −0.24 vs synthetic −0.08; full-service DDD −0.08 / +0.07 |
| **Ferman–Pinto instead of clustered SEs** | Right call: clustered SEs give 66% false positives, placebo methods about 5%. But the size adjustment is too strong (slope −0.38, not −1), and California seems to have been left in the placebo pool. | ⬇ **Against him:** makes the simple DD job loss look significant. ↔ No effect on the point estimates. | Corrected, the simple DD job loss is no longer significant (p 0.015 → 0.21) |
| **Population weights** | Over-correct the heteroskedasticity. Square-root weights fit the data better. | ⬆ **Slightly toward zero** | Simple DD OWE −0.24 vs −0.26 with square-root weights; employment effect moves by about 0.2 points |
| **20 federal-minimum control states** | The \$7.25 cut-off doesn't matter: the 24 non-increaser states give the same answer, and so does dropping every Southern state. But the estimate rests on Idaho and Utah, the weakness Dube's own earlier work on distant controls points to. | ↔ **Neutral** for the \$7.25 cut-off; ⬆ **toward zero** through the reliance on Idaho and Utah | OWE −0.08 → −0.08 (non-increasers); −0.22 and significant without the Mountain West |

Key: ⬆ toward zero means Dube's choice gives a *smaller* job loss than the alternatives we tested. ⬇ means it makes the job loss look larger or more significant. ↔ means little or no difference.

**Overall.** We need to separate two questions.

**Does his conclusion survive? Yes.** Under every test we ran, wages rose about 7% and the employment response is small (OWE above −0.4).

**Were his choices neutral? No.** Counting every judgment call we tested:

- **Seven push the job-loss estimate toward zero:** dropping COVID, starting in 2015, measuring from 2023Q4, preferring the synthetic DiD, using jobs per resident, weighting by population, and a synthetic control dominated by Idaho and Utah.
- **Two push the other way:** Ferman–Pinto's size adjustment, which makes the simple DD's job loss look significant, and choosing Panel A over Panel B as his headline.

Each choice is defensible on its own, and Dube is unusually open about reporting alternatives (32 estimates plus Panel B). But nothing was registered in advance, and he has a known prior from earlier research. So his preferred estimate is best read as the near-zero end of a plausible range of about −0.04 to −0.26, not its center. Specifically:

- **"Essentially zero" is too strong.** Reasonable alternative choices put the OWE between about −0.1 and −0.26.
- **The separation effect is sensitive to the starting point.** It ranges from −12% to −22%, because California's separation rate was already falling before the law took effect.
- **His preferred near-zero estimate leans on Idaho and Utah.** Without the Mountain-West control states, the synthetic estimate becomes a statistically significant −1.6% job loss (OWE −0.22).
"""
