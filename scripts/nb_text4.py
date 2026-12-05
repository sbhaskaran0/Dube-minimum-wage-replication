TEXT = {}

TEXT["title"] = r"""
# AB 1228 replication, notebook 4: Dube's tables and figures, ours next to his

This notebook rebuilds the main exhibits of Dube (2026) in his own format, so they can go straight into our write-up:

| Section | Exhibit |
|---|---|
| 1 | Tables 1, 2 and C1. Each of Dube's rows has our replication directly underneath. LaTeX versions are saved to `outputs/tables/`. |
| 2 | Figures 1 and 3, with his original on the left and ours on the right |
| 3 | The counterfactuals. California plotted against its DD and SDID counterfactuals before and after the law, with Dube's no-intercept SDID next to the textbook version with an intercept |
| 4 | Figure 2, the event studies, with ours above his original |

The estimates come from the same code as notebook 2 (`scripts/ab1228.py`). Dube's numbers are typed in from the paper (`scripts/dube_published.py`). His original figures are cropped straight from the NBER PDF (`python -P scripts/pull_data.py paper`).
"""

TEXT["T0"] = r"""
## 1. Tables

Each table follows Dube's layout exactly:

- the same rows, panels and column groups;
- Ferman–Pinto standard errors in [brackets];
- OWE standard errors in (parentheses).

Under each of his rows (**Dube (2026)**) is our estimate (**Replication**, in red).

**LaTeX output.** The same tables are saved as LaTeX in `outputs/tables/`:

- `table1_replication.tex`, `table2_replication.tex` and `tableC1_replication.tex` can be `\input` into the report. They need the `booktabs` and `threeparttable` packages.
- `replication_tables.tex` is a complete document that compiles on its own, for example on Overleaf.
"""

TEXT["T1"] = r"""
**How close are we?**

- **Table 1 (QCEW), simple DD/DDD.** Fourteen of the sixteen estimates are within half a point of Dube's. The headline DD: wages +7.29% vs his +7.50%, employment −1.73% vs −1.39%, OWE −0.24 vs −0.19. The one large gap is the Panel A wage effect against all other private jobs (+5.4 vs +7.6), traced in notebook 1 to California's fourth-quarter bonus spike in the base quarter.
- **Table 1, synthetic DD/DDD.**
  - *Panel B matches closely:* the fast-food OWE is −0.04 vs his 0.00.
  - *Panel A is further off:* his preferred estimate gives −0.08 for us vs −0.04.
  - *Two Panel A triple differences (low-wage and all non-FF) miss by about 1 point on employment.* Panel A rests on a single quarter, and the synthetic version leans on a few small states, so small data revisions get magnified.
- **Table 2 (QWI).** Every simple DD/DDD estimate is within about one point of his, and Panel B of the synthetic version matches almost exactly. Panel A of the synthetic version is off for wages (+8.0 vs +5.6) and separations (−13.0 vs −19.0). Our QWI data are a later Census release.
- **Table C1.** Our rows move in the same direction as his, but by somewhat larger amounts. Row 7, the textbook version with an intercept, matches his Stata check almost exactly (OWE −0.072 vs −0.068).
- **Standard errors.** Ours are mostly within 0.1 of his, and never more than about 0.3 smaller. Every effect that is statistically significant in his tables is also significant in ours.
"""

TEXT["G0"] = r"""
## 2. Figures 1 and 3

**Figure 1** shows California's fast-food jobs per 1,000 residents against the population-weighted average of the 20 control states. It uses the raw data, before seasonal adjustment.

**Figure 3** shows the same comparison after seasonal adjustment, and adds Dube's synthetic California: the SDID weighted mix of control states, fitted *without* an intercept.
"""

TEXT["G1"] = r"""
**What we see.**

- **Figure 1.** Our lines trace his almost point for point. California starts at about 12.0 jobs per 1,000 residents in 2015 and the control average at about 13.8. The two converge until 2023, when California peaks at about 14.6, then dip slightly after the law.
- **Figure 3.** Our synthetic California is built from the same five states (Idaho, Utah, Texas, Pennsylvania, Georgia), with slightly different weights: Idaho 56% vs his 61%, Utah 19% vs 22%. It tracks California a little less tightly in 2018–19 and 2023. That is consistent with the small data revisions noted above.
"""

