TEXT = {}

TEXT["title"] = r"""
# AB 1228 replication, notebook 1: the paper, the data and descriptive statistics

**Paper.** Arindrajit Dube (2026), "Labor Market Effects of California's \$20 Fast-Food Minimum Wage," NBER Working Paper 35171.

This notebook has two parts. Part A summarizes the paper: its question, the theory behind it, the data, the estimation, the assumptions it rests on, and a log of every design decision Dube makes with the reason he gives. Part B pulls the same public data (QCEW and QWI), rebuilds his variables, describes them in the style of our ghost-gun EDA, and checks every descriptive number in the paper that we can reproduce without running his regressions.

| Section | Contents |
|---|---|
| A1–A6 | The paper: question, theory, data, estimation, assumptions, decision log |
| B0–B4 | Setup and variable construction (QCEW, QWI, population) |
| 1 | Data checks: shape, keys, missing values, suppression, logical consistency |
| 2 | Univariate: summaries, histograms, QQ plots, Jarque–Bera, boxplots and outliers |
| 3 | California vs the control states over time (Figure 1 replica) |
| 4 | Seasonality and seasonal adjustment (Figure 3 replica) |
| 5 | QCEW vs QWI: how the two employment measures line up |
| 6 | A raw difference-in-differences preview against Tables 1 and 2 |
| 7 | California fast food by firm size |
| 8 | Summary: our numbers vs Dube's |

The data are pulled by `scripts/pull_data.py`. Provenance, URLs and checksums are in `data/raw/SOURCES.md`.
"""

TEXT["A1"] = r"""
# Part A. The paper

## A1. Research question and motivation

California's AB 1228 raised the minimum wage for workers at fast-food chains with 60 or more establishments nationwide to \$20 an hour on April 1, 2024. Everyone else, including independent restaurants and full-service restaurants, stayed on the state minimum of \$16. At about 77 percent of California's median hourly wage (a Kaitz index of 0.77), this is the highest wage floor any group of US fast-food workers has faced.

Dube asks how much fast-food employment fell, if at all, relative to how much wages rose. The summary measure is the own-wage elasticity of employment (OWE), the percent change in employment divided by the percent change in the average wage.

The policy is a demanding test because it combines a very high bite with partial coverage. Customers can switch to uncovered competitors, and firms can reorganize across covered and uncovered categories, so a standard competitive model would predict larger job losses here than for an ordinary minimum-wage increase.

Two earlier papers reach different answers with the same QCEW data. Clemens, Edwards and Meer (2025, "CEM") report a median OWE of −0.40, while Sosinskiy and Reich (2026, "SR") prefer −0.12. Dube shows that much of the gap comes from the choice of within-state comparison sector and from how each design handles California's unusual pre-2024 employment path.

His contributions are fourfold. He uses synthetic difference-in-differences (SDID) to deal with a single treated state whose pre-period path is nonlinear. He brings in newly released 6-digit QWI data, which add a second employment measure, worker flows (separations) and firm-size detail. He explains why QCEW and QWI disagree. And he benchmarks the result against 27 post-2010 state minimum-wage increases.
"""

TEXT["A2"] = r"""
## A2. Theoretical framework

**Competitive benchmark.** A binding wage floor moves firms up their labor demand curve, so employment falls, and the OWE equals the (negative) elasticity of labor demand. Partial coverage makes this worse: if customers can buy from uncovered firms, covered firms face more elastic product demand and should cut more jobs.

**Monopsony and turnover.** If each firm faces an upward-sloping labor supply curve, a higher wage makes jobs harder to quit. Fewer quits mean lower vacancy, recruiting and training costs, which offsets part of the wage cost, so employment can fall very little or even rise. The testable signature is a large drop in separations at the firms whose wages rose. Dube compares his separation elasticities with Dube, Lester and Reich (2016), who find about −1.1 for restaurant workers, and with firm-level quit elasticities of −1 to −3.

**Why partial coverage matters for quits.** Quits respond to a firm's wage relative to its workers' outside options. An ordinary minimum wage raises pay at most competing employers too, so relative wages move less than the gross wage. AB 1228 raised pay only at covered chains, so their relative wage rose by close to the full amount, and the quit response should be larger than usual.

**OWE as a welfare statistic.** Total earnings in the sector change by about (1 + OWE) × (wage change). Any OWE above −1 means fast-food workers as a group earn more. Dube and Lindner (2024) call OWEs above −0.4 "small" and −0.4 to −0.8 "medium."
"""

