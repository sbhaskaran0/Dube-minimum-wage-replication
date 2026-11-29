"""Builds notebooks/03_critique.ipynb: testing Dube's design decisions."""
import sys
from pathlib import Path
import nbformat as nbf

sys.path.insert(0, str(Path(__file__).parent))
from nb_text3 import TEXT

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(key):
    cells.append(nbf.v4.new_markdown_cell(TEXT[key].strip()))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))


md("title")
md("S0")
code(r'''
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import rcParams
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, het_white, acorr_ljungbox
from statsmodels.stats.stattools import durbin_watson

ROOT = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import ab1228 as ab

%matplotlib inline
rcParams['figure.dpi'] = 110
pd.set_option('display.width', 170)
pd.set_option('display.max_columns', 30)
pd.set_option('display.max_colwidth', 120)
warnings.filterwarnings('ignore', category=FutureWarning)
FIG = ROOT / 'outputs' / 'figures'
Q = ab.Q

pop = ab.load_pop()
qc, qw = ab.load_qcew(pop), ab.load_qwi(pop)
oc = ab.build_outcomes(qc)
ow = ab.build_outcomes(qw, outcomes=('wage', 'emp', 'sep'))
win_c, win_w = ab.default_windows(ab.QCEW_END), ab.default_windows(ab.QWI_END)
W_C = ab.pop_weights(oc)
OUTCOLS = [f'{s}_{v}' for s in ab.SPECS for v in ('wage', 'emp')]


def headline(o, win, spec='DD', outcomes=('wage', 'emp'), methods=('dd', 'sdid'), **kw):
    """Panel A and Panel B effects (%) and the OWE, for simple DD and synthetic DD. No standard errors."""
    rows = {}
    for m in methods:
        r = ab.run_spec(o, spec, win, method=m, placebo=False, outcomes=outcomes, **kw)
        for p in ['A', 'B']:
            rows[(m.upper(), p)] = {out: r.loc[(p, out), 'effect'] for out in outcomes}
    t = pd.DataFrame(rows).T
    t['OWE'] = t['emp'] / t['wage']
    return t


base_line = headline(oc, win_c)
print("Dube's design, our data (QCEW fast food):")
base_line.round(2)
''')

