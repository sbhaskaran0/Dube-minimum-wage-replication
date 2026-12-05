"""Builds notebooks/04_paper_exhibits.ipynb: Dube's tables and figures, ours next to his."""
import sys
from pathlib import Path
import nbformat as nbf

sys.path.insert(0, str(Path(__file__).parent))
from nb_text4 import TEXT

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(key):
    cells.append(nbf.v4.new_markdown_cell(TEXT[key].strip()))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))


md("title")
code(r'''
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from IPython.display import HTML, display

ROOT = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import ab1228 as ab                 # data and estimators
import exhibits as ex               # Dube-style tables and figures
import dube_published as dp         # Dube's published numbers

%matplotlib inline
ex.dube_style()
FIG, TAB = ROOT / 'outputs' / 'figures', ROOT / 'outputs' / 'tables'
ORIG = FIG / 'dube_original'
TAB.mkdir(exist_ok=True)
ORIG.mkdir(exist_ok=True)
PDF = ROOT / 'data' / 'raw' / 'paper' / 'w35171.pdf'      # python -P scripts/pull_data.py paper

pop = ab.load_pop()
qc, qw = ab.load_qcew(pop), ab.load_qwi(pop)
oc = ab.build_outcomes(qc)
ow = ab.build_outcomes(qw, outcomes=('wage', 'emp', 'sep'))
win_c, win_w = ab.default_windows(ab.QCEW_END), ab.default_windows(ab.QWI_END)

# Our estimates, with the placebo convention that reproduces Dube's SEs (notebook 2, Section 7)
t1 = {m: ab.table_block(oc, win_c, method=m, placebo_pool='all').loc[['A', 'B']] for m in ['dd', 'sdid']}
t2 = {m: ab.table_block(ow, win_w, method=m, outcomes=('wage', 'emp', 'sep'), placebo_pool='all').loc[['A', 'B']]
      for m in ['dd', 'sdid']}
print('estimates ready')
''')