TEXT["A3"] = r"""
## A3. Data

| | QCEW (BLS) | QWI (Census LEHD) | Population (Census) |
|---|---|---|---|
| Unit | state × industry × quarter | state × industry × quarter (also × firm size) | state × year (July 1) |
| Window used | 2015Q1–2025Q3 | 2015Q1–2024Q4, release R2026Q1 | 2010–2025, interpolated to quarters |
| Employment | average of the three monthly counts of workers paid in the pay period containing the 12th | `Emp`: jobs held on the first day of the quarter (same employer in this and the previous quarter) | — |
| Wage | average weekly wage = total quarterly wages / employment / 13 | `EarnBeg`: average monthly earnings of beginning-of-quarter workers | — |
| Extra | — | separations (`Sep`), firm-size bins | used for jobs per capita and weights |

**Industries.** The treated sector is NAICS 722513, limited-service restaurants. The comparison sectors for triple differences are full-service restaurants (722511); a low-wage non-fast-food composite made of (NAICS 72 − 722513), the trade/transportation/utilities supersector 1021 (in QWI, NAICS 22, 42, 44–45, 48–49) and NAICS 56; and all private employment except fast food.

**States.** California is compared with the 20 states whose binding minimum wage stayed at the federal \$7.25: AL, GA, IA, ID, IN, KS, KY, LA, MS, NC, ND, NH, OK, PA, SC, TN, TX, UT, WI, WY. Four other states without recent increases (AR, MA, NM, WV) are excluded because their floors are above \$7.25.

**Population.** He splices the 2010–2019 intercensal estimates with the 2020–2025 estimates and interpolates to quarters linearly in logs, anchored at Q3 (July 1). Employment enters as jobs per capita.

**Treatment of time.** COVID quarters (2020Q1–2021Q4) are dropped. Every series is seasonally adjusted by state and industry with factors estimated on 2015–2019.
"""

TEXT["A4"] = r"""
## A4. Estimation

**Event-study DD (equation 1).** For the log outcome $y_{st}$ of state $s$ in quarter $t$,

$$y_{st} = \sum_{\tau \neq 0} \beta_\tau \, \mathbf{1}[s = \text{CA}] \, \mathbf{1}[t - t^* = \tau] + \alpha_s + \gamma_t + \varepsilon_{st},$$

with state and quarter fixed effects, population weights, and base quarter $t^* = $ 2023Q4. The headline numbers average the post-period coefficients. Panel A measures the post average against 2023Q4. Panel B measures it against the average of 2022Q1–2023Q3. 2024Q1 is a transition quarter and is left out of both windows.

**Triple differences (DDD).** The outcome becomes the log gap between fast food and a within-state comparison sector, $\ln Y^{FF}_{st} - \ln Y^{comp}_{st}$, for each of the three comparison sectors above.

**Synthetic DD (SDID, the preferred estimator).** Following Arkhangelsky et al. (2021), SDID picks weights on control states and on pre-period quarters so that the weighted controls track California's pre-2024 employment path. The weights are estimated on log employment per capita and then reused for wages. Applied to the DDD outcomes it is called "SDDD."

**Inference.** With one treated state, clustered standard errors are not valid. He uses Ferman–Pinto placebo standard errors: each control state is treated as if it were California, each placebo effect is rescaled by $\sqrt{pop_j / pop_{CA}}$, and the standard deviation of the rescaled placebos is the SE. OWE = (employment effect) / (wage effect), with a delta-method SE.

**Scale.** Four outcome definitions × DD/SDID × two base-period panels × two data sources gives the 32 OWE estimates in Tables 1 and 2. On top of that come firm-size splits (Table 4), separation rates (Appendix A), a long-difference benchmark on 27 state events (Figure 6, Table 3), a model of the QCEW–QWI gap (Appendix B), SDID tuning checks (Appendix C), and a step-by-step reconciliation with CEM (Appendix D).

**Headline results.** Wages rose about 7 percent. The QCEW DD OWE is −0.19 and the QCEW SDID OWE is −0.04. QWI OWEs run from −0.10 to +0.26. Across all 32 specifications the range is −0.29 to +0.26. Separations fell 13–25 log points, an implied separation elasticity of −1.7 to −4.2, concentrated in the 500+ employee bin where the law binds.
"""