# ================================================================== Q1 timeline
md("A0")
code(r'''
# 1a. Does dropping the COVID quarters change anything? Compare the same estimators with COVID dropped
# (Dube) and with the COVID quarters simply left in.
win_keep = ab.default_windows(ab.QCEW_END, drop_covid=False)
covid_inv = pd.concat({'COVID dropped (Dube)': headline(oc, win_c),
                       'COVID quarters kept': headline(oc, win_keep)}, axis=1)
covid_inv.round(2)
''')
md("A1")
code(r'''
# 1b. Which quarter is "before"? Panel A measures everything from 2023Q4. Re-measure from each quarter in turn.
rows = {}
for b in pd.period_range('2022Q1', '2023Q4', freq='Q'):
    w = dict(win_c, base=b)
    t = headline(oc, w)
    rows[str(b)] = {'DD emp': t.loc[('DD', 'A'), 'emp'], 'DD OWE': t.loc[('DD', 'A'), 'OWE'],
                    'SDID emp': t.loc[('SDID', 'A'), 'emp'], 'SDID OWE': t.loc[('SDID', 'A'), 'OWE'],
                    'DD wage': t.loc[('DD', 'A'), 'wage'], 'SDID wage': t.loc[('SDID', 'A'), 'wage']}
base_sweep = pd.DataFrame(rows).T
base_sweep.index.name = 'base quarter'
base_sweep.round(2)
''')
code(r'''
# 1c. Anticipation: the bill was signed in September 2023. (i) measure from 2023Q3 instead of 2023Q4;
# (ii) count 2024Q1 (the quarter before the law) as part of the post-period.
antic = pd.concat({
    'Dube (base 2023Q4, post from 2024Q2)': headline(oc, win_c),
    'base 2023Q3': headline(oc, dict(win_c, base=Q('2023Q3'))),
    'post starts 2024Q1': headline(oc, ab.default_windows(ab.QCEW_END, post_start=Q('2024Q1'), transition=())),
}, axis=1)
antic.round(2)
''')
code(r'''
# 1d. How far back should the "before" period start? This only matters for the synthetic DiD,
# because its state weights are chosen to fit the pre-period.
rows = {}
for start in ['2015Q1', '2016Q1', '2017Q1', '2018Q1', '2022Q1']:
    w = ab.default_windows(ab.QCEW_END, pre_start=start)
    t = headline(oc, w, methods=('sdid',))
    wts = ab.sdid_weights(ab.wide(oc, 'DD_emp'), 'CA', ab.CONTROLS, w)['omega']
    rows[start] = {'SDID A emp': t.loc[('SDID', 'A'), 'emp'], 'SDID A OWE': t.loc[('SDID', 'A'), 'OWE'],
                   'SDID B emp': t.loc[('SDID', 'B'), 'emp'], 'SDID B OWE': t.loc[('SDID', 'B'), 'OWE'],
                   'top states': ', '.join(f'{k} {100 * v:.0f}' for k, v in wts.sort_values(ascending=False).head(3).items())}
pre_sweep = pd.DataFrame(rows).T
pre_sweep.index.name = 'pre-period starts'
pre_sweep
''')
code(r'''
# 1e. How long a post-period? Add one quarter at a time, from 2024Q2 only to 2024Q2-2025Q3.
rows = {}
for end in pd.period_range('2024Q2', '2025Q3', freq='Q'):
    t = headline(oc, ab.default_windows(end))
    rows[str(end)] = {'DD A emp': t.loc[('DD', 'A'), 'emp'], 'DD A OWE': t.loc[('DD', 'A'), 'OWE'],
                      'SDID A emp': t.loc[('SDID', 'A'), 'emp'], 'SDID A OWE': t.loc[('SDID', 'A'), 'OWE'],
                      'SDID B OWE': t.loc[('SDID', 'B'), 'OWE']}
post_sweep = pd.DataFrame(rows).T
post_sweep.index.name = 'post-period ends'
post_sweep.round(2)
''')
md("A2")
code(r'''
# 1f. Bringing COVID back in. Five ways to treat 2020Q1-2021Q4, each run through four estimators:
#   saturated DD (Dube's eq. 1), synthetic DD, a pooled DD (one before/after dummy), and a pooled DD
#   that also lets California have its own linear time trend.
pre_fit_all = [q for q in pd.period_range('2015Q1', '2023Q4', freq='Q')]
variants = {
    '1 Drop COVID quarters (Dube)': (oc, win_c),
    '2 Keep them, no adjustment': (oc, win_keep),
    '3 Keep them, control for stringency': (ab.covid_adjust(oc, OUTCOLS, 'stringency', pre_fit_all), win_keep),
    '4 Keep them, each state its own COVID shift': (ab.covid_adjust(oc, OUTCOLS, 'shift', pre_fit_all), win_keep),
    '5 Pre-period 2022Q1-2023Q4 only': (oc, ab.default_windows(ab.QCEW_END, pre_start='2022Q1')),
}


def pooled_effect(o, win, col, trend=None):
    yv, X, wv, d = ab.pooled_design(o, col, win['pre'] + win['post'], win['post'], trend=trend)
    return 100 * sm.WLS(yv, X, weights=wv).fit().params['ca_post']


rows = {}
for name, (o, w) in variants.items():
    t = headline(o, w)
    r = {}
    for est, (wg, em) in {'saturated DD (A)': (t.loc[('DD', 'A'), 'wage'], t.loc[('DD', 'A'), 'emp']),
                          'SDID (A)': (t.loc[('SDID', 'A'), 'wage'], t.loc[('SDID', 'A'), 'emp']),
                          'SDID (B)': (t.loc[('SDID', 'B'), 'wage'], t.loc[('SDID', 'B'), 'emp']),
                          'pooled DD': (pooled_effect(o, w, 'DD_wage'), pooled_effect(o, w, 'DD_emp')),
                          'pooled DD + CA trend': (pooled_effect(o, w, 'DD_wage', 'linear'),
                                                   pooled_effect(o, w, 'DD_emp', 'linear'))}.items():
        r[(est, 'emp')], r[(est, 'OWE')] = em, em / wg
    rows[name] = r
covid_tab = pd.DataFrame(rows).T
covid_tab.round(2)
''')
code(r'''
# The stringency adjustment: how much does one point of the 0-100 stringency index move each outcome?
s_beta = {c: 100 * ab.residualize(ab.covid_adjust(oc, [], 'stringency', pre_fit_all), c, ['stringency'],
                                  quarters=pre_fit_all)[1]['stringency'] for c in ['DD_emp', 'DD_wage']}
print('effect of going from 0 to 100 on the stringency index (% change):',
      {k: round(v, 1) for k, v in s_beta.items()})
str_tab = ab.load_stringency().pivot(index='yq', columns='state', values='stringency')
print('average stringency 2020Q2-2021Q4: California %.0f, control states %.0f'
      % (str_tab.loc[Q('2020Q2'):Q('2021Q4'), 'CA'].mean(), str_tab.loc[Q('2020Q2'):Q('2021Q4'), ab.CONTROLS].mean().mean()))
''')
md("A3")
code(r'''
# 1g. Fake policy dates. If the method is sound it should find no "effect" at dates when nothing happened.
fake = {
    'fake law 2019Q2': {'quarters': list(pd.period_range('2015Q1', '2019Q4', freq='Q')),
                        'pre': list(pd.period_range('2015Q1', '2018Q4', freq='Q')),
                        'post': list(pd.period_range('2019Q2', '2019Q4', freq='Q')), 'base': Q('2018Q4'),
                        'panel_b': list(pd.period_range('2017Q1', '2018Q3', freq='Q'))},
    'fake law 2023Q2': {'quarters': [q for q in pd.period_range('2015Q1', '2023Q4', freq='Q') if not q in ab.COVID_QS],
                        'pre': [q for q in pd.period_range('2015Q1', '2022Q4', freq='Q') if not q in ab.COVID_QS],
                        'post': list(pd.period_range('2023Q2', '2023Q4', freq='Q')), 'base': Q('2022Q4'),
                        'panel_b': list(pd.period_range('2022Q1', '2022Q3', freq='Q'))},
}
rows = {}
for name, w in fake.items():
    for m in ['dd', 'sdid']:
        r = ab.run_spec(oc, 'DD', w, method=m, placebo_pool='controls')
        for out in ['wage', 'emp']:
            rows[(name, m.upper(), out)] = r.loc[('A', out), ['effect', 'se', 'p_normal', 'p_rank']]
fake_tab = pd.DataFrame(rows).T
fake_tab.round(3)
''')
md("A4")
code(r'''
# 1h. QWI: the same timeline checks for the headline outcomes (wages, employment, separations)
rows = {}
win_w_keep = ab.default_windows(ab.QWI_END, drop_covid=False)
QWCOLS = [f'{s}_{v}' for s in ab.SPECS for v in ('wage', 'emp', 'sep')]
qwi_variants = {
    'Dube: drop COVID, base 2023Q4': (ow, win_w),
    'base 2023Q3': (ow, dict(win_w, base=Q('2023Q3'))),
    'base 2023Q2': (ow, dict(win_w, base=Q('2023Q2'))),
    'keep COVID, control for stringency': (ab.covid_adjust(ow, QWCOLS, 'stringency', pre_fit_all), win_w_keep),
    'keep COVID, own COVID shift': (ab.covid_adjust(ow, QWCOLS, 'shift', pre_fit_all), win_w_keep),
    'pre-period 2022Q1-2023Q4 only': (ow, ab.default_windows(ab.QWI_END, pre_start='2022Q1')),
}
for name, (o, w) in qwi_variants.items():
    t = headline(o, w, outcomes=('wage', 'emp', 'sep'))
    for m in ['DD', 'SDID']:
        rows[(name, m)] = t.loc[(m, 'A'), ['wage', 'emp', 'sep', 'OWE']]
qwi_time = pd.DataFrame(rows).T
qwi_time.round(2)
''')
code(r'''
# 1i. Specification curve: every QCEW fast-food OWE estimate from this section, sorted
curve = []
for b, r in base_sweep.iterrows():
    curve += [('base ' + b, 'DD', r['DD OWE']), ('base ' + b, 'SDID', r['SDID OWE'])]
for c in antic.columns.get_level_values(0).unique():
    for (m, p), v in antic[c]['OWE'].items():
        curve.append((f'{c}, panel {p}', m, v))
for s, r in pre_sweep.iterrows():
    curve += [(f'pre from {s}, A', 'SDID', r['SDID A OWE']), (f'pre from {s}, B', 'SDID', r['SDID B OWE'])]
for e, r in post_sweep.iterrows():
    curve += [(f'post to {e}', 'DD', r['DD A OWE']), (f'post to {e}', 'SDID', r['SDID A OWE']),
              (f'post to {e}, B', 'SDID', r['SDID B OWE'])]
for v, r in covid_tab.iterrows():
    for est in covid_tab.columns.get_level_values(0).unique():
        curve.append((f'{v}: {est}', 'SDID' if 'SDID' in est else 'DD', r[(est, 'OWE')]))
curve = pd.DataFrame(curve, columns=['variant', 'family', 'OWE']).sort_values('OWE').reset_index(drop=True)

fig, ax = plt.subplots(figsize=(11, 4))
for fam, col in [('DD', 'navy'), ('SDID', 'firebrick')]:
    c = curve[curve['family'] == fam]
    ax.scatter(c.index, c['OWE'], s=14, color=col, label={'DD': 'simple DD', 'SDID': 'synthetic DD'}[fam])
ax.axhline(-0.4, color='black', ls='--', lw=0.8)
ax.text(1, -0.39, 'Dube\'s "small" cutoff (-0.4)', fontsize=8, va='bottom')
ax.axhline(0, color='grey', lw=0.8)
ax.set_xlabel('specifications, sorted')
ax.set_ylabel('own-wage elasticity (OWE)')
ax.set_title(f'{len(curve)} QCEW fast-food estimates from Section 1')
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(FIG / 'critique_spec_curve.png', bbox_inches='tight')
print(f"{len(curve)} estimates | below -0.4: {(curve['OWE'] < -0.4).mean():.0%} | below 0: {(curve['OWE'] < 0).mean():.0%}"
      f" | range {curve['OWE'].min():.2f} to {curve['OWE'].max():.2f}")
print('most negative five:')
curve.head(5)
''')
md("A5")