# ------------------------------------------------------------- tables
md("T0")
code(r'''
LABELS1 = {'Fast food (DD)': 'Fast food', 'vs Full-service': 'vs Full-service',
           'vs Low-wage non-FF': 'vs Low-wage non-FF', 'vs All non-FF private': 'vs All non-FF private'}
PANELS1 = {'A': 'Panel A: Post-period average relative to 2023Q4 base',
           'B': 'Panel B: Post-period average relative to pre-period average (2022Q1–2023Q3) base'}
NOTES1 = ('Sample: California vs. 20 federal-\\$7.25 states, NAICS 722513 (fast-food restaurants), 2015Q1–2025Q3 (QCEW). '
          'Wage: log average weekly wage. Emp: log Emp/pop. Panel A: post-average (2024Q2–2025Q3) minus 2023Q4. '
          'Panel B: post-average minus the 2022Q1–2023Q3 average. DDD outcomes are log differences between fast food and '
          'the indicated within-state comparison sector. Left columns: population-weighted DD/DDD event-study regressions. '
          'Right columns: SDID/SDDD without intercept, weights fitted on employment and applied to both outcomes. '
          'Ferman–Pinto SEs in brackets; OWE SEs (delta method) in parentheses. "Dube (2026)" rows are copied from his '
          'Table 1; "Replication" rows are our estimates from the public QCEW pulled in November 2026, with placebo '
          'SEs computed the way that reproduces his (California kept in each placebo comparison group).')
tex1 = ex.latex_compare_table(t1, dp.TABLE1, ['wage', 'emp'], LABELS1, PANELS1,
                              'Post-period average effects: California vs. control states (Dube 2026 vs. replication)',
                              'tab:t1_replication', NOTES1)
(TAB / 'table1_replication.tex').write_text(tex1, encoding='utf-8')
display(HTML(ex.html_compare_table(t1, dp.TABLE1, ['wage', 'emp'], LABELS1, PANELS1,
                                   'Table 1: Post-period average effects, California vs. control states',
                                   NOTES1.replace('\\$', '$'))))
''')
code(r'''
LABELS2 = {'Fast food (DD)': 'Main (FF vs. controls)', 'vs Full-service': 'vs Full-service (722511)',
           'vs Low-wage non-FF': 'vs Low-wage non-FF', 'vs All non-FF private': 'vs All non-FF private'}
PANELS2 = {'A': 'Panel A: Post-period average (2024Q2–2024Q4) relative to 2023Q4 base',
           'B': 'Panel B: Post-period average minus pre-period average (2022Q1–2023Q3) base'}
NOTES2 = ('Sample: California vs. 20 federal-minimum-wage states, NAICS 722513, all firm sizes and ages, 2015Q1–2024Q4 (QWI). '
          'Wage: log EarnBeg. Emp: log Emp/pop. Sep: log Sep/Emp. SDID/SDDD weights: employment-derived for wage and '
          'employment; own weights for the separation rate. Ferman–Pinto SEs in brackets; OWE SEs in parentheses. '
          '"Dube (2026)" rows are copied from his Table 2 (QWI release R2026Q1); "Replication" rows use release R2026Q2.')
tex2 = ex.latex_compare_table(t2, dp.TABLE2, ['wage', 'emp', 'sep'], LABELS2, PANELS2,
                              'QWI estimates: California fast food vs. 20 federal-minimum-wage states (Dube 2026 vs. replication)',
                              'tab:t2_replication', NOTES2, size='\\scriptsize', colsep='2.5pt')
(TAB / 'table2_replication.tex').write_text(tex2, encoding='utf-8')
display(HTML(ex.html_compare_table(t2, dp.TABLE2, ['wage', 'emp', 'sep'], LABELS2, PANELS2,
                                   'Table 2: QWI estimates, California fast food vs. 20 federal-minimum-wage states',
                                   NOTES2)))
''')
code(r'''
# Table C1: one setting of the synthetic DiD changed at a time (QCEW fast food, Panel A)
c1_specs = {
    '1 Baseline': dict(), '2 No ridge penalty': dict(zeta_mult=0.0), '3 Penalty x 0.5': dict(zeta_mult=0.5),
    '4 Penalty x 2': dict(zeta_mult=2.0), '5 Separate wage and emp weights': dict(weight_from='own'),
    '6 No simplex constraint': dict(simplex=False),
    '7 Stata sdid / ADHS with intercept': dict(weight_from='own', intercept=True, sigma='adhs')}
rows = {}
for name, kw in c1_specs.items():
    r = ab.run_spec(oc, 'DD', win_c, method='sdid', placebo=False, **kw)
    p = 'tau' if name.startswith('7') else 'A'
    wg, em = r.loc[(p, 'wage'), 'effect'], r.loc[(p, 'emp'), 'effect']
    rows[name] = {'wage': wg, 'emp': em, 'OWE': em / wg}
c1 = pd.DataFrame(rows).T
NOTESC1 = ('QCEW SDID, California vs. 20 federal-minimum-wage controls, fast food, Panel A. Rows 2–6 change one setting at '
           'a time. Row 7: Dube runs the Stata sdid command; we use our own textbook SDID with intercept (validated on the '
           'Prop 99 example, notebook 2) and report its time-weighted effect.')
texc1 = ex.latex_c1_table(c1, dp.TABLE_C1, 'SDID robustness to tuning: QCEW fast food, Panel A (Dube 2026 vs. replication)',
                          'tab:c1_replication', NOTESC1)
(TAB / 'tableC1_replication.tex').write_text(texc1, encoding='utf-8')
(TAB / 'replication_tables.tex').write_text(
    ex.standalone_tex(['table1_replication', 'table2_replication', 'tableC1_replication']), encoding='utf-8')
display(HTML(ex.html_c1_table(c1, dp.TABLE_C1, 'Table C1: SDID robustness to tuning, QCEW fast food, Panel A', NOTESC1)))
print('LaTeX written to', TAB)
''')
md("T1")