TEXT["A5"] = r"""
## A5. Assumptions the analysis rests on

Some of these Dube states and defends; others are implicit in the design. We mark which is which, because the implicit ones are natural targets for our critical evaluation.

| # | Assumption | Stated or implicit | Where it bites |
|---|---|---|---|
| 1 | **Parallel trends (DD):** absent AB 1228, California fast food would have moved like the population-weighted average of the 20 control states after 2023Q4. | Stated, and he argues it is doubtful because CA converged on the controls in a nonlinear way over 2015–2023 | DD estimates; motivates SDID |
| 2 | **SDID counterfactual:** a convex combination of control states (mostly ID, UT, PA, TX, GA) that tracks California's 2015–2023 employment path would have kept tracking it in 2024–25. | Stated | Preferred estimate |
| 3 | **Employment weights work for wages:** the SDID weights fitted on employment give a valid counterfactual for wages, even though no mix of \$7.25 states matches California's wage level. | Stated, with a reason (wage-fitted weights put 100% on New Hampshire) | SDID wage effect and hence the OWE |
| 4 | **DDD comparison sectors are untreated:** full-service restaurants, the low-wage composite and all non-FF private employment are not affected by AB 1228, and their gap to fast food has parallel trends. | Stated for the spillover part; he points to the near-zero full-service wage response | DDD estimates |
| 5 | **Controls are clean:** \$7.25 states had no minimum-wage changes and no spillovers from California. | Stated (the reason AR, MA, NM, WV are dropped) | All estimates |
| 6 | **No anticipation before 2024Q1.** The bill was signed in September 2023, so 2023Q4 could already be affected; Panel B is his check. | Stated | Panel A base |
| 7 | **Stable seasonality:** seasonal factors from 2015–2019 still describe 2022–2025. | Implicit | Event-study plots; DD |
| 8 | **Accurate population denominators** across the 2019/2020 splice of Census vintages. | Stated (he notes a small level shift) | DD on employment per capita |
| 9 | **QWI `Emp` is the right stock measure;** QCEW over-counts when turnover is high. The size of that bias comes from a model with uniform turnover, biweekly pay periods and a steady state. | Stated, with a model and two empirical checks | Choice of QWI as the more credible source |
| 10 | **Separations are mostly quits,** so their fall reflects workers staying, not fewer layoffs. QWI does not split quits from layoffs. | Implicit | Monopsony interpretation |
| 11 | **Firm-size bins proxy coverage:** 60+ establishment chains fall in the 500+ bin; small franchisees of covered chains sit in small bins. | Stated | Firm-size gradient |
| 12 | **Placebo inference is valid:** control states' placebo effects, rescaled by $\sqrt{pop}$, describe California's sampling noise. | Stated (Ferman–Pinto) | All standard errors and p-values |
| 13 | **Average wage measures the policy's wage effect.** If low-paid workers lost jobs, the average wage would rise for composition reasons and the OWE would be biased toward zero. | Implicit | OWE denominator |
| 14 | **Data revisions are minor:** his QWI vintage (R2026Q1) and QCEW pull describe the same economy as later vintages. | Implicit | Replicability |
"""