# ================================================================== Q2 intercept
md("B0")
code(r'''
# 2a. Four versions of the synthetic DiD: with or without the intercept, and with the wage effect using
# the employment weights (Dube) or its own wage-fitted weights.
def sdid_variant(o, win, intercept, weight_from, outcomes=('wage', 'emp'), spec='DD'):
    r = ab.run_spec(o, spec, win, method='sdid', placebo_pool='controls', outcomes=outcomes,
                    intercept=intercept, weight_from=weight_from)
    row = {}
    for p in ['A', 'B', 'tau']:
        for out in outcomes:
            row[(p, out)] = r.loc[(p, out), 'effect']
            row[(p, 'se_' + out)] = r.loc[(p, out), 'se']
        row[(p, 'OWE')] = row[(p, 'emp')] / row[(p, 'wage')]
    return row

V4 = {('no intercept (Dube)', 'employment weights (Dube)'): (False, 'emp'),
      ('no intercept (Dube)', 'own wage weights'): (False, 'own'),
      ('with intercept (textbook)', 'employment weights (Dube)'): (True, 'emp'),
      ('with intercept (textbook)', 'own wage weights'): (True, 'own')}
icpt = pd.DataFrame({k: sdid_variant(oc, win_c, *v) for k, v in V4.items()}).T
icpt[['A', 'B']].round(2)
''')
code(r'''
# Which states make up synthetic California in each version, and how well does it fit before the policy?
rows = {}
for out in ['emp', 'wage']:
    Y = ab.wide(oc, f'DD_{out}')
    for ic in [False, True]:
        w = ab.sdid_weights(Y, 'CA', ab.CONTROLS, win_c, intercept=ic)
        rows[(f'fitted to {out}', 'with intercept' if ic else 'no intercept')] = {
            'top states (%)': ', '.join(f'{k} {100 * v:.0f}' for k, v in w['omega'].sort_values(ascending=False).head(4).items() if v > 0.005),
            'pre-period fit error (log points)': round(100 * w['rmse_pre'], 2)}
pd.DataFrame(rows).T
''')
code(r'''
# 2b. Wage paths: California against three synthetic Californias (seasonally adjusted log weekly wage)
Yw = ab.wide(oc, 'DD_wage')
fig, axes = plt.subplots(1, 2, figsize=(13, 4.2))
lines = {'employment weights, no intercept (Dube)': (ab.sdid_weights(ab.wide(oc, 'DD_emp'), 'CA', ab.CONTROLS, win_c), False),
         'wage weights, no intercept': (ab.sdid_weights(Yw, 'CA', ab.CONTROLS, win_c), False),
         'wage weights, with intercept': (ab.sdid_weights(Yw, 'CA', ab.CONTROLS, win_c, intercept=True), True)}
qs = win_c['quarters']
for (name, (w, ic)), colr in zip(lines.items(), ['tab:blue', 'tab:green', 'tab:purple']):
    synth = (w['omega'].values[:, None] * Yw.loc[w['omega'].index, qs]).sum()
    if ic:                                      # the intercept shifts the synthetic line to California's level
        synth = synth + (Yw.loc['CA', win_c['pre']] - synth[win_c['pre']]).mean()
    gap = 100 * (Yw.loc['CA', qs] - synth)
    for k, (ax, s) in enumerate([(axes[0], synth), (axes[1], gap - gap[ab.BASE])]):
        s = s if k else np.exp(s)
        for part in [s[s.index < ab.COVID_START], s[s.index > ab.COVID_END]]:
            ax.plot(part.index.to_timestamp(), part.values, color=colr,
                    label=name if part.index[0].year == 2015 else None)
ca = np.exp(Yw.loc['CA', qs])
for part in [ca[ca.index < ab.COVID_START], ca[ca.index > ab.COVID_END]]:
    axes[0].plot(part.index.to_timestamp(), part.values, color='black', lw=2, label='California' if part.index[0].year == 2015 else None)
axes[0].set_title('Fast-food weekly wage ($, seasonally adjusted)', fontsize=10)
axes[1].set_title('California minus synthetic, % relative to 2023Q4', fontsize=10)
axes[1].axhline(0, color='grey', lw=0.8)
for ax in axes:
    ax.axvline(pd.Timestamp('2024-04-01'), color='grey', ls='--', lw=0.8)
axes[0].legend(fontsize=7)
plt.tight_layout()
plt.savefig(FIG / 'critique_wage_synthetic.png', bbox_inches='tight')
''')
code(r'''
# 2c. Does each version leave a pre-trend in the wage gap? Root-mean-square of the pre-period gap (%),
# and its slope (% per year), over 2015-2023 and over 2022-2023 only.
pre_all = [q for q in win_c['pre'] if q < ab.BASE]
pre_recent = [q for q in pre_all if q >= Q('2022Q1')]
rows = {}
for name, (w, ic) in lines.items():
    es, _ = ab.sdid_apply(Yw, 'CA', w, win_c)
    a, b = ab.pre_trend_stats(100 * es, pre_all), ab.pre_trend_stats(100 * es, pre_recent)
    rows[name] = {'RMS 2015-23': a[0], 'slope 2015-23': a[1], 'RMS 2022-23': b[0], 'slope 2022-23': b[1]}
pd.DataFrame(rows).T.round(2)
''')
code(r'''
# 2d. The same 2 x 2 on the QWI (separations always use their own weights)
icpt_qwi = pd.DataFrame({k: sdid_variant(ow, win_w, *v, outcomes=('wage', 'emp', 'sep')) for k, v in V4.items()}).T
icpt_qwi[['A', 'B']].round(2)
''')
code(r'''
# 2e. Does the intercept matter for the triple-difference versions? OWE, QCEW.
rows = {}
for spec in ab.SPECS:
    for ic in [False, True]:
        t = headline(oc, win_c, spec=spec, methods=('sdid',), intercept=ic)
        rows[(ab.SPEC_LABELS[spec], 'with intercept' if ic else 'no intercept (Dube)')] = {
            'A emp': t.loc[('SDID', 'A'), 'emp'], 'A OWE': t.loc[('SDID', 'A'), 'OWE'],
            'B emp': t.loc[('SDID', 'B'), 'emp'], 'B OWE': t.loc[('SDID', 'B'), 'OWE']}
pd.DataFrame(rows).T.round(2)
''')
md("B1")

