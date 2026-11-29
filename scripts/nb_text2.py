TEXT = {}

TEXT["title"] = r"""
# AB 1228 replication, notebook 2: re-estimating Dube's results

Notebook 1 rebuilt Dube's data and showed that simple before-and-after comparisons already come close to his Tables 1 and 2. This notebook runs his actual estimators and checks every headline number in the paper against ours.

| Section | Contents |
|---|---|
| 0 | Setup and Dube's published numbers |
| 1 | Two checks that our code is right before we use it |
| 2 | Table 1 (QCEW): effects on wages and employment |
| 3 | Figure 2: effects quarter by quarter |
| 4 | The synthetic California and its state weights (Figure 3) |
| 5 | Table 2 (QWI): wages, employment and separations |
| 6 | Table C1: how sensitive the synthetic DiD is to its settings |
| 7 | How Dube's standard errors were built |
| 8 | Summary |

All estimation code lives in `scripts/ab1228.py`, so notebook 3 (the critique) can reuse it.
"""

TEXT["BG"] = r"""
## Background: what we are replicating

**Premise.** On April 1, 2024, California's AB 1228 set a \$20 minimum wage for fast-food chains with 60+ locations. Dube compares California with 20 states that stayed at the federal \$7.25, to ask whether pay rose and whether jobs were lost. Notebook 1 covers the data in detail.

| | |
|---|---|
| **Treated state** | California |
| **Control states** | 20 states at the federal \$7.25 minimum |
| **Industry** | Fast food (NAICS 722513, limited-service restaurants) |
| **Data** | QCEW 2015Q1–2025Q3; QWI 2015Q1–2024Q4; COVID quarters (2020–21) dropped |
| **Post-period** | 2024Q2 onward (2024Q1 skipped as a transition quarter) |

| Dependent variable (log, seasonally adjusted) | Source |
|---|---|
| Average weekly wage | QCEW |
| Average monthly earnings | QWI |
| Fast-food jobs per resident | QCEW, QWI |
| Separations per job | QWI |

**Key summary number.** The own-wage elasticity (OWE) is the % change in jobs ÷ the % change in wages. Dube calls an OWE above −0.4 "small".

| Model | What it compares |
|---|---|
| **DD** (his eq. 1, event study) | California fast food vs population-weighted control states |
| **DDD** × 3 | Same, after first subtracting a comparison sector within each state: full-service restaurants, a low-wage composite, or all other private jobs |
| **SDID / SDDD** (his preferred) | Same as DD/DDD, but the controls are reweighted into a "synthetic California" that tracks its pre-2024 path |

| Reported as | "Before" period |
|---|---|
| Panel A | the single quarter 2023Q4 |
| Panel B | the average of 2022Q1–2023Q3 |

**Standard errors** come from the Ferman–Pinto placebo method: each control state is treated as a fake California, and the spread of those 20 fake effects sets the standard error.

**What we replicate:** Table 1 (QCEW), Table 2 (QWI), Table C1 (SDID settings), and Figures 2 and 3.

**His headline result:** wages up about 7%, with a preferred OWE of about −0.04.
"""

TEXT["S0"] = r"""
## 0. Setup

We load the same QCEW, QWI and population data as notebook 1 and build Dube's outcomes. Every outcome is in logs, so a change of 0.01 is roughly a 1% change. We report effects multiplied by 100, so they read as percent.

- **Wage.** QCEW: average weekly wage. QWI: average monthly earnings of workers employed at the start of the quarter.
- **Employment.** Plain DD: fast-food jobs per resident. Triple-difference (DDD) versions: fast-food jobs relative to jobs in a comparison sector in the same state.
- **Separations (QWI only).** Separations per job.

Each series is seasonally adjusted state by state, the way Dube does it (see notebook 1, Section 4).

The OWE (own-wage elasticity) is the employment effect divided by the wage effect. It answers: "for each 1% the policy raised wages, by how many % did employment change?" Dube calls an OWE above −0.4 "small".
"""

