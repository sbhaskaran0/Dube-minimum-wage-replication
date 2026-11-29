"""Builds notebooks/02_estimation.ipynb: re-estimating Dube's Tables 1, 2 and C1."""
import sys
from pathlib import Path
import nbformat as nbf

sys.path.insert(0, str(Path(__file__).parent))
from nb_text2 import TEXT

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(key):
    cells.append(nbf.v4.new_markdown_cell(TEXT[key].strip()))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))


md("title")
md("BG")
md("S0")
code(r'''
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import rcParams

ROOT = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import ab1228 as ab                      # shared loading, seasonal adjustment and estimators

%matplotlib inline
rcParams['figure.dpi'] = 110
pd.set_option('display.width', 160)
pd.set_option('display.max_columns', 30)
FIG = ROOT / 'outputs' / 'figures'

pop = ab.load_pop()
qc, qw = ab.load_qcew(pop), ab.load_qwi(pop)
oc = ab.build_outcomes(qc)                                       # QCEW: log wage, log emp/pop (DD) or log gaps (DDD)
ow = ab.build_outcomes(qw, outcomes=('wage', 'emp', 'sep'))      # QWI adds the log separation rate
win_c, win_w = ab.default_windows(ab.QCEW_END), ab.default_windows(ab.QWI_END)
print('QCEW panel', oc.shape, '| QWI panel', ow.shape)
print('pre-period quarters used to fit SDID:', len(win_c['pre']), '| post quarters QCEW / QWI:',
      len(win_c['post']), '/', len(win_w['post']))
''')
code(r'''
# Dube's published numbers (Tables 1, 2 and C1), typed in from the paper. Rows: panel x spec.
SPEC_ORDER = list(ab.SPEC_LABELS.values())
idx = pd.MultiIndex.from_product([['A', 'B'], SPEC_ORDER], names=['panel', 'spec'])
dube_t1 = {
    'dd': pd.DataFrame({'wage': [7.50, 7.61, 7.55, 7.61, 6.75, 7.19, 6.00, 4.70],
                        'se_wage': [.81, .80, .96, .90, .61, .52, .65, .57],
                        'emp': [-1.39, -.38, -1.50, -2.19, -1.28, .28, -.44, -1.02],
                        'se_emp': [.44, .58, .43, .39, .60, .77, .71, .63],
                        'OWE': [-.19, -.05, -.20, -.29, -.19, .04, -.07, -.22]}, index=idx),
    'sdid': pd.DataFrame({'wage': [6.99, 6.91, 7.48, 6.36, 6.71, 6.53, 6.13, 5.46],
                          'se_wage': [.71, .54, .65, .71, .60, .57, .52, .53],
                          'emp': [-.26, .07, -.23, .04, -.02, .35, .32, .57],
                          'se_emp': [.54, .58, .46, .49, .66, .74, .63, .66],
                          'OWE': [-.04, .01, -.03, .01, .00, .05, .05, .10]}, index=idx)}
dube_t2 = {
    'dd': pd.DataFrame({'wage': [7.62, 7.00, 8.77, 7.67, 6.44, 6.91, 5.77, 5.99],
                        'se_wage': [.67, .71, .87, .73, .59, .75, .58, .64],
                        'emp': [-.34, .25, -.30, -.54, -.62, .59, .31, .14],
                        'se_emp': [.49, .57, .50, .61, .47, .88, .62, .55],
                        'sep': [-12.74, -13.08, -15.37, -18.84, -22.49, -19.80, -22.47, -25.12],
                        'se_sep': [1.17, 1.13, 1.07, 1.14, 1.58, 2.61, 1.37, 1.44],
                        'OWE': [-.04, .04, -.03, -.07, -.10, .09, .05, .02]}, index=idx),
    'sdid': pd.DataFrame({'wage': [5.60, 6.75, 6.35, 5.01, 6.00, 6.23, 5.90, 5.72],
                          'se_wage': [.66, .59, .52, .38, .61, .76, .47, .57],
                          'emp': [.74, 1.49, .70, .77, .87, 1.65, .97, .98],
                          'se_emp': [.46, .72, .42, .50, .49, .85, .52, .50],
                          'sep': [-18.97, -17.67, -17.95, -15.71, -21.71, -23.14, -19.21, -18.67],
                          'se_sep': [1.30, 3.37, .71, .97, 1.81, 4.38, .75, 1.00],
                          'OWE': [.13, .22, .11, .15, .15, .26, .16, .17]}, index=idx)}
dube_c1 = pd.DataFrame({'wage': [6.99, 7.08, 6.80, 6.99, 5.24, 8.04, 6.85],
                        'emp': [-.26, -.05, -.36, -.24, -.26, -.79, -.46],
                        'OWE': [-.037, -.007, -.054, -.034, -.049, -.098, -.068]},
                       index=['1 Baseline', '2 No ridge penalty', '3 Penalty x 0.5', '4 Penalty x 2',
                              '5 Separate wage and emp weights', '6 No simplex constraint',
                              '7 Stata sdid / ADHS with intercept'])
DUBE_WEIGHTS = pd.Series({'ID': 61, 'UT': 22, 'PA': 7, 'TX': 7, 'GA': 4}, name='Dube (%)')


def compare(ours, dube, cols):
    """Side-by-side table: our estimate, Dube's, and the difference, for each column in cols."""
    ours = ours.loc[dube.index]
    t = pd.concat({'ours': ours[cols], 'Dube': dube[cols], 'ours - Dube': ours[cols] - dube[cols]}, axis=1)
    return t.round(2)
''')