# ================================================================== Q3 pre-trends and DDD
md("C0")
code(r'''
# 3a. A formal pre-trend test for every specification. For each one we measure how far the pre-period
# event-study points sit from zero (root-mean-square, %) and how steeply they slope (% per year).
# To judge whether California's numbers are unusual we compute the same statistics for each of the
# 20 control states treated as a fake California, scaled for state size as in Ferman-Pinto.
def placebo_es(o, spec, out, win, method):
    Y, Ye = ab.wide(o, f'{spec}_{out}'), ab.wide(o, f'{spec}_emp')

    def es(tr, ctrls):
        if method == 'dd':
            return 100 * ab.dd_event(Y[win['quarters']], tr, ctrls, W_C, win['base'])
        return 100 * ab.sdid_apply(Y, tr, ab.sdid_weights(Ye, tr, ctrls, win), win)[0]
    main = es('CA', ab.CONTROLS)
    P = pd.DataFrame({j: es(j, [c for c in ab.CONTROLS if c != j]) for j in ab.CONTROLS}).T
    return main, P.mul(np.sqrt(W_C[P.index] / W_C['CA']), axis=0)


def rank_p(x, placebo):
    return (1 + (np.abs(placebo) >= abs(x)).sum()) / (len(placebo) + 1)


rows, ES = {}, {}
for spec in ab.SPECS:
    for m in ['dd', 'sdid']:
        for out in ['emp', 'wage']:
            main, P = placebo_es(oc, spec, out, win_c, m)
            ES[(spec, m, out)] = (main, P)
            r = {}
            for lab, pre in [('2015-23', pre_all), ('2022-23', pre_recent)]:
                rms, slope = ab.pre_trend_stats(main, pre)
                prms = np.array([ab.pre_trend_stats(P.loc[j], pre)[0] for j in P.index])
                pslope = np.array([ab.pre_trend_stats(P.loc[j], pre)[1] for j in P.index])
                r[(lab, 'RMS')], r[(lab, 'p RMS')] = rms, rank_p(rms, prms)
                r[(lab, 'slope')], r[(lab, 'p slope')] = slope, rank_p(slope, pslope)
            rows[(ab.SPEC_LABELS[spec], m.upper(), out)] = r
pretrend = pd.DataFrame(rows).T
pretrend.round(2)
''')
code(r'''
# 3b. If the pre-trend had simply continued, what would the employment effect be? Fit a straight line
# through the pre-period points and subtract its extension from the post-period points.
def trend_adjusted(es, pre, post):
    t = lambda qs: np.array([(q - ab.BASE).n for q in qs]) / 4
    b = np.polyfit(t(pre), es[pre].values, 1)
    return (es[post] - np.polyval(b, t(post))).mean()

rows = {}
for spec in ab.SPECS:
    for m in ['dd', 'sdid']:
        main = ES[(spec, m, 'emp')][0]
        wage = ES[(spec, m, 'wage')][0]
        rows[(ab.SPEC_LABELS[spec], m.upper())] = {
            'Panel A emp': main[win_c['post']].mean(),
            'trend-adjusted (2015-23 line)': trend_adjusted(main, pre_all, win_c['post']),
            'trend-adjusted (2022-23 line)': trend_adjusted(main, pre_recent, win_c['post']),
            'OWE, Panel A': main[win_c['post']].mean() / wage[win_c['post']].mean(),
            'OWE, 2015-23 line': trend_adjusted(main, pre_all, win_c['post']) / trend_adjusted(wage, pre_all, win_c['post'])}
trend_adj = pd.DataFrame(rows).T
trend_adj.round(2)
''')
md("C1")