TEXT["V0"] = r"""
## 1. Checking our code first

Before we trust any number, we run two checks.

**Check 1.** Dube's main regression (his equation 1) regresses each outcome on state fixed effects, quarter fixed effects and a separate dummy for California in every quarter except the base quarter, 2023Q4. With only one treated state, each California dummy has a simple meaning: California's change since 2023Q4 minus the average change in the control states over the same period, where the average weights each state by its population. Our code uses this shortcut, so we confirm it gives exactly the same answer as running the full regression.

**Check 2.** The synthetic difference-in-differences (SDID) estimator is newer and easy to get wrong. It builds a "synthetic California" from a weighted mix of control states that tracks California's path before the policy. We test our code on the example in the paper that introduced the method (Arkhangelsky et al. 2021): California's 1989 cigarette tax. If our code is right, it should reproduce their published effect of −15.6 packs per person.
"""

TEXT["V1"] = r"""
Both checks pass. The shortcut matches the full regression to more than ten decimal places. Our SDID code reproduces the published tobacco-tax effect (−15.6) and the published state weights to three decimals. Any gap between our numbers and Dube's below therefore comes from the data or from choices Dube made, and not from a coding mistake on our side.

One technical note. The textbook version of SDID lets synthetic California sit at a different *level* from real California and only asks it to follow the same *path*; this is the "intercept". Dube's Appendix C leaves the intercept out, so his synthetic California must match the level as well. Our code does both: the textbook version for the tobacco check, Dube's version for his tables. Notebook 3 asks whether leaving it out matters.
"""

TEXT["T0"] = r"""
## 2. Table 1: wages and employment in the QCEW

Table 1 has two kinds of estimates.

- **Simple DD and DDD** (left side of his table). California's change minus the population-weighted change in the 20 control states. The three DDD versions first subtract a comparison sector inside each state: full-service restaurants, a low-wage composite (other food and accommodation, retail and transport, administrative services) or all other private jobs.
- **Synthetic DD and DDD** (right side). The same comparison, except that the "control group" is the synthetic California built from a weighted mix of states.

Each comes in two panels, which differ in the "before" period they compare against:

- **Panel A** compares the post-period average (2024Q2–2025Q3) with the single quarter 2023Q4.
- **Panel B** compares it with the average of 2022Q1–2023Q3.

Standard errors use Dube's placebo method (Ferman–Pinto). We pretend each control state was the treated one, re-run the whole estimate, and use the spread of those 20 fake effects to judge how big a real effect needs to be before it stands out from noise. Section 7 explains one detail of how he did this.
"""

TEXT["T1"] = r"""
**What we found.**

*Simple DD and DDD.* Fourteen of the sixteen numbers are within half a point of Dube's. The main estimate (Panel A, fast food) gives a wage effect of +7.3% against his +7.5%, and an employment effect of −1.7% against his −1.4%. That makes the OWE −0.24 against his −0.19, still "small" by his own cutoff. Two cells are off by more:

- *Panel A wage against all other private jobs.* +5.4 for us vs +7.6 for him. Notebook 1 traced this to California's private-sector bonus season: the average wage of all private jobs jumps every fourth quarter, and Panel A uses a single fourth quarter (2023Q4) as its starting point. Panel B averages seven quarters and matches him (+4.8 vs +4.7).
- *Panel A employment against full-service restaurants.* −0.6 vs −0.4, close enough to be data revisions.

*Synthetic DD and DDD.*

- **Panel B matches closely.** For the fast-food DD, the wage effect is +6.7 against his +6.7 and the employment effect −0.3 against −0.0.
- **Panel A is further off.** His preferred estimate is +7.4% wages and −0.6% employment for us, against +7.0% and −0.3% for him. The OWE is −0.08 against −0.04: both tiny, and both well inside "small".
- **Two Panel A triple differences are much further off.** Against the low-wage composite and against all other private jobs, our employment effect is −1.1 to −1.3 while his is close to zero.

The reason is the same as above. Panel A rests on one quarter, and the synthetic version leans heavily on a handful of small states, so small data revisions in that one quarter get magnified. BLS revises the QCEW every quarter, and we pulled the data roughly ten months after Dube did.

*Standard errors.* Our employment standard errors are within 0.1 of his almost everywhere. Our wage standard errors for Panel A are a bit smaller. Every effect that is statistically significant in his table is significant in ours, and every one that is not significant stays not significant.
"""