TEXT["A6"] = r"""
## A6. Decision log: what Dube chose and why

| # | Decision | Dube's justification | Our note for the replication |
|---|---|---|---|
| 1 | Treated sector = NAICS 722513 (limited-service restaurants) | It is the fast-food industry; QWI only now publishes it at 6 digits | Includes uncovered small chains and independents, so effects are diluted (he acknowledges this in §4.1) |
| 2 | Controls = 20 states at \$7.25; drop AR, MA, NM, WV | Guards against lagged effects of recent minimum-wage increases | Controls are mostly Southern/Mountain states and differ from CA in level and seasonality |
| 3 | Sample from 2015Q1 | Not stated | Long enough to show the 2015–2019 convergence that drives the DD pre-trend |
| 4 | Drop 2020Q1–2021Q4 | COVID quarters (no further detail) | Leaves a gap; seasonal factors and SDID weights are fitted around it |
| 5 | Base quarter 2023Q4 | Sits between CEM (Sept 2023) and SR (2024Q1); lets any 2024Q1 anticipation fall in the post period | Bill signed Sept 2023, so 2023Q4 itself could be contaminated |
| 6 | 2024Q1 treated as a transition quarter, excluded from both windows | Possible anticipation right before April 1 | — |
| 7 | Panel B: base = mean of 2022Q1–2023Q3 | Less sensitive to one noisy base quarter and to anticipation in 2023Q4 | We compute both panels |
| 8 | Seasonal adjustment by state and industry: 2×4 centered moving average on 2015–2019, average deviations by quarter, subtract | Quarter fixed effects remove only the average seasonal pattern, and CA's seasonality is much flatter than the controls'; the moving-average method separates trend from season better than a regression with year effects | We implement it exactly and check the "flatter seasonality" claim |
| 9 | Employment as jobs per capita | Normalizes for different population growth; worth about 0.07–0.09 in OWE against CEM (App. D) | Requires the population splice |
| 10 | Population weights | Standard in this literature (Cengiz et al. 2019) | — |
| 11 | Three DDD comparison sectors (full-service, low-wage composite, all non-FF) | Brackets SR (full-service) and CEM (all non-FF); the composite is in between | The composite is supposed to use only cells complete for all control states (fn. 11). We find NAICS 72 suppressed for ND and WY in 2025Q1 |
| 12 | SDID as the preferred estimator | One treated unit, so idiosyncratic pre-trends do not average out; SDID matches the pre-trajectory without choosing a comparison sector | Main object of the later regression notebook |
| 13 | SDID weights fitted on employment, reused for wages | Wage-specific weights put 100% on New Hampshire; no \$7.25 mix matches CA's wage level | Row 5 of Table C1 shows the alternative (OWE −0.049) |
| 14 | ADHS ridge penalty; own implementation in Python | Standard; validated against Stata `sdid` (Table C1) | Table C1 gives us targets for our own SDID code |
| 15 | Ferman–Pinto placebo SEs scaled by $\sqrt{pop_j/pop_{CA}}$ | Clustered SEs invalid with one treated state | 20 placebos give a coarse distribution |
| 16 | OWE = ratio of averaged post effects; delta-method SE | Standard | Ignores covariance between wage and employment effects |
| 17 | QWI R2026Q1 6-digit files as a second source | First use of these data; adds flows and firm size | Only Arkansas survives in the R2026Q1 archive, so we use R2026Q2 |
| 18 | Treat QWI `Emp` as the more credible employment measure here | QCEW double counts positions that turn over within a pay period, and the policy cut turnover | We check the size of the QCEW–QWI gap and its link to separations |
| 19 | QWI wage = `EarnBeg` | Matches the beginning-of-quarter employment concept | — |
| 20 | Firm-size heterogeneity using QWI bins (0–19 … 500+) | Coverage depends on chain size; a monotone gradient argues against a generic CA shock | Bins measure national firm size, not establishment counts |
| 21 | SDID for separations uses the separation rate's own weights | Not discussed beyond the table notes | — |
| 22 | Benchmark against 27 post-2010 state events with long differences, scaled by Δlog(MW) | Puts AB 1228 on a common Kaitz axis | Outside the scope of this notebook |
| 23 | Step-by-step reconciliation with CEM (App. D) | Shows which choices move the OWE: detrending, comparison sector, per-capita scaling, windows, SDID, and the data source | Good template for our discrepancy section |
"""