# ================================================================== Q4 inference
md("D0")
code(r'''
# 4a. One effect, many p-values. We use a pooled DD on a short window (before = 2022Q1-2023Q4,
# after = 2024Q2-2025Q3) so that every method tests exactly the same number.
PRE_S = list(pd.period_range('2022Q1', '2023Q4', freq='Q'))
POST_S = win_c['post']


def all_pvalues(o, col, treated, controls, w, boot=999):
    sub = o[o['state'].isin(controls + [treated])]
    yv, X, wv, d = ab.pooled_design(sub, col, PRE_S + POST_S, POST_S, treated=treated)
    r = ab.reg_inference(yv, X, wv, d['state'], boot=boot)
    Y = ab.wide(sub, col)
    eff = 100 * ab.short_dd(Y, treated, controls, w, PRE_S, POST_S)
    plac = {j: 100 * ab.short_dd(Y, j, [c for c in controls if c != j], w, PRE_S, POST_S) for j in controls}
    fp = ab.fp_inference(eff, plac, w, treated)
    raw = ab.fp_inference(eff, plac, w, treated, scale=False)
    r.update({'check (closed form)': eff, 'se_FP': fp['se'], 'p_FP': fp['p_normal'],
              'p_rank_scaled': fp['p_rank'], 'se_unscaled': raw['se'], 'p_unscaled': raw['p_normal'],
              'p_rank_unscaled': raw['p_rank']})
    return r, plac

real, PLAC = {}, {}
for col in OUTCOLS:
    real[col], PLAC[col] = all_pvalues(oc, col, 'CA', ab.CONTROLS, W_C)
real = pd.DataFrame(real).T
assert np.allclose(real['effect'], real['check (closed form)'], atol=0.01)   # LW has two missing cells
real[['effect', 'se_conv', 'se_HC1', 'se_cluster', 'se_FP', 'se_unscaled']].round(2)
''')
code(r'''
real[['p_conv', 'p_HC1', 'p_cluster', 'p_wild', 'p_FP', 'p_unscaled', 'p_rank_scaled', 'p_rank_unscaled']].round(3)
''')
code(r'''
# 4b. Size test. Drop California. Pretend each control state in turn got the policy (when in fact nothing
# happened) and record how often each method wrongly calls the "effect" significant at the 5% level.
# A trustworthy method should do this about 5% of the time.
oc_noca = oc[oc['state'] != 'CA']
hits = []
for j in ab.CONTROLS:
    ctr = [c for c in ab.CONTROLS if c != j]
    for col in OUTCOLS:
        r, _ = all_pvalues(oc_noca, col, j, ctr, W_C, boot=399)
        hits.append({k: r[k] < 0.05 for k in ['p_conv', 'p_HC1', 'p_HC3', 'p_cluster', 'p_wild', 'p_FP', 'p_unscaled']}
                    | {'p_rank_scaled': r['p_rank_scaled'] <= 0.05, 'p_rank_unscaled': r['p_rank_unscaled'] <= 0.05})
size = pd.DataFrame(hits).mean().rename('share of fake effects called significant at 5%')
print(f'{len(hits)} fake experiments (20 states x 8 outcomes)')
size.to_frame().round(3)
''')
code(r'''
# 4c. Is Ferman-Pinto's size adjustment right? It assumes the noise in a state's estimate shrinks with
# population: variance proportional to 1/population, so a slope of -1 when log(placebo effect squared)
# is plotted against log(population). A slope near 0 would mean small states are not noisier after all.
P = pd.DataFrame(PLAC)
long = P.stack().rename('effect').reset_index().rename(columns={'level_0': 'state', 'level_1': 'outcome'})
long['log_e2'] = np.log(long['effect'] ** 2)
long['log_pop'] = np.log(W_C[long['state']].values)
fit_fp = sm.OLS(long['log_e2'], pd.get_dummies(long['outcome'], dtype=float).assign(log_pop=long['log_pop'])).fit(
    cov_type='cluster', cov_kwds={'groups': pd.factorize(long['state'])[0]})
b, se = fit_fp.params['log_pop'], fit_fp.bse['log_pop']
print(f'slope on log population: {b:.2f} (SE {se:.2f}); 95% CI {b - 1.96 * se:.2f} to {b + 1.96 * se:.2f}; '
      f'Ferman-Pinto assumes -1')
fig, ax = plt.subplots(figsize=(6, 4))
ax.scatter(long['log_pop'], long['log_e2'] - long.groupby('outcome')['log_e2'].transform('mean'), s=10)
xx = np.linspace(long['log_pop'].min(), long['log_pop'].max(), 10)
ax.plot(xx, b * (xx - long['log_pop'].mean()), color='firebrick', label=f'fitted slope {b:.2f}')
ax.plot(xx, -1 * (xx - long['log_pop'].mean()), 'k--', label='Ferman-Pinto assumption (-1)')
ax.set_xlabel('log state population')
ax.set_ylabel('log squared placebo effect (demeaned)')
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(FIG / 'critique_fp_scaling.png', bbox_inches='tight')
''')
code(r'''
# 4d. Standard errors for California with the size adjustment the data actually support.
# Ferman-Pinto multiplies each placebo by (pop_j / pop_CA)^0.5; the fitted slope implies the power -slope/2.
expo = -b / 2
rows = {}
for col in OUTCOLS:
    eff, pl = real.loc[col, 'effect'], pd.Series(PLAC[col])
    se_est = (pl * (W_C[pl.index] / W_C['CA']) ** expo).std(ddof=1)
    rows[col] = {'effect': eff, 'SE, FP power 0.5': real.loc[col, 'se_FP'], f'SE, estimated power {expo:.2f}': se_est,
                 'SE, no adjustment': real.loc[col, 'se_unscaled'],
                 'p, FP': real.loc[col, 'p_FP'], 'p, estimated': 2 * stats.norm.sf(abs(eff) / se_est),
                 'p, no adjustment': real.loc[col, 'p_unscaled']}
fp_alt = pd.DataFrame(rows).T
fp_alt.round(3)
''')
md("D1")