TEXT["E0"] = r"""
## 3. Figure 2: effects quarter by quarter

An event-study plot shows the effect separately for every quarter, measured from 2023Q4. The quarters before the policy are a check: if California and its comparison group were moving together before April 2024, those points should sit near zero. Points that drift up or down before the policy are a "pre-trend", and they make the post-policy points harder to believe. Navy circles are the simple DD/DDD estimates. Red squares are the synthetic versions. Bars are 95% confidence intervals from the placebo standard errors.
"""

TEXT["E1"] = r"""
**What the figure shows.**

- **Employment, simple DD (navy, right column).** The pre-period points climb steadily from about −12% in 2015 to 0 in 2023. California's fast-food sector was catching up with the control states for years before the policy. A simple DD therefore risks reading the end of that catch-up as a policy effect, which is the problem Dube highlights.
- **Employment, synthetic version (red).** It removes most of that climb. The pre-period points sit near zero, and the post-period points dip only slightly.
- **Wages (left column).** Both versions show a jump of about 6–9% the quarter the law took effect, which is about as clean as a policy effect gets. The pre-period wage points also climb from 2015 to 2019. California's own state minimum wage rose from \$9 to \$15.50 over those years, so its fast-food wages were already outgrowing the control states'. The synthetic version does not remove this wage trend, because its state weights were chosen to match *employment*. Notebook 3 comes back to this.
"""

TEXT["W0"] = r"""
## 4. The synthetic California

SDID picks a weight for each control state so that the weighted mix tracks California's fast-food employment rate from 2015 to 2023, leaving out the COVID years. Dube reports that his mix is mostly Idaho, plus Utah, Pennsylvania, Texas and Georgia. A small penalty (the "ridge penalty") stops the method from putting all the weight on one state. The weights must be non-negative and add up to one (the "simplex constraint"), so the synthetic California is a true average of real states.
"""

TEXT["W1"] = r"""
**What we found.** Our synthetic California is built from the same five states as Dube's, in a similar order: Idaho 56%, Utah 19%, Texas 9%, Pennsylvania 9%, Georgia 8%. His is Idaho 61%, Utah 22%, Pennsylvania 7%, Texas 7%, Georgia 4%. The figure shows why the method appeals: the dashed red line tracks California's fast-food employment rate far better than the plain average of the controls (dotted blue line), including California's 2015–2019 catch-up.

The synthetic line sits right on top of California *in levels*. That only happens because Dube left out the intercept; the textbook version would only need to match the shape of the line. A synthetic California that is more than half Idaho is also fragile: anything unusual in Idaho's data moves the estimate. Notebook 3 tests both points.
"""

TEXT["Q0"] = r"""
## 5. Table 2: the QWI

The QWI comes from Census payroll records and counts jobs differently from the QCEW (see notebook 1, Section 5). It ends in 2024Q4, so the post-period is only three quarters (2024Q2–2024Q4). It also lets us look at separations: workers leaving their jobs, whether they quit or were let go. Dube's story is that a higher wage makes workers less likely to quit, which is what a monopsony model predicts.
"""

TEXT["Q1"] = r"""
**What we found.**

*Simple DD and DDD.* All 24 of the QWI numbers are within about one point of Dube's. The fast-food DD gives wages +7.2% (his +7.6%), employment −0.4% (his −0.3%) and separations −12.2% (his −12.7%). Our QWI data come from a later Census release (June 2026) than his (January 2026), so small differences are expected.

*Synthetic versions.*

- **Panel B matches almost exactly.** For example, fast food: wages +6.0 (his +6.0), employment +0.8 (his +0.9), separations −22.3 (his −21.7).
- **Panel A does not.** Our wage effect is +8.0 against his +5.6, and our separation effect is −13.0 against his −19.0.

When Panel B matches and Panel A does not, the difference sits in the single quarter 2023Q4. With only three post-policy quarters, a few heavily weighted small states and a newer data release, that one quarter moves the result a lot. Our separation-rate weights also put 90% on Wisconsin, so that estimate rests on one comparison state.

*One thing to notice.* California's fast-food separation rate was already falling sharply through 2023, before the law took effect in April 2024. That is why the separation effect is about −12% when measured from 2023Q4 and about −22% when measured from the 2022–23 average. The bill was signed in September 2023, so some of the drop may be employers and workers reacting early. Some of it may also have nothing to do with the policy.
"""