# ------------------------------------------------------------- figures 1 and 3
md("G0")
code(r'''
for page, cap, name in [(22, 'Figure 1:', 'fig1'), (23, 'Figure 2:', 'fig2'), (25, 'Figure 3:', 'fig3')]:
    ex.crop_paper_figure(PDF, page, cap, ORIG / f'dube_{name}.png')

Y = ab.wide(oc, 'DD_emp')                     # seasonally adjusted log fast-food jobs per resident
Yraw = np.log(qc.pivot(index='state', columns='yq', values='ff_emp') / qc.pivot(index='state', columns='yq', values='pop'))
Wc = ab.pop_weights(oc)[ab.CONTROLS]
qs = win_c['quarters']
pre = win_c['pre']
wavg = lambda M: (M.loc[ab.CONTROLS, qs].mul(Wc, axis=0)).sum() / Wc.sum()
per1000 = lambda s: 1000 * np.exp(s)
POP = qc.pivot(index='state', columns='yq', values='pop')
# Dube's figure lines: control-state jobs per 1,000 residents, weighting by each quarter's population
ctrl_level = lambda M: 1000 * (np.exp(M.loc[ab.CONTROLS, qs]) * POP.loc[ab.CONTROLS, qs]).sum() / POP.loc[ab.CONTROLS, qs].sum()


def side_by_side(png, title_left, draw_right, size=(15, 4.6)):
    fig, (a0, a1) = plt.subplots(1, 2, figsize=size, gridspec_kw={'width_ratios': [1, 1]})
    a0.imshow(mpimg.imread(png))
    a0.axis('off')
    a0.set_title(title_left, fontsize=11)
    draw_right(a1)
    plt.tight_layout()
    return fig


def draw_fig1(ax):
    ex.plot_gapped(ax, per1000(Yraw.loc['CA', qs]), color=ex.COLORS['ca'], lw=1.3, label='California')
    ex.plot_gapped(ax, ctrl_level(Yraw), color=ex.COLORS['ctrl'], lw=1.3, ls=(0, (5, 3)),
                   label='Control states (pop-weighted avg)')
    ex.mark_policy(ax)
    ex.time_axis(ax)
    ax.set_ylabel('Fast-food employment per 1,000 population')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8)
    ax.set_title('Replication', fontsize=11)

fig = side_by_side(ORIG / 'dube_fig1.png', 'Dube (2026), Figure 1', draw_fig1)
plt.savefig(FIG / 'compare_fig1.png', bbox_inches='tight')
''')
code(r'''
w_no = ab.sdid_weights(Y, 'CA', ab.CONTROLS, win_c)                       # Dube: no intercept
synth_no = (w_no['omega'].values[:, None] * Y.loc[w_no['omega'].index, qs]).sum()


def draw_fig3(ax):
    ex.plot_gapped(ax, per1000(Y.loc['CA', qs]), color=ex.COLORS['ca'], lw=1.3, label='California')
    ex.plot_gapped(ax, ctrl_level(Y), color=ex.COLORS['ctrl'], lw=1.3, ls=(0, (5, 3)),
                   label='Control states (pop-weighted avg)')
    ex.plot_gapped(ax, per1000(synth_no), color=ex.COLORS['sdid'], lw=1.3, ls='-.', label='SDID synthetic control')
    ex.mark_policy(ax)
    ex.time_axis(ax)
    ax.set_ylabel('Fast-food employment per 1,000 population\n(seasonally adjusted)')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=8)
    ax.set_title('Replication', fontsize=11)

fig = side_by_side(ORIG / 'dube_fig3.png', 'Dube (2026), Figure 3', draw_fig3)
plt.savefig(FIG / 'compare_fig3.png', bbox_inches='tight')
pd.DataFrame({'Dube (%)': dp.SDID_WEIGHTS, 'replication (%)': (100 * w_no['omega']).round(1)}).fillna(0).query(
    '`Dube (%)` > 0 or `replication (%)` > 1').sort_values('replication (%)', ascending=False)
''')
md("G1")