# ================================================================== Q5 weights and heteroskedasticity
md("E0")
code(r'''
# 5a. Residuals from Dube's main regression (eq. 1), fitted with and without population weights
def eq1_resid(col, weighted):
    yv, X, wv, d = ab.fe_design(oc, col, win_c, weights='mean' if weighted else None)
    fit = sm.WLS(yv, X, weights=wv).fit()
    d = d.assign(resid=fit.resid, wresid=fit.wresid, log_pop=np.log(d['state'].map(W_C)))
    return fit, d[d['state'] != 'CA']          # California's residuals are zero by construction

rows = {}
for col in ['DD_emp', 'DD_wage', 'FS_emp', 'FS_wage']:
    for weighted in [False, True]:
        fit, d = eq1_resid(col, weighted)
        e = d['wresid'].values
        Z = sm.add_constant(d[['log_pop']].values)
        bp = het_breuschpagan(e, Z)
        Zw = sm.add_constant(np.column_stack([d['log_pop'], (d['yq'] - Q('2015Q1')).apply(lambda x: x.n) / 4]))
        wh = het_white(e, Zw)
        big = d['log_pop'] > d['log_pop'].median()
        gq = (e[~big] ** 2).mean() / (e[big] ** 2).mean()
        p_gq = 2 * min(stats.f.sf(gq, (~big).sum() - 1, big.sum() - 1), stats.f.cdf(gq, (~big).sum() - 1, big.sum() - 1))
        rows[(col, 'population-weighted' if weighted else 'unweighted')] = {
            'BP stat': bp[0], 'BP p': bp[1], 'White stat': wh[0], 'White p': wh[1],
            'GQ: small/large variance': gq, 'GQ p': p_gq}
het = pd.DataFrame(rows).T
het.round(3)
''')
code(r'''
# 5b. The picture behind the tests: residual variance of each state against its population (log scale).
# Weighting by population is the right fix if variance falls one-for-one with population (slope -1)
# before weighting, and is flat (slope 0) after weighting.
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
slopes = {}
for ax, col in zip(axes, ['DD_emp', 'DD_wage']):
    for weighted, c in [(False, 'grey'), (True, 'navy')]:
        fit, d = eq1_resid(col, weighted)
        v = d.groupby('state').agg(lv=('wresid', lambda x: np.log((x ** 2).mean())), lp=('log_pop', 'first'))
        s = np.polyfit(v['lp'], v['lv'], 1)
        slopes[(col, 'weighted' if weighted else 'unweighted')] = s[0]
        ax.scatter(v['lp'], v['lv'], color=c, s=18, label=f"{'weighted' if weighted else 'unweighted'} (slope {s[0]:.2f})")
        ax.plot(v['lp'], np.polyval(s, v['lp']), color=c, lw=0.8)
        for st, r in v.iterrows():
            if weighted:
                ax.annotate(st, (r['lp'], r['lv']), fontsize=6)
    ax.set_xlabel('log population')
    ax.set_ylabel('log residual variance')
    ax.set_title(col, fontsize=10)
    ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(FIG / 'critique_resid_variance.png', bbox_inches='tight')
pd.Series(slopes).round(2)
''')
code(r'''
# 5c. The variance slopes suggest weighting by the square root of population instead. Does it pass the
# tests, and does it change the estimates? (Simple DD, QCEW fast food.)
rows = {}
for lab, wopt, wvec in [('population (Dube)', 'mean', W_C), ('square root of population', 'sqrt', np.sqrt(W_C)),
                        ('equal weights', None, W_C * 0 + 1)]:
    r = {}
    for col in ['DD_emp', 'DD_wage']:
        yv, X, wv, d = ab.fe_design(oc, col, win_c, weights=wopt)
        fit = sm.WLS(yv, X, weights=wv).fit()
        keep = (d['state'] != 'CA').values
        r[f"BP p ({col.split('_')[1]})"] = het_breuschpagan(fit.wresid[keep], sm.add_constant(np.log(d['state'].map(W_C).values[keep])))[1]
    x = ab.run_spec(oc, 'DD', win_c, method='dd', w=wvec, placebo=False)
    for p in ['A', 'B']:
        r[f'{p} emp'], r[f'{p} OWE'] = x.loc[(p, 'emp'), 'effect'], x.loc[(p, 'emp'), 'effect'] / x.loc[(p, 'wage'), 'effect']
    rows[lab] = r
pd.DataFrame(rows).T.round(3)
''')
code(r'''
# 5d. Are the errors correlated over time within a state? (This matters for every placebo method,
# which treats each state's post-period average as one independent draw.)
rows = {}
for col in ['DD_emp', 'DD_wage']:
    fit, d = eq1_resid(col, True)
    d = d.sort_values(['state', 'yq'])
    d['lag'] = d.groupby('state')['wresid'].shift(1)
    d.loc[d['yq'] == Q('2022Q1'), 'lag'] = np.nan                 # no lag across the COVID gap
    dd_ = d.dropna(subset=['lag'])
    ar = sm.OLS(dd_['wresid'], sm.add_constant(dd_['lag'])).fit(cov_type='cluster',
                                                                cov_kwds={'groups': pd.factorize(dd_['state'])[0]})
    dw = d[d['yq'] <= Q('2019Q4')].groupby('state')['wresid'].apply(lambda x: durbin_watson(x.values))
    lb = d[d['yq'] <= Q('2019Q4')].groupby('state')['wresid'].apply(lambda x: acorr_ljungbox(x.values, lags=[4])['lb_pvalue'].iloc[0])
    rows[col] = {'AR(1) coefficient': ar.params['lag'], 'its p-value': ar.pvalues['lag'],
                 'median Durbin-Watson': dw.median(), 'states with DW < 1.5': int((dw < 1.5).sum()),
                 'states failing Ljung-Box (lag 4, 5%)': int((lb < 0.05).sum())}
pd.DataFrame(rows).T.round(3)
''')
md("E1")