TEXT["B0"] = r"""
# Part B. Data

## B0. Setup

All data come from public sources with no login. `scripts/pull_data.py` downloads them:

- **QCEW** from the BLS open-data API (`data.bls.gov/cew/data/api/{year}/{qtr}/industry/{code}.csv`), private ownership, every state, 2015Q1–2025Q4, for NAICS 722513, 722511, 72, 56, supersector 1021 and the private total (10).
- **QWI** from the LEHD bulk files (`lehd.ces.census.gov/data/qwi/R2026Q2/{state}/`), files `se_f_gs_n6_op_u` (6-digit NAICS) and `se_f_gs_ns_op_u` (sectors), plus `se_fs_gs_n6_op_u` (firm size, California only). We keep all-worker rows (sex 0, education E0). Dube used the Census API, which now requires a key; the bulk files hold the same tabulations.
- **Population** from the Census Bureau: `sc-est2020int-alldata6.csv` (2010–2019 intercensal) and `NST-EST2025-ALLDATA.csv` (Vintage 2025).

**Vintage.** Dube used QWI release R2026Q1 (January 2026). The Census archive for R2026Q1 now holds only Arkansas, so we use R2026Q2 (June 2026), the closest complete release. QWI revises past quarters a little with each release, so small differences from his numbers are expected. Our QCEW pull (November 2026) also includes later revisions to the 2025 quarters.
"""

TEXT["B1"] = r"""
## B1. Raw files: shape and structure
"""

TEXT["B2"] = r"""
## B2. Population

Dube interpolates annual July-1 estimates to quarters, linearly in logs and anchored at Q3, after splicing two Census vintages. We do the same. The second cell measures the size of the 2019→2020 splice against each state's normal growth, since a jump there would show up as a fake change in jobs per capita.
"""

TEXT["B3"] = r"""
## B3. QCEW variables

Quarterly employment is the mean of the three monthly counts. The weekly wage is total quarterly wages divided by employment and by 13, which is how BLS defines `avg_wkly_wage`; the first cell confirms that our formula reproduces the BLS figure. Suppressed cells (disclosure code `N`) are published as zeros, so we set them to missing.
"""

TEXT["B4"] = r"""
## B4. QWI variables

`Emp` counts jobs held at the start of the quarter, `EarnBeg` is average monthly earnings of those workers, and `Sep` counts separations during the quarter. The separation rate is `Sep / Emp`. For the composites we add up employment and separations, and weight `EarnBeg` by employment, since earnings averages cannot simply be added.
"""

TEXT["C0"] = r"""
# 1. Data checks

As in the ghost-gun EDA, each check prints its result, and an `assert` stops the notebook wherever the right answer is known in advance.
"""