# ------------------------------------------------------------- 1 validation
md("V0")
code(r'''
# Check 1. Our quick DD formula equals the full regression (state FE, quarter FE, CA x quarter dummies,
# population weights), for all eight QCEW outcomes.
gaps = {}
for col in [f'{s}_{v}' for s in ab.SPECS for v in ('wage', 'emp')]:
    yv, X, wv, d = ab.fe_design(oc, col, win_c)
    fit = ab.wls(yv, X, wv)
    reg = pd.Series({q: fit.params.get(f'ca_{q}', 0.0) for q in win_c['quarters']})
    quick = ab.dd_event(ab.wide(oc, col)[win_c['quarters']], 'CA', ab.CONTROLS, ab.pop_weights(oc), ab.BASE)
    gaps[col] = (reg - quick).abs().max()
gaps = pd.Series(gaps, name='largest gap (log points)')
# Exact whenever the panel is complete. The low-wage composite (LW) is missing ND and WY in 2025Q1,
# so there the regression and the shortcut differ very slightly in that one quarter.
assert gaps.drop(['LW_wage', 'LW_emp']).max() < 1e-10 and gaps.max() < 1e-3
gaps.to_frame().T
''')
code(r'''
# Check 2. Our synthetic DiD code on the textbook example: California's 1989 tobacco tax (Prop 99).
# Arkhangelsky et al. (2021, Table 1) report an effect of -15.6 packs per person, with state weights
# Nevada .124, New Hampshire .105, Connecticut .078, Delaware .070, Colorado .058.
p99 = pd.read_csv(ROOT / 'data' / 'raw' / 'validation' / 'california_prop99.csv', sep=';')
Y99 = p99.pivot(index='State', columns='Year', values='PacksPerCapita')
yrs = list(Y99.columns)
win99 = {'quarters': yrs, 'pre': [y for y in yrs if y < 1989], 'post': [y for y in yrs if y >= 1989],
         'base': 1988, 'panel_b': [y for y in yrs if y < 1989]}
ctrl99 = [s for s in Y99.index if s != 'California']
w99 = ab.sdid_weights(Y99, 'California', ctrl99, win99, intercept=True, sigma='adhs')
tau99 = ab.sdid_apply(Y99, 'California', w99, win99)[1]['tau']
print(f'effect: {tau99:.2f} packs per person (published: -15.6)')
assert abs(tau99 + 15.6) < 0.1
pd.DataFrame({'our weight': w99['omega'].sort_values(ascending=False).head(5).round(3),
              'published': [.124, .105, .078, .070, .058]})
''')
md("V1")

# ------------------------------------------------------------- 2 Table 1
md("T0")
code(r'''
# QCEW, both estimators, Ferman-Pinto SEs computed the way that reproduces Dube (California stays
# in the comparison group of each placebo run; see Section 5)
t1 = {m: ab.table_block(oc, win_c, method=m, placebo_pool='all') for m in ['dd', 'sdid']}
print('Simple difference-in-differences (DD and the three DDD versions)')
compare(t1['dd'], dube_t1['dd'], ['wage', 'emp', 'OWE'])
''')
code(r'''
print('Synthetic difference-in-differences (SDID and the three SDDD versions)')
compare(t1['sdid'], dube_t1['sdid'], ['wage', 'emp', 'OWE'])
''')
code(r'''
# Standard errors next to Dube's
se_cmp = pd.concat({m.upper(): compare(t1[m], dube_t1[m], ['se_wage', 'se_emp'])[['ours', 'Dube']] for m in t1}, axis=1)
se_cmp
''')
md("T1")