# ================================================================== Q6 ghost-guns battery
md("F0")
code(r'''
# 6a. Are the residuals normal? Jarque-Bera on the weighted residuals of eq. 1, and Cullen-Frey graphs
rows = {}
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, col in zip(axes, ['DD_emp', 'DD_wage']):
    fit, d = eq1_resid(col, True)
    e = d['wresid']
    jb, p = stats.jarque_bera(e)[:2]
    rows[col] = {'skewness': stats.skew(e), 'kurtosis': stats.kurtosis(e, fisher=False), 'JB': jb, 'JB p': p}
    ab.cullen_frey(e, ax, title=f'{col}: weighted residuals')
axes[0].legend(fontsize=7)
plt.tight_layout()
pd.DataFrame(rows).T.round(3)
''')
code(r'''
# 6b. Should the outcomes be in logs? Box-Cox: we try a range of transformations of the raw (not
# seasonally adjusted) outcome in the eq. 1 regression and see which fits best. lambda = 0 is the log,
# lambda = 1 is the plain level.
raw_y = {'emp per capita': qc.set_index(['state', 'yq'])['ff_emp'] / qc.set_index(['state', 'yq'])['pop'],
         'weekly wage': qc.set_index(['state', 'yq'])['ff_wage']}
lam_grid = np.round(np.arange(-1.0, 2.01, 0.05), 2)
rows, prof = {}, {}
for name, yraw in raw_y.items():
    o_bc = oc[['state', 'yq', 'pop']].copy()
    o_bc['y'] = yraw.reindex(pd.MultiIndex.from_frame(o_bc[['state', 'yq']])).values
    o_bc['y'] = o_bc['y'] / np.exp(np.log(o_bc['y']).mean())        # scale to geometric mean 1
    ll = []
    for lam in lam_grid:
        o_bc['z'] = np.log(o_bc['y']) if lam == 0 else (o_bc['y'] ** lam - 1) / lam
        yv, X, wv, d = ab.fe_design(o_bc, 'z', win_c, weights=None)
        Xq = X.join(pd.get_dummies(d['state'] + '_' + d['yq'].dt.quarter.astype(str), dtype=float))  # state seasonality
        with warnings.catch_warnings():               # the extra dummies overlap with the state effects;
            warnings.simplefilter('ignore')           # that does not change the fit, so silence the warning
            ssr = sm.OLS(yv, Xq).fit().ssr
        n = len(yv)
        ll.append(-n / 2 * np.log(ssr / n) + (lam - 1) * np.log(d['y']).sum())
    ll = np.array(ll)
    prof[name] = ll
    lam_hat = lam_grid[ll.argmax()]
    inside = lam_grid[ll >= ll.max() - stats.chi2.ppf(0.95, 1) / 2]
    rows[name] = {'best lambda': lam_hat, '95% CI': f'{inside.min():.2f} to {inside.max():.2f}',
                  'LR test lambda=0 (log) p': stats.chi2.sf(2 * (ll.max() - ll[lam_grid == 0][0]), 1),
                  'LR test lambda=1 (level) p': stats.chi2.sf(2 * (ll.max() - ll[lam_grid == 1][0]), 1)}
pd.DataFrame(rows).T
''')
code(r'''
# 6c. Functional form: RESET test on the long pooled DD (all pre quarters vs post). We add the squared
# and cubed fitted values; if they help predict the outcome, the linear model is missing something.
rows = {}
for col in ['DD_emp', 'DD_wage']:
    yv, X, wv, d = ab.pooled_design(oc, col, win_c['pre'] + win_c['post'], win_c['post'])
    fit = sm.WLS(yv, X, weights=wv).fit()
    Xr = X.assign(yhat2=fit.fittedvalues ** 2, yhat3=fit.fittedvalues ** 3)
    full = sm.WLS(yv, Xr, weights=wv).fit()
    F = full.compare_f_test(fit)
    fcl = sm.WLS(yv, Xr, weights=wv).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(d['state'])[0]})
    wald = fcl.wald_test('yhat2 = 0, yhat3 = 0', scalar=True)
    rows[col] = {'RESET F': F[0], 'p (classical)': F[1], 'p (clustered)': float(wald.pvalue)}
pd.DataFrame(rows).T.round(3)
''')
code(r'''
# 6d. Trend sensitivity: the long pooled DD with no California trend, a linear trend, a quadratic trend
# and a flexible spline. BIC rewards fit but penalizes extra terms (lower is better).
rows = {}
for trend in [None, 'linear', 'quadratic', 'spline']:
    r = {}
    for col in ['DD_emp', 'DD_wage']:
        yv, X, wv, d = ab.pooled_design(oc, col, win_c['pre'] + win_c['post'], win_c['post'], trend=trend)
        fit = sm.WLS(yv, X, weights=wv).fit()
        r[col.split('_')[1]], r[f"BIC {col.split('_')[1]}"] = 100 * fit.params['ca_post'], fit.bic
    r['OWE'] = r['emp'] / r['wage']
    rows[trend or 'none'] = r
pd.DataFrame(rows).T.round(2)
''')
code(r'''
# 6e. Do the fixed effects belong? F-tests dropping all state effects, or all quarter effects
rows = {}
for col in ['DD_emp', 'DD_wage']:
    yv, X, wv, d = ab.pooled_design(oc, col, win_c['pre'] + win_c['post'], win_c['post'])
    full = sm.WLS(yv, X, weights=wv).fit()
    for lab, pre in [('state', 's_'), ('quarter', 'q_')]:
        r = sm.WLS(yv, X.drop(columns=[c for c in X if c.startswith(pre)]), weights=wv).fit()
        F, p, df = full.compare_f_test(r)
        rows[(col, f'{lab} effects')] = {'F': F, 'p': p, 'restrictions': int(df)}
pd.DataFrame(rows).T.round(3)
''')
code(r'''
# 6f. Influential observations: Cook's distance in the long pooled DD. We drop every state-quarter
# above the usual 4/n cutoff and re-estimate.
rows = {}
for col in ['DD_emp', 'DD_wage']:
    yv, X, wv, d = ab.pooled_design(oc, col, win_c['pre'] + win_c['post'], win_c['post'])
    sw = np.sqrt(wv)
    ols = sm.OLS(yv * sw, X.mul(sw, axis=0)).fit()
    cook = ols.get_influence().cooks_distance[0]
    keep = cook <= 4 / len(yv)
    refit = sm.WLS(yv[keep], X[keep], weights=wv[keep]).fit()
    top = d.assign(cook=cook).nlargest(3, 'cook')
    rows[col] = {'effect': 100 * ols.params['ca_post'], 'observations above 4/n': int((~keep).sum()),
                 'effect without them': 100 * refit.params['ca_post'],
                 'most influential': ', '.join(f"{r.state} {r.yq}" for r in top.itertuples())}
pd.DataFrame(rows).T
''')
code(r'''
# 6g. Leave one control state out: re-estimate simple and synthetic DD 20 times, dropping one state each time
rows = {}
for j in ['none'] + ab.CONTROLS:
    ctr = [c for c in ab.CONTROLS if c != j]
    r = {}
    for m in ['dd', 'sdid']:
        x = ab.run_spec(oc, 'DD', win_c, method=m, controls=ctr, placebo=False)
        for p in ['A', 'B']:
            r[(m.upper(), p, 'emp')] = x.loc[(p, 'emp'), 'effect']
            r[(m.upper(), p, 'OWE')] = x.loc[(p, 'emp'), 'effect'] / x.loc[(p, 'wage'), 'effect']
    rows[j] = r
loo = pd.DataFrame(rows).T
loo.index.name = 'dropped state'
print('range across the 20 drops:')
display(loo.drop('none').agg(['min', 'max']).round(2))
loo.loc[['none', 'ID', 'UT', 'PA', 'TX', 'GA', 'NH']].round(2)
''')
code(r'''
# 6h. Minimum detectable effect: with these standard errors, how big would a job loss have to be before
# we could reliably detect it (80% power, 5% test)? Rule of thumb: 2.8 x standard error.
rows = {}
for m in ['dd', 'sdid']:
    r = ab.run_spec(oc, 'DD', win_c, method=m, placebo_pool='controls')
    for p in ['A', 'B']:
        se_e, wg = r.loc[(p, 'emp'), 'se'], r.loc[(p, 'wage'), 'effect']
        rows[(m.upper(), p)] = {'emp SE': se_e, 'smallest detectable job loss (%)': 2.8 * se_e,
                                'as an OWE': -2.8 * se_e / wg}
pd.DataFrame(rows).T.round(2)
''')
md("F1")