TEXT["C0"] = r"""
## 6. Table C1: sensitivity of the synthetic DiD to its settings

Dube's Appendix C changes one setting of the synthetic DiD at a time and shows that his preferred estimate barely moves. We re-run the same seven rows:

- **Rows 2–4** change the size of the ridge penalty.
- **Row 5** lets the wage and employment estimates use separate state weights.
- **Row 6** drops the rule that weights must be non-negative and sum to one.
- **Row 7** is his check against the Stata `sdid` command. That command uses the textbook version with an intercept, so we use our textbook version (validated in Section 1) in its place.
"""

TEXT["C1"] = r"""
**What we found.** Our rows move in the same directions as Dube's, but not by the same amounts.

- **Row 1, our baseline.** OWE −0.08 against his −0.04.
- **Rows 2–4, the penalty size.** It changes the OWE from −0.04 to −0.12 for us and from −0.01 to −0.05 for him. Even at its most negative, the effect stays far from the −0.4 line that separates "small" from "medium".
- **Row 5, separate weights.** As he reports, this lowers the wage effect, to +4.6 for us and +5.2 for him. When fitted to wages, the weights pile onto New Hampshire.
- **Row 7, the textbook version with an intercept.** It matches his Stata check almost exactly: wages +6.84 vs +6.85, employment −0.50 vs −0.46, OWE −0.072 vs −0.068.

Because the textbook version is the one where our code and his agree best, notebook 3 uses it as the main comparison point when it asks whether dropping the intercept matters.
"""

TEXT["F0"] = r"""
## 7. How Dube's standard errors were built

The placebo standard error comes from pretending, one at a time, that each of the 20 control states got the policy, and measuring the fake "effect" each time. The question is what each fake-treated state gets compared with.

- **(a) The standard way.** Compare it with the other 19 control states. California is left out because it really was treated.
- **(b) California kept in.** Compare it with the other 19 controls *plus California*.

Under (b), California's real 7% wage jump leaks into every fake comparison, which inflates the wage standard errors. We compute both versions and see which one reproduces Dube's published numbers.
"""

TEXT["F1"] = r"""
**What we found.** Version (b), with California left in the comparison group, reproduces Dube's standard errors much better. On average it is half as far from his wage standard errors (0.09 vs 0.18) and also closer on employment. In Panel B it matches almost exactly.

So Dube most likely left California, the treated state, inside the comparison group of each placebo run. Because California's wages really did jump about 7%, every fake "effect" picks up part of that jump. This makes the wage standard errors larger than they should be, which is conservative: it makes significant wage effects harder to find, not easier. The employment standard errors barely change either way, because California's employment hardly moved. Notebook 3 looks at whether this placebo method is the right tool in the first place.
"""

TEXT["Z0"] = r"""
## 8. Summary
"""

TEXT["Z1"] = r"""
**Bottom line.** Dube's main conclusions replicate with today's public data:

- Wages rose about 7%.
- The employment effect is small: the OWE lies between about −0.4 and +0.3 across all 32 versions.
- His preferred synthetic estimate is close to zero: an OWE of −0.08 for us vs −0.04 for him.
- Separations fell sharply.

**Gaps we could not close.**

1. **The simple DD employment effect is about 0.3 points more negative for us.** The gap carries over into the synthetic version. The likely cause is BLS data revisions since Dube's download.
2. **The Panel A synthetic estimates drift.** This hits the triple differences and the QWI wage and separation effects. Panel A rests on one quarter, and the synthetic method leans on a few small states, so small data changes get magnified. Panel B, which averages seven quarters, matches him closely throughout.
3. **His placebo standard errors appear to keep California inside the comparison group.** That makes his wage standard errors conservative.

Those three points, plus the questions about his design choices, are the starting point for notebook 3.
"""