TEXT["C0"] = r"""
## 3. California against its counterfactuals

A difference-in-differences estimate is only as good as its counterfactual: the path California would have followed without the law. Each method builds that path differently:

- **DD counterfactual.** The population-weighted average of the 20 control states, shifted up or down by California's average gap before the law. A DiD lets California sit at a different *level*; it only assumes the two would have moved *in parallel*.
- **SDID without intercept (Dube).** A weighted mix of control states, mostly Idaho and Utah, chosen so that its *level* matches California's quarter by quarter before the law. Nothing is shifted.
- **SDID with intercept (textbook).** Also a weighted mix, but chosen so that its *shape* matches California's. It is then shifted by the average pre-law gap, like the DD.

In each chart, the top row shows the levels and the bottom row shows the gap, California minus the counterfactual. Before April 2024, a good counterfactual should keep that gap **flat and close to zero**. After April 2024, the gap is the estimated effect of the law. The left column uses Dube's SDID and the right column the textbook version; the DD counterfactual is in both for reference. Below each chart, a table summarizes the fit before the law and the effect it implies.

Both panels in the table are measured from the gap in the bottom chart:

- **Panel A:** the average post-law gap minus the gap in 2023Q4;
- **Panel B:** the average post-law gap minus the average gap in 2022Q1–2023Q3.
"""

TEXT["C1"] = r"""
**What the employment chart shows.**

- **The DD counterfactual fails the pre-trend test badly.** The gap between California and the control average climbs steadily, from about −5.5% in 2015 to about +6% in 2022–23. That is a trend of about +1.5 points per year, with a pre-period error (RMSE) of 4.2%. California was catching up, so a DD that compares against 2023Q4 partly picks up the *end* of that catch-up as a policy effect. Its −1.7% job loss should be read with that in mind.
- **Both SDID versions track California closely.** Their gap stays within about ±2% throughout the pre-period, with RMSE about 1.0% and almost no trend (0.18 points per year).
- **For employment, the intercept makes almost no difference.** Dube's version and the textbook version give nearly the same pre-period fit (RMSE 1.03% vs 1.02%) and nearly the same effect (Panel A −0.59% vs −0.53%; Panel B −0.29% vs −0.22%). California's employment rate lies inside the range of the control states, so a weighted mix *can* hit its level. The intercept therefore has very little to absorb.
- **After the law**, both SDID gaps drift from about +1% in 2023 to roughly zero by 2025. That small drift is the "−0.3% to −0.6%" employment effect.
"""

TEXT["C2"] = r"""
**What the wage chart shows. Here the intercept matters a lot for the picture, though not for the answer.**

- **Dube's synthetic California is far below the real one in levels.** It uses the employment weights with no intercept, and pays about \$245 a week in 2015 against California's \$310, a gap of 23–38% throughout (pre-period RMSE 29%). This is the "no mix of \$7.25 states can match California's wage level" problem Dube describes. His estimate still works because Panels A and B only use *changes* in the gap, so the level gap cancels out. But the gap was also widening before the law, by about 0.5 points per year, because California kept raising its own minimum wage.
- **The DD counterfactual has the same widening problem**, at 0.9 points per year: −7% in 2015, rising to +2–3% in 2019–23.
- **The textbook version is much cleaner.** It fits wage weights with an intercept: mostly New Hampshire 33%, Utah 17%, Wisconsin 15% and Iowa 14%. It tracks California's wages almost exactly before the law (RMSE 1.7% over 2015–23 and 1.0% over 2022–23, trend 0.2 points per year). It then shows a clear jump of about 6–8% the quarter the law took effect. Its wage effect is slightly smaller than Dube's (Panel A +6.5% vs +7.4%; Panel B +6.4% vs +6.7%).
- **Bottom line for the comparison.** For employment, Dube's no-intercept SDID and the textbook version are practically the same. For wages, the textbook version gives a far more believable counterfactual and a slightly smaller wage increase. The OWE barely changes, because both the job effect and the wage effect shrink a little: −0.53 / 6.49 = −0.08, the same as Dube's specification. Dropping the intercept doesn't change his conclusion, but it is why his wage counterfactual looks so poor in levels.
"""

TEXT["E0"] = r"""
## 4. Figure 2: the event studies

Each dot is the effect in one quarter, measured from 2023Q4, with a 95% confidence interval from the placebo standard errors. Navy circles are the simple DD/DDD, and red squares the synthetic version. Ours comes first, then Dube's original.
"""

TEXT["E1"] = r"""
**What we see.** Our event studies reproduce every pattern in Dube's Figure 2:

- **DD employment.** The simple DD climbs from about −12% in 2015 to zero by 2023 (the catch-up), then dips about 1.5–2% after the law.
- **Synthetic employment.** The synthetic version is flat before the law and shows no clear break after it.
- **Wages.** Both methods show a jump of about 6–9% in the quarter the law took effect.
- **Triple differences.** The full-service DDD is flat throughout for employment, while the other two DDDs show the same catch-up pattern as the simple DD, only smaller.

The main visible difference is in the simple DD employment points after the law, which sit slightly lower in ours (about −2% vs his −1.5%). This is the same 0.3-point gap seen in Table 1.
"""