# ------------------------------------------------------------- counterfactuals
md("C0")
code(r'''
def counterfactuals(Y, w_dube, w_int):
    """California and three counterfactual paths for one outcome (log units).
    DD:               control average, shifted by the average pre-period gap (a DiD allows a constant level gap)
    SDID, Dube:       w_dube-weighted controls with no intercept (must match California's level)
    SDID, intercept:  w_int-weighted controls shifted by the average pre-period gap (the textbook omega_0)"""
    ca = Y.loc['CA', qs]
    ctrl = wavg(Y)
    s_no = (w_dube['omega'].values[:, None] * Y.loc[w_dube['omega'].index, qs]).sum()
    s_in = (w_int['omega'].values[:, None] * Y.loc[w_int['omega'].index, qs]).sum()
    return ca, {'DD counterfactual': ctrl + (ca[pre] - ctrl[pre]).mean(),
                'SDID, no intercept (Dube)': s_no,
                'SDID, with intercept': s_in + (ca[pre] - s_in[pre]).mean()}


def fit_stats(ca, cfs):
    """How well does each counterfactual track California before the law, and what does it imply after?"""
    pre_late = [q for q in pre if q >= ab.Q('2022Q1')]
    rows = {}
    for k, cf in cfs.items():
        gap = 100 * (ca - cf)
        t = np.array([(q - ab.BASE).n for q in pre]) / 4
        rows[k] = {'pre-period RMSE, 2015-23 (%)': np.sqrt((gap[pre] ** 2).mean()),
                   'pre-period RMSE, 2022-23 (%)': np.sqrt((gap[pre_late] ** 2).mean()),
                   'pre-period trend in gap (% / yr)': np.polyfit(t, gap[pre].values, 1)[0],
                   'Panel A effect (%)': gap[win_c['post']].mean() - gap[ab.BASE],
                   'Panel B effect (%)': gap[win_c['post']].mean() - gap[win_c['panel_b']].mean()}
    return pd.DataFrame(rows).T


def draw_counterfactuals(ca, cfs, transform, ylabel, title):
    sty = {'DD counterfactual': dict(color=ex.COLORS['ctrl'], ls=(0, (5, 3))),
           'SDID, no intercept (Dube)': dict(color=ex.COLORS['sdid'], ls='-.'),
           'SDID, with intercept': dict(color=ex.COLORS['sdid_int'], ls=(0, (1, 1.5)))}
    panels = [('Dube\'s specification: SDID without intercept', ['DD counterfactual', 'SDID, no intercept (Dube)']),
              ('Textbook SDID: with intercept', ['DD counterfactual', 'SDID, with intercept'])]
    fig, axes = plt.subplots(2, 2, figsize=(14, 7.5), sharex=True, gridspec_kw={'height_ratios': [2.2, 1]})
    for j, (ptitle, keys) in enumerate(panels):
        top, bot = axes[0, j], axes[1, j]
        ex.plot_gapped(top, transform(ca), color=ex.COLORS['ca'], lw=1.5, label='California')
        for k in keys:
            ex.plot_gapped(top, transform(cfs[k]), lw=1.3, label=k, **sty[k])
            ex.plot_gapped(bot, 100 * (ca - cfs[k]), lw=1.2, label=k, **sty[k])
        bot.axhline(0, color='grey', lw=0.8)
        for ax in (top, bot):
            ex.mark_policy(ax, label=(ax is top))
            ax.axvspan(ab.COVID_START.to_timestamp(), ab.COVID_END.to_timestamp(how='end'), color='#f3f3f3', zorder=0)
        top.set_title(ptitle, fontsize=11)
        top.set_ylabel(ylabel)
        bot.set_ylabel('California minus\ncounterfactual (%)')
        top.legend(fontsize=8, loc='lower right')
        ex.time_axis(bot)
    lo = min(a.get_ylim()[0] for a in axes[0]); hi = max(a.get_ylim()[1] for a in axes[0])
    for a in axes[0]:
        a.set_ylim(lo, hi)
    lo = min(a.get_ylim()[0] for a in axes[1]); hi = max(a.get_ylim()[1] for a in axes[1])
    for a in axes[1]:
        a.set_ylim(lo, hi)
    fig.suptitle(title, fontsize=12)
    plt.tight_layout()
    return fig

w_int = ab.sdid_weights(Y, 'CA', ab.CONTROLS, win_c, intercept=True)
ca_e, cf_e = counterfactuals(Y, w_no, w_int)
fig = draw_counterfactuals(ca_e, cf_e, per1000, 'Fast-food jobs per 1,000 residents\n(seasonally adjusted)',
                           'Employment: California against its DD and SDID counterfactuals')
plt.savefig(FIG / 'counterfactuals_employment.png', bbox_inches='tight')
plt.show()
fit_stats(ca_e, cf_e).round(2)
''')
md("C1")
code(r'''
# Wages. Dube reuses the employment weights for wages (no intercept). The textbook alternative fits wage
# weights with an intercept.
Yw = ab.wide(oc, 'DD_wage')
w_wage_int = ab.sdid_weights(Yw, 'CA', ab.CONTROLS, win_c, intercept=True)
ca_w, cf_w = counterfactuals(Yw, w_no, w_wage_int)
fig = draw_counterfactuals(ca_w, cf_w, np.exp, 'Fast-food average weekly wage ($)\n(seasonally adjusted)',
                           'Wages: California against its DD and SDID counterfactuals')
plt.savefig(FIG / 'counterfactuals_wage.png', bbox_inches='tight')
plt.show()
weights = pd.DataFrame({'Dube: fitted to employment, no intercept': 100 * w_no['omega'],
                        'fitted to employment, with intercept': 100 * w_int['omega'],
                        'fitted to wages, with intercept': 100 * w_wage_int['omega']}).round(1)
display(weights[(weights > 1).any(axis=1)].sort_values(weights.columns[0], ascending=False))
fit_stats(ca_w, cf_w).round(2)
''')
md("C2")