# ------------------------------------------------------------- 3 event studies
md("E0")
code(r'''
# Figure 2 replica: quarter-by-quarter effects relative to 2023Q4, with 95% Ferman-Pinto intervals
bands = {(s, v, m): ab.event_with_se(oc, s, v, win_c, method=m)
         for s in ab.SPECS for v in ('wage', 'emp') for m in ('dd', 'sdid')}
fig, axes = plt.subplots(4, 2, figsize=(12, 13), sharex=True)
for i, s in enumerate(ab.SPECS):
    for j, v in enumerate(['wage', 'emp']):
        ax = axes[i, j]
        for m, col, mk, sh in [('dd', 'navy', 'o', -20), ('sdid', 'firebrick', 's', 20)]:
            b = bands[(s, v, m)]
            x = b.index.to_timestamp() + pd.Timedelta(days=sh)
            ax.errorbar(x, b['coef'], yerr=1.96 * b['se'], fmt=mk, ms=3.5, color=col, lw=0.8,
                        capsize=0, label={'dd': 'DD / DDD', 'sdid': 'SDID / SDDD'}[m])
        ax.axhline(0, color='grey', lw=0.8)
        ax.axvline(pd.Timestamp('2024-04-01'), color='grey', ls='--', lw=0.8)
        ax.set_title(f"{ab.SPEC_LABELS[s]}: log {'wage' if v == 'wage' else 'employment'}", fontsize=10)
        ax.set_ylabel('% relative to 2023Q4')
axes[0, 0].legend(fontsize=8)
plt.tight_layout()
plt.savefig(FIG / 'fig2_replica_event_studies.png', bbox_inches='tight')
''')
md("E1")

# ------------------------------------------------------------- 4 SDID weights and Figure 3
md("W0")
code(r'''
w_emp = ab.sdid_weights(ab.wide(oc, 'DD_emp'), 'CA', ab.CONTROLS, win_c)
wt = pd.concat([(100 * w_emp['omega']).round(1).rename('ours (%)'), DUBE_WEIGHTS], axis=1).fillna(0)
wt = wt[(wt > 0.5).any(axis=1)].sort_values('ours (%)', ascending=False)
print(f"penalty size (zeta) = {w_emp['zeta']:.4f}; pre-period fit error (RMSE) = {100 * w_emp['rmse_pre']:.2f} log points")
wt
''')
code(r'''
# Figure 3 replica: seasonally adjusted fast-food jobs per 1,000 residents, California vs its synthetic version
Y = ab.wide(oc, 'DD_emp')
synth = (w_emp['omega'].values[:, None] * Y.loc[w_emp['omega'].index]).sum()
ctrl_avg = (Y.loc[ab.CONTROLS].mul(ab.pop_weights(oc)[ab.CONTROLS], axis=0).sum() / ab.pop_weights(oc)[ab.CONTROLS].sum())
fig, ax = plt.subplots(figsize=(10, 4.5))
for s, lab, st in [(Y.loc['CA'], 'California', '-'), (synth, 'Synthetic California (SDID weights)', '--'),
                   (ctrl_avg, 'Population-weighted average of 20 controls', ':')]:
    s = 1000 * np.exp(s)
    for part in [s[s.index < ab.COVID_START], s[s.index > ab.COVID_END]]:
        ax.plot(part.index.to_timestamp(), part.values, st, color={'-': 'black', '--': 'firebrick', ':': 'navy'}[st],
                label=lab if part.index[0].year == 2015 else None)
ax.axvline(pd.Timestamp('2024-04-01'), color='grey', ls='--', lw=0.8)
ax.set_ylabel('jobs per 1,000 residents (seasonally adjusted)')
ax.set_title('Figure 3 replica: California and synthetic California (COVID quarters left out)')
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(FIG / 'fig3_replica_synthetic.png', bbox_inches='tight')
''')
md("W1")

# ------------------------------------------------------------- 5 Table 2 QWI
md("Q0")
code(r'''
t2 = {m: ab.table_block(ow, win_w, method=m, outcomes=('wage', 'emp', 'sep'), placebo_pool='all')
      for m in ['dd', 'sdid']}
print('QWI, simple DD / DDD')
compare(t2['dd'], dube_t2['dd'], ['wage', 'emp', 'sep', 'OWE'])
''')
code(r'''
print('QWI, synthetic DD / DDD (separation rate uses its own weights)')
compare(t2['sdid'], dube_t2['sdid'], ['wage', 'emp', 'sep', 'OWE'])
''')
md("Q1")