# ================================================================== Q8 control group
md("H0")
code(r'''
# 8a. Dube's preferred estimate (QCEW synthetic DiD, fast food) with a wider "non-increaser" control group:
# the 20 federal-minimum states plus the four states whose (higher) minimum wage did not change between
# 2023Q4 and 2025Q3 -- Arkansas, Massachusetts, New Mexico and West Virginia.
ST_NI = {**ab.STATES, **ab.NONINCREASERS}
qc_ni = ab.load_qcew(ab.load_pop(ST_NI), ST_NI)
oc_ni = ab.build_outcomes(qc_ni)
CTRL_NI = ab.CONTROLS + list(ab.NONINCREASERS.values())


def preferred(o, controls):
    """Dube's preferred spec: QCEW fast-food synthetic DiD, employment-fitted weights, Panels A and B."""
    r = ab.run_spec(o, 'DD', win_c, method='sdid', controls=controls, placebo_pool='controls')
    w = ab.sdid_weights(ab.wide(o, 'DD_emp'), 'CA', controls, win_c)['omega']
    row = {}
    for p in ['A', 'B']:
        row[(p, 'wage')], row[(p, 'emp')] = r.loc[(p, 'wage'), 'effect'], r.loc[(p, 'emp'), 'effect']
        row[(p, 'emp SE')], row[(p, 'emp p')] = r.loc[(p, 'emp'), 'se'], r.loc[(p, 'emp'), 'p_normal']
        row[(p, 'OWE')] = row[(p, 'emp')] / row[(p, 'wage')]
    row = {k: round(v, 3) for k, v in row.items()}
    row[('', 'top states (%)')] = ', '.join(f'{k} {100 * v:.0f}' for k, v in w.sort_values(ascending=False).head(6).items() if v > 0.005)
    return row

ctrl_tab = pd.DataFrame({'Dube: 20 federal-minimum states': preferred(oc_ni, ab.CONTROLS),
                         'non-increasers: 20 + AR, MA, NM, WV': preferred(oc_ni, CTRL_NI)}).T
ctrl_tab.round(3)
''')
md("H1")
code(r'''
# 8b. Dube's own earlier critique: are control states from one region driving the answer?
# Re-run the preferred spec dropping each Census region of control states in turn.
regional = {'all 20 (Dube)': preferred(oc, ab.CONTROLS)}
for reg, sts in ab.REGIONS.items():
    regional[f'without the {reg} ({len(sts)} states)'] = preferred(oc, [c for c in ab.CONTROLS if c not in sts])
regional = pd.DataFrame(regional).T
print('control states by region:', {k: ', '.join(v) for k, v in ab.REGIONS.items()})
regional.round(3)
''')
md("H2")

# ================================================================== scorecard
md("G0")
code(r'''
score = pd.DataFrame([
    ['1 Timeline and COVID',
     f"OWE range {curve['OWE'].min():.2f} to {curve['OWE'].max():.2f} across {len(curve)} variants; "
     f"{(curve['OWE'] < -0.4).mean():.0%} below -0.4"],
    ['2 Dropping the intercept',
     f"SDID OWE (A): Dube's version {icpt.loc[list(V4)[0], ('A', 'OWE')]:.2f}, with intercept "
     f"{icpt.loc[list(V4)[2], ('A', 'OWE')]:.2f}, with intercept + wage weights {icpt.loc[list(V4)[3], ('A', 'OWE')]:.2f}"],
    ['3 Pre-trends and DDD',
     'DD emp pre-trend p (2015-23 slope) = {:.2f}; full-service DDD = {:.2f}'.format(
         pretrend.loc[(ab.SPEC_LABELS['DD'], 'DD', 'emp'), ('2015-23', 'p slope')],
         pretrend.loc[(ab.SPEC_LABELS['FS'], 'DD', 'emp'), ('2015-23', 'p slope')])],
    ['4 Inference',
     f"false-positive rate: clustered {size['p_cluster']:.0%}, wild bootstrap {size['p_wild']:.0%}, "
     f"Ferman-Pinto {size['p_FP']:.0%}, unscaled placebo {size['p_unscaled']:.0%}; FP size slope {b:.2f} (assumed -1)"],
    ['5 Weights and heteroskedasticity',
     'BP p, DD emp: unweighted {:.3f}, weighted {:.3f}'.format(het.loc[('DD_emp', 'unweighted'), 'BP p'],
                                                               het.loc[('DD_emp', 'population-weighted'), 'BP p'])],
], columns=['question', 'key number'])
score
''')
md("G1")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = ROOT / "notebooks" / "03_critique.ipynb"
nbf.write(nb, out)
print("wrote", out, len(cells), "cells")