TEXT["C1"] = r"""
**What the checks show.** Both panels are balanced: 21 states × 43 quarters in QCEW (2015Q1–2025Q3) and 21 × 40 in QWI (2015Q1–2024Q4), with no duplicate keys. Our weekly-wage formula reproduces BLS's own `avg_wkly_wage` to within 50 cents, which is just BLS rounding. Every logical consistency check holds.

Fast food itself is never suppressed in either source, which matches Dube's footnote 8. In QWI every status flag in our sample is 1 ("OK"), so no cell was suppressed or released as a fuzzed value.

The one gap is in QCEW: NAICS 72 is suppressed for North Dakota and Wyoming in 2025Q1, so the low-wage composite is missing for those two state-quarters. That falls inside Dube's post-period, and it conflicts with his footnote 11, which says the composite uses only codes complete for every control state and quarter. Either the cells were published when he pulled the data and suppressed later, or he handled them in a way the paper does not describe. In Section 6 we simply average over the quarters that exist.
"""
TEXT["D0"] = r"""
# 2. Univariate characterizations

## 2.1 Summary statistics

The pooled sample is the one Dube's regressions use: 21 states, his window, COVID quarters dropped. Since QWI ends in 2024Q4, the pooled table uses the QWI window for both sources, so that the QCEW/QWI gap is defined in every row.
"""
TEXT["D1"] = r"""
## 2.2 Histograms and density

The dashed red line marks California's mean. A pooled histogram mixes 21 states of very different size and wage levels, so several of these distributions are really a mix of state-level clusters.
"""
TEXT["D2"] = r"""
## 2.3 Quantile plots and normality

Pooled QQ plots mostly show differences between states. The within-state demeaned logs (second grid) are the variation a state fixed-effects model actually uses.
"""
TEXT["D3"] = r"""
## 2.4 Boxplots and outliers
"""
TEXT["D4"] = r"""
**Reading section 2.**

*Levels.* California is a low-employment, high-wage state for fast food. Before AB 1228 it averaged 13.5 fast-food jobs per 1,000 residents against 14.4 in the controls, while its fast-food weekly wage ($401) was about 30 percent above theirs ($306). The pooled wage distributions are right-skewed (skew about 0.9) because California and New Hampshire sit far above the rest. Logs pull them toward symmetry, which supports Dube's log outcomes.

*Turnover.* California's fast-food separation rate is strikingly low: about 0.25 per quarter before the law, against 0.41 in the controls. Turnover was already much lower in California before AB 1228, which matters for the double-counting story in Section 5.

*Normality.* Jarque–Bera rejects normality for every variable, raw or demeaned, but the statistics are moderate (12–180 with 672 observations). Nothing here is a problem for least squares, whose inference does not need normal outcomes. The QQ plots of demeaned logs are close to straight apart from the tails.

*Outliers.* Pooled 1.5 × IQR flags mostly wage levels in high-wage states, which reflects real differences between states and not data errors. Within states, the flags cluster in 2015 (the start of the long rise in fast-food employment in fast-growing states such as Idaho and Utah) and in 2023–24. New Hampshire, Idaho and California contribute the most. None of these looks like a data error, so we keep every observation, as Dube does.
"""
TEXT["E0"] = r"""
# 3. California vs the control states over time

The first figure rebuilds Dube's Figure 1: fast-food jobs per 1,000 residents, California against the population-weighted control average, not seasonally adjusted, with the COVID quarters left out (dotted connector). The vertical line marks 2024Q2.
"""
TEXT["E1"] = r"""
**Reading section 3.** Our Figure 1 matches Dube's closely. California starts at 12.0 jobs per 1,000 in 2015Q1 against 13.8 for the controls, closes most of the gap by 2019 (13.9 vs 15.0), rebounds faster after COVID, and sits at 14.5 vs 14.9 in 2023Q4. After AB 1228, California drifts down to 14.1 while the controls stay near 14.9.

This picture is the heart of Dube's identification argument. A plain DD assumes the 2015–2023 gap would have stayed constant after 2023, yet it had been shrinking for eight years in a nonlinear way. Whether the post-2024 dip is a policy effect or the end of that catch-up cannot be read off this figure, which is why he turns to SDID.

The wage panels show the treatment clearly. California's fast-food wage jumps in 2024Q2, with no matching jump in full-service restaurants. The separation rate, already far below the controls, drops further in 2024.
"""
TEXT["F0"] = r"""
# 4. Seasonality

Dube says California fast food has "much more dampened seasonality" than the controls (§3.1) and seasonally adjusts every series before estimating. The table shows each state's seasonal factors for log jobs per capita, in log points, using his exact method.
"""
TEXT["F1"] = r"""
**Reading section 4.** Dube's claim holds. California's seasonal swing in fast-food employment is 1.7 log points from peak to trough, the smallest of all 21 states and half the control median of 3.4. Tourist-heavy New Hampshire and Wyoming swing by 8–9 points. Quarter fixed effects only remove the average seasonal pattern, so without state-specific adjustment California would show a spurious seasonal "effect" in every event-study coefficient. In the DDD outcomes the within-state differencing already cancels most of it.

The seasonally adjusted series (Figure 3 replica, without the SDID line) also shows something worth flagging for the critique. California's fast-food employment per capita peaks in 2023Q2–Q3 and is already falling in 2023Q4, before the law took effect. That could be anticipation (the bill was signed in September 2023), the end of the post-COVID rebound, or noise. It is one reason Panel A (2023Q4 base) and Panel B (2022Q1–2023Q3 base) give different answers.
"""
TEXT["G0"] = r"""
# 5. QCEW vs QWI

Dube's reconciliation argument (§4.3 and Appendix B) rests on three descriptive facts we can check: the two sources agree closely on fast-food employment in general; California's fast-food separation rate was about 0.28 per quarter before the law and 10–15 log points above the controls; and the QCEW/QWI gap should shrink when separations fall.
"""
TEXT["G1"] = r"""
**Reading section 5.**

*Agreement between the sources.* Our correlations (0.99 raw, 0.86–0.87 within state, 0.78–0.82 for 4-quarter changes) reproduce Dube's 0.99 / 0.87 / 0.83. His demeaned figure matches our version without the COVID quarters, and his change figure matches the version with them, so he may not have used one consistent sample for the three numbers.

*The headcount gap.* QCEW counts about 4.4 log points more fast-food jobs than QWI in California before the policy, and about 4.3 in the controls. That is close to the 3.9–4.3 points his double-counting model predicts. Our raw DD on log(QCEW/QWI) gives −1.09 for fast food and +0.03 for all other private employment, against his −0.98 and +0.06. The fast-food-specific drop is what his reconciliation needs.

*Separation rate.* California's pre-period fast-food separation rate is 0.25 in every window we try, not the "near 0.28" Dube uses in Appendix B. Plugging 0.25 into his model, with the 13–25 log point fall in separations, still predicts a 0.5–0.9 log point drop in the QCEW/QWI gap (his 0.28 gives 0.5–1.0), so the reconciliation survives. His "10–15 log points above the controls" is an event-study statement relative to 2023Q4: our seasonally adjusted gap relative to 2023Q4 averages +13.0 in 2015–19 and +10.5 in 2022–23, a clean match. In levels, though, California's separation rate is about 48 log points *below* the controls'. The paper never says this, and it matters for interpretation: California fast food was already a lower-turnover labor market, and the gap was widening before 2024 (−49.5 in 2022–23, −60 in 2023Q4).
"""
TEXT["H0"] = r"""
# 6. Raw difference-in-differences preview

With a single treated state, a full set of California × event-time dummies, state and quarter fixed effects and a balanced panel, each event-study coefficient in equation (1) equals California's change from the base quarter minus the weighted average change of the controls. So the DD and DDD columns of Tables 1 and 2 can be reproduced with simple differences of means, before any regression is run.

Two details are approximations. We use each state's average population as a fixed weight, and Dube may use quarter-by-quarter population. The low-wage composite is missing for ND and WY in 2025Q1, and we simply average over the quarters that exist. SDID, Ferman–Pinto standard errors and the event-study plots are left for the regression notebook.
"""
TEXT["H1"] = r"""
**Reading section 6.** Simple differences of means reproduce Dube's DD and DDD columns closely, which tells us our data and variable construction match his.

*QWI (Table 2).* All 24 wage, employment and separation cells are within about 1 point of his, and employment is within 0.13 points in every row. The main DD gives wages +7.2 (his +7.6), employment −0.39 (−0.34) and separations −12.2 (−12.7). The small, systematic shortfall in wages (0.1–0.4 points) is what we would expect from a later QWI vintage (R2026Q2 against his R2026Q1) and from our fixed population weights.

*QCEW (Table 1).* Seven of the eight wage cells are within 0.4 points. Employment differs from his by 0.1–0.35 points in Panel A and by at most 0.21 in Panel B; our DD employment change (−1.73) is a little more negative than his (−1.39). The OWEs agree to within 0.05 except one: Panel A, DDD against all non-FF private, where our wage effect is +5.4 against his +7.6. Panel B for the same specification matches (+4.8 vs +4.7), so the difference sits in the single base quarter, 2023Q4.

The cell below the QCEW table shows why that quarter is fragile. California's all-private average wage swings with Q4/Q1 bonus and stock-vesting pay (−8 percent year on year in 2022Q4, +4.6 percent in 2023Q4). A base quarter that carries that much bonus pay is sensitive to small revisions in the QCEW wage data and to seasonal factors estimated on 2015–19, when bonus pay was different. This is a good example for the discrepancy section of the report. It also supports Dube's own Panel B robustness check.

These are point estimates only. Standard errors (Ferman–Pinto) and the SDID columns come in the regression notebook.
"""
TEXT["I0"] = r"""
# 7. California fast food by firm size (QWI)

Firm-size bins are defined by national firm employment: 1 = 0–19, 2 = 20–49, 3 = 50–249, 4 = 250–499, 5 = 500+. Chains covered by AB 1228 should mostly sit in the 500+ bin. Because the full 21-state firm-size files are 2.1 GB, this notebook pulls California only, so the changes below are raw before/after changes with no control group. They show where the wage increase landed, but they are not causal estimates.
"""
TEXT["I1"] = r"""
**Reading section 7.** The five size bins add up exactly to the all-sizes total, and that total equals the main QWI file, so the firm-size file is consistent.

The 500+ bin holds 38 percent of California fast-food jobs, and 0–19 holds 23 percent. The 250–499 bin is the smallest (8 percent), as Dube says in footnote 15. Even without a control group, the raw wage increase after AB 1228 rises steadily with firm size, from 4 percent in the smallest bin to 12 percent in the 500+ bin. This is the gradient Dube reports in Table 4 (DD +2.4 to +10.4; SDID +1.1 to +11.8), and the year-on-year plot shows it opening up exactly in 2024Q2. Separation rates already fell with firm size in 2023Q4 (0.24 in the smallest bin, 0.19 in the largest).

A causal firm-size analysis needs the control states' firm-size files (about 2 GB). `pull_data.py` can be extended to download them for the regression notebook.
"""
TEXT["J0"] = r"""
# 8. Summary: our numbers vs Dube's
"""
TEXT["J1"] = r"""
**Overall.** The public QCEW and QWI data reproduce almost every descriptive fact in the paper: the Figure 1 and Figure 3 paths, California's flat seasonality, the absence of suppressed fast-food cells, the QCEW–QWI correlations, the fast-food-specific drop in the QCEW/QWI ratio, the pre-period separation gap relative to 2023Q4, the smallest firm-size bin, and the raw DD and DDD point estimates in Tables 1 and 2 to within a few tenths of a point.

**Discrepancies to carry into the report:**

1. **QWI vintage.** We use R2026Q2 because R2026Q1 is no longer on the server. That probably explains our QWI wage effects running 0.1–0.4 points below his.
2. **Low-wage composite in 2025Q1.** NAICS 72 is suppressed for ND and WY in our QCEW pull, which conflicts with his footnote 11.
3. **Baseline separation rate.** We find 0.25 per quarter for California, not 0.28. The double-counting model's prediction barely changes (0.5–0.9 log points).
4. **Panel A, DDD vs all non-FF, QCEW wage.** Ours is +5.4 against his +7.6, while Panel B matches. The cause is California's bonus-driven Q4 wage volatility in the 2023Q4 base quarter.
5. **Low-wage composite levels.** Ours are 5.3 million workers at \$1,164 a week in 2023 (\$1,202 in 2024), against his roughly 5.4 million at \$1,195. He does not say which year he used.

**Facts the paper does not emphasize, useful for the critical evaluation:**

- California's fast-food separation rate was about 48 log points *below* the control states' before AB 1228, and the gap was already widening in 2022–23.
- Seasonally adjusted fast-food employment in California peaked in mid-2023 and was falling in 2023Q4, before the law took effect.

**Next:** the regression notebook. It will estimate equation (1) with Ferman–Pinto standard errors, then SDID and SDDD, against the targets in Tables 1, 2 and C1.
"""