# ------------------------------------------------------------- 6 Table C1
md("C0")
code(r'''
# Each row changes one setting of the synthetic DiD (QCEW fast food, Panel A)
c1_specs = {
    '1 Baseline': dict(),
    '2 No ridge penalty': dict(zeta_mult=0.0),
    '3 Penalty x 0.5': dict(zeta_mult=0.5),
    '4 Penalty x 2': dict(zeta_mult=2.0),
    '5 Separate wage and emp weights': dict(weight_from='own'),
    '6 No simplex constraint': dict(simplex=False),
    '7 Stata sdid / ADHS with intercept': dict(weight_from='own', intercept=True, sigma='adhs'),
}
rows = {}
for name, kw in c1_specs.items():
    r = ab.run_spec(oc, 'DD', win_c, method='sdid', placebo=False, **kw)
    panel = 'tau' if name.startswith('7') else 'A'          # Stata's sdid reports the time-weighted effect
    wg, em = r.loc[(panel, 'wage'), 'effect'], r.loc[(panel, 'emp'), 'effect']
    rows[name] = {'wage': wg, 'emp': em, 'OWE': em / wg}
c1 = pd.DataFrame(rows).T
pd.concat({'ours': c1, 'Dube': dube_c1, 'ours - Dube': c1 - dube_c1}, axis=1).round(3)
''')
md("C1")

# ------------------------------------------------------------- 7 FP reconciliation
md("F0")
code(r'''
# How Dube's placebo standard errors are built matters. We compute the QCEW DD standard errors two ways:
# (a) standard: each fake-treated control state is compared with the other 19 controls;
# (b) California is left in the comparison group of every placebo run.
std_pool = ab.table_block(oc, win_c, method='dd', placebo_pool='controls')
fp_cmp = pd.concat({'(a) standard': std_pool[['se_wage', 'se_emp']],
                    '(b) CA kept in': t1['dd'][['se_wage', 'se_emp']],
                    'Dube': dube_t1['dd'][['se_wage', 'se_emp']]}, axis=1).loc[dube_t1['dd'].index]
fp_cmp.round(2)
''')
code(r'''
# Average absolute distance from Dube's SEs under each method
dist = {k: (fp_cmp[k] - fp_cmp['Dube']).abs().mean() for k in ['(a) standard', '(b) CA kept in']}
pd.DataFrame(dist).round(3)
''')
md("F1")

# ------------------------------------------------------------- 8 summary
md("Z0")
code(r'''
summary = pd.DataFrame([
    ['QCEW DD, Panel A: wage / emp / OWE', '+7.50 / -1.39 / -0.19',
     '{:+.2f} / {:+.2f} / {:+.2f}'.format(*t1['dd'].loc[('A', SPEC_ORDER[0]), ['wage', 'emp', 'OWE']])],
    ['QCEW SDID, Panel A (his preferred): wage / emp / OWE', '+6.99 / -0.26 / -0.04',
     '{:+.2f} / {:+.2f} / {:+.2f}'.format(*t1['sdid'].loc[('A', SPEC_ORDER[0]), ['wage', 'emp', 'OWE']])],
    ['QCEW SDID, Panel B: wage / emp / OWE', '+6.71 / -0.02 / +0.00',
     '{:+.2f} / {:+.2f} / {:+.2f}'.format(*t1['sdid'].loc[('B', SPEC_ORDER[0]), ['wage', 'emp', 'OWE']])],
    ['QWI DD, Panel A: wage / emp / sep', '+7.62 / -0.34 / -12.74',
     '{:+.2f} / {:+.2f} / {:+.2f}'.format(*t2['dd'].loc[('A', SPEC_ORDER[0]), ['wage', 'emp', 'sep']])],
    ['QWI SDID, Panel A: wage / emp / sep', '+5.60 / +0.74 / -18.97',
     '{:+.2f} / {:+.2f} / {:+.2f}'.format(*t2['sdid'].loc[('A', SPEC_ORDER[0]), ['wage', 'emp', 'sep']])],
    ['Largest SDID weights', 'ID 61, UT 22, PA 7, TX 7, GA 4',
     ', '.join(f'{k} {v:.0f}' for k, v in (100 * w_emp['omega']).sort_values(ascending=False).head(5).items())],
    ['Range of OWE across all 32 QCEW + QWI estimates', '-0.29 to +0.26',
     '{:+.2f} to {:+.2f}'.format(*[f(pd.concat([t1['dd'], t1['sdid'].loc[['A', 'B']], t2['dd'], t2['sdid'].loc[['A', 'B']]])['OWE'])
                                   for f in (np.min, np.max)])],
], columns=['quantity', 'Dube (2026)', 'ours'])
summary
''')
md("Z1")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = ROOT / "notebooks" / "02_estimation.ipynb"
nbf.write(nb, out)
print("wrote", out, len(cells), "cells")