# ------------------------------------------------------------- figure 2
md("E0")
code(r'''
bands = {(s, v, m): ab.event_with_se(oc, s, v, win_c, method=m)
         for s in ab.SPECS for v in ('wage', 'emp') for m in ('dd', 'sdid')}
TITLES = {'DD': 'DD', 'FS': 'DDD vs full-service', 'LW': 'DDD vs low-wage non-FF', 'NF': 'DDD vs all non-FF'}
fig, axes = plt.subplots(4, 2, figsize=(10, 13))
for i, s in enumerate(ab.SPECS):
    for j, v in enumerate(['wage', 'emp']):
        ax = axes[i, j]
        for m, col, ecol, mk, sh in [('dd', ex.COLORS['dd'], '#8ea2dc', 'o', -18), ('sdid', ex.COLORS['sdid_es'], '#efa08f', 's', 18)]:
            b = bands[(s, v, m)].dropna()
            for part in [b[b.index < ab.COVID_START], b[b.index > ab.COVID_END]]:
                x = part.index.to_timestamp() + pd.Timedelta(days=sh)
                ax.errorbar(x, part['coef'], yerr=1.96 * part['se'], fmt='none', ecolor=ecol, elinewidth=0.9, capsize=2)
                ax.plot(x, part['coef'], marker=mk, ms=3, color=col, lw=0.8,
                        label={'dd': 'DD', 'sdid': 'SDID'}[m] if part.index[0].year == 2015 else None)
            pre_end, post_start = b[b.index < ab.COVID_START].iloc[-1], b[b.index > ab.COVID_END].iloc[0]
            ax.plot([ab.Q('2019Q4').to_timestamp(), ab.Q('2022Q1').to_timestamp()], [pre_end['coef'], post_start['coef']],
                    ls=':', color='#555555', lw=0.8)
        ax.axhline(0, color='#bbbbbb', lw=0.9)
        ex.mark_policy(ax, label=False, color='#1f4e79')
        ex.time_axis(ax, ticks=('2015Q1', '2019Q4', '2023Q4', '2025Q3'))
        ax.set_title(f"{TITLES[s]} --- {'Wages' if v == 'wage' else 'Employment'}", fontsize=10)
        if j == 0:
            ax.set_ylabel('Effect (%)')
        ax.legend(fontsize=7, loc='upper left', ncol=2)
plt.tight_layout()
plt.savefig(FIG / 'replica_fig2_dube_style.png', bbox_inches='tight')
plt.show()
''')
code(r'''
fig, ax = plt.subplots(figsize=(10, 12))
ax.imshow(mpimg.imread(ORIG / 'dube_fig2.png'))
ax.axis('off')
ax.set_title('Dube (2026), Figure 2 (original)', fontsize=11)
plt.show()
''')
md("E1")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = ROOT / "notebooks" / "04_paper_exhibits.ipynb"
nbf.write(nb, out)
print("wrote", out, len(cells), "cells")
