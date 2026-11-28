"""Builds notebooks/01_descriptives.ipynb for the AB 1228 replication (Dube 2026)."""
import sys
from pathlib import Path
import nbformat as nbf

sys.path.insert(0, str(Path(__file__).parent))
from nb_text import TEXT      # markdown cells, keyed by name

ROOT = Path(r"C:\Users\siddh\MQE materials\_data\projects\econ430-ab1228-replication")
cells = []


def md(key):
    cells.append(nbf.v4.new_markdown_cell(TEXT[key].strip()))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip()))


# ============================================================== Part A: the paper
md("title")
md("A1")
md("A2")
md("A3")
md("A4")
md("A5")
md("A6")

# ============================================================== Part B: setup and build
md("B0")
code(r'''
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import rcParams          # for ease of resizing plots

from scipy import stats
import statsmodels.api as sm

%matplotlib inline
rcParams['figure.figsize'] = (7, 4.5)
rcParams['figure.dpi'] = 110
pd.set_option('display.width', 140)
pd.set_option('display.max_columns', 30)

ROOT = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent
RAW = ROOT / 'data' / 'raw'
FIG = ROOT / 'outputs' / 'figures'

# California and Dube's 20 federal-$7.25 control states (Section 2.2), keyed by state FIPS code
STATES = {'06': 'CA', '01': 'AL', '13': 'GA', '19': 'IA', '16': 'ID', '18': 'IN', '20': 'KS',
          '21': 'KY', '22': 'LA', '28': 'MS', '37': 'NC', '38': 'ND', '33': 'NH', '40': 'OK',
          '42': 'PA', '45': 'SC', '47': 'TN', '48': 'TX', '49': 'UT', '55': 'WI', '56': 'WY'}
CONTROLS = [s for s in STATES.values() if s != 'CA']

Q = lambda s: pd.Period(s, freq='Q')     # quarter helper, e.g. Q('2023Q4')
COVID_START, COVID_END = Q('2020Q1'), Q('2021Q4')    # dropped from all of Dube's regressions
QCEW_END, QWI_END = Q('2025Q3'), Q('2024Q4')         # last quarter in Dube's QCEW and QWI samples
BASE = Q('2023Q4')                                   # Dube's omitted base quarter
''')

md("B1")
code(r'''
# Raw QCEW extract: one row per state x quarter x industry, private ownership (own_code 5)
qcew_raw = pd.read_csv(RAW / 'qcew' / 'qcew_state_private_2015_2025.csv',
                       dtype={'area_fips': str, 'own_code': str, 'industry_code': str,
                              'agglvl_code': str, 'size_code': str})
print('shape:', qcew_raw.shape)
print('states/areas:', qcew_raw['area_fips'].nunique(), '| quarters:', qcew_raw.groupby(['year', 'qtr']).ngroups)
print(qcew_raw.groupby(['industry_code', 'agglvl_code']).size().rename('rows'))
qcew_raw.head()
''')
code(r'''
# Raw QWI extracts: all workers (sex 0, education E0), private ownership (A05), not seasonally adjusted
qwi_raw = pd.concat([
    pd.read_csv(RAW / 'qwi' / 'qwi_state_722513_722511.csv', dtype={'geography': str, 'industry': str}),
    pd.read_csv(RAW / 'qwi' / 'qwi_state_sectors.csv', dtype={'geography': str, 'industry': str}),
], ignore_index=True)
print('shape:', qwi_raw.shape)
print('years:', qwi_raw['year'].min(), 'to', qwi_raw['year'].max())
print(qwi_raw.groupby('industry').size().rename('rows'))
qwi_raw.head()
''')

md("B2")
code(r'''
# Annual July-1 population: 2010-2019 from the 2010-2020 intercensal file, 2020-2025 from Vintage 2025.
# alldata6 has six mutually exclusive race groups, so summing races and single-year ages gives the total.
pop10 = pd.read_csv(RAW / 'census_pop' / 'sc-est2020int-alldata6.csv', encoding='latin-1')
pop10 = pop10[(pop10['SEX'] == 0) & (pop10['ORIGIN'] == 0)]
pop10 = pop10.groupby('STATE')[[f'POPESTIMATE{y}' for y in range(2010, 2020)]].sum()

pop20 = pd.read_csv(RAW / 'census_pop' / 'NST-EST2025-ALLDATA.csv', encoding='latin-1')
pop20 = pop20[pop20['SUMLEV'] == 40].set_index('STATE')[[f'POPESTIMATE{y}' for y in range(2020, 2026)]]

pop_annual = pop10.join(pop20, how='inner')
pop_annual.columns = [int(c[-4:]) for c in pop_annual.columns]
pop_annual.index = [STATES.get(f'{s:02d}') for s in pop_annual.index]
pop_annual = pop_annual.loc[list(STATES.values())]
(pop_annual[[2015, 2019, 2020, 2023, 2025]] / 1e6).round(2).head(6)
''')
code(r'''
# The splice: the 2019 -> 2020 change crosses from one Census base to the other.
# Compare it with each state's typical annual log growth in the years around it.
g = np.log(pop_annual).diff(axis=1)
splice = pd.DataFrame({'growth 2019->20 (%)': 100 * g[2020],
                       'avg growth 2016-19 (%)': 100 * g[[2016, 2017, 2018, 2019]].mean(axis=1),
                       'avg growth 2021-23 (%)': 100 * g[[2021, 2022, 2023]].mean(axis=1)})
splice.round(2).T
''')
code(r'''
# Quarterly population: linear in logs between July-1 anchors (start of Q3), as in Dube Section 2.1.
# After the last anchor (2025Q3) we extrapolate with the 2024-25 growth rate.
quarters = pd.period_range('2015Q1', '2025Q4', freq='Q')
t = quarters.year * 4 + (quarters.quarter - 1)           # running quarter index
anchor = np.array(pop_annual.columns) * 4 + 2           # Q3 of each year

rows = []
for st, p in pop_annual.iterrows():
    logp = np.log(p.values.astype(float))
    lp = np.interp(t, anchor, logp)
    slope = (logp[-1] - logp[-2]) / 4
    lp = np.where(t > anchor[-1], logp[-1] + slope * (t - anchor[-1]), lp)
    rows.append(pd.DataFrame({'state': st, 'yq': quarters, 'pop': np.exp(lp)}))
pop_q = pd.concat(rows, ignore_index=True)

# The interpolation must hit the annual figure exactly in each Q3
chk = pop_q[pop_q['yq'].dt.quarter == 3].assign(year=lambda d: d['yq'].dt.year)
chk = chk.merge(pop_annual.stack().rename('annual').reset_index().rename(columns={'level_0': 'state', 'level_1': 'year'}),
                on=['state', 'year'])
assert np.allclose(chk['pop'], chk['annual'])
pop_q.head()
''')

md("B3")
code(r'''
q = qcew_raw.copy()
q['state'] = q['area_fips'].str[:2].map(STATES)
q = q[q['state'].notna()].copy()                       # CA + 20 controls
q['yq'] = pd.PeriodIndex.from_fields(year=q['year'], quarter=q['qtr'], freq='Q')

# Suppressed cells (disclosure code N) are published as zeros; turn them into missing values
q['suppressed'] = q['disclosure_code'].eq('N')
q['emp'] = q[['month1_emplvl', 'month2_emplvl', 'month3_emplvl']].mean(axis=1).where(~q['suppressed'])
q['wages'] = q['total_qtrly_wages'].astype(float).where(~q['suppressed'])

# Check our weekly wage formula against BLS's own avg_wkly_wage for fast food (BLS rounds to the dollar)
ff = q[q['industry_code'] == '722513']
gap = (ff['wages'] / ff['emp'] / 13 - ff['avg_wkly_wage']).abs()
print('max |our weekly wage - BLS avg_wkly_wage|, fast food: $%.2f' % gap.max())

wide = q.set_index(['state', 'yq', 'industry_code'])[['emp', 'wages']].unstack('industry_code')
wide.columns = [f'{v}_{i}' for v, i in wide.columns]
wide = wide.reset_index()
wide.head(3)
''')
code(r'''
# Analysis variables (Dube Section 2.3): fast food, full-service, the low-wage composite, all non-fast-food private
qc = wide[['state', 'yq']].copy()
qc['ff_emp'], qc['ff_wages'] = wide['emp_722513'], wide['wages_722513']
qc['fs_emp'], qc['fs_wages'] = wide['emp_722511'], wide['wages_722511']

# Low-wage non-FF composite = (NAICS 72 - 722513) + supersector 1021 + NAICS 56
qc['lw_emp'] = wide['emp_72'] - wide['emp_722513'] + wide['emp_1021'] + wide['emp_56']
qc['lw_wages'] = wide['wages_72'] - wide['wages_722513'] + wide['wages_1021'] + wide['wages_56']

# All non-FF private = NAICS 10 (private) - 722513
qc['nonff_emp'] = wide['emp_10'] - wide['emp_722513']
qc['nonff_wages'] = wide['wages_10'] - wide['wages_722513']

for grp in ['ff', 'fs', 'lw', 'nonff']:
    qc[f'{grp}_wage'] = qc[f'{grp}_wages'] / qc[f'{grp}_emp'] / 13     # average weekly wage

qc = qc.merge(pop_q, on=['state', 'yq'], how='left', validate='one_to_one')
qc['ff_rate'] = 1000 * qc['ff_emp'] / qc['pop']                      # fast-food jobs per 1,000 residents
qc['fs_rate'] = 1000 * qc['fs_emp'] / qc['pop']
qc['covid'] = qc['yq'].between(COVID_START, COVID_END)
qc['in_sample'] = (qc['yq'] <= QCEW_END)
qc['ca'] = qc['state'].eq('CA')
print(qc.shape)
qc.head()
''')

md("B4")
code(r'''
w = qwi_raw.copy()
w['state'] = w['geography'].str.zfill(2).map(STATES)
w = w[w['state'].notna() & (w['year'] >= 2015)].copy()
w['yq'] = pd.PeriodIndex.from_fields(year=w['year'], quarter=w['quarter'], freq='Q')

# QWI status flags (LEHD label_flags): 1 = OK; 6, 7, 10, 12 = derived/aggregated; 9 = fuzzed but released;
# -2, -1 = no data / cannot compute; 5, 11 = suppressed. Only the last two groups make a value unusable.
BAD = [-2, -1, 5, 11]
for v in ['Emp', 'EarnBeg', 'Sep']:
    w[v] = w[v].where(~w['s' + v].isin(BAD))

ww = w.set_index(['state', 'yq', 'industry'])[['Emp', 'EarnBeg', 'Sep']].unstack('industry')
ww.columns = [f'{v}_{i}' for v, i in ww.columns]
ww = ww.reset_index()

def earn_total(i):           # beginning-of-quarter payroll implied by EarnBeg x Emp
    return ww[f'EarnBeg_{i}'] * ww[f'Emp_{i}']

qw = ww[['state', 'yq']].copy()
for grp, i in [('ff', '722513'), ('fs', '722511')]:
    qw[f'q_{grp}_emp'], qw[f'q_{grp}_earn'], qw[f'q_{grp}_sep'] = ww[f'Emp_{i}'], ww[f'EarnBeg_{i}'], ww[f'Sep_{i}']

# Composites: low-wage = (72 - 722513) + 22 + 42 + 44-45 + 48-49 + 56;  all non-FF = 00 - 722513
LW = ['22', '42', '44-45', '48-49', '56']
qw['q_lw_emp'] = ww['Emp_72'] - ww['Emp_722513'] + ww[[f'Emp_{i}' for i in LW]].sum(axis=1, min_count=len(LW))
qw['q_lw_earn'] = (earn_total('72') - earn_total('722513') + sum(earn_total(i) for i in LW)) / qw['q_lw_emp']
qw['q_lw_sep'] = ww['Sep_72'] - ww['Sep_722513'] + ww[[f'Sep_{i}' for i in LW]].sum(axis=1, min_count=len(LW))
qw['q_nonff_emp'] = ww['Emp_00'] - ww['Emp_722513']
qw['q_nonff_earn'] = (earn_total('00') - earn_total('722513')) / qw['q_nonff_emp']
qw['q_nonff_sep'] = ww['Sep_00'] - ww['Sep_722513']

for grp in ['ff', 'fs', 'lw', 'nonff']:
    qw[f'q_{grp}_seprate'] = qw[f'q_{grp}_sep'] / qw[f'q_{grp}_emp']     # separations per beginning-of-quarter job

qw = qw.merge(pop_q, on=['state', 'yq'], how='left', validate='one_to_one')
qw['q_ff_rate'] = 1000 * qw['q_ff_emp'] / qw['pop']
qw['covid'] = qw['yq'].between(COVID_START, COVID_END)
qw['in_sample'] = qw['yq'] <= QWI_END
qw['ca'] = qw['state'].eq('CA')
print(qw.shape, '| last quarter in file:', qw['yq'].max())
qw.head()
''')

# ============================================================== Section 1: data checks
md("C0")
code(r'''
# Shape, keys and balance in Dube's windows
qcs = qc[qc['in_sample']]
qws = qw[qw['in_sample']]
for name, d, nq in [('QCEW', qcs, len(pd.period_range('2015Q1', QCEW_END, freq='Q'))),
                    ('QWI', qws, len(pd.period_range('2015Q1', QWI_END, freq='Q')))]:
    print(f'{name}: {d.shape[0]} rows = {d["state"].nunique()} states x {d["yq"].nunique()} quarters '
          f'({d["yq"].min()} to {d["yq"].max()}); duplicates on key: {d.duplicated(["state", "yq"]).sum()}')
    assert d.duplicated(['state', 'yq']).sum() == 0
    assert len(d) == 21 * nq
''')
code(r'''
# Missing values in the analysis variables, inside Dube's sample windows
QC_VARS = ['ff_emp', 'ff_wage', 'ff_rate', 'fs_emp', 'fs_wage', 'lw_emp', 'lw_wage', 'nonff_emp', 'nonff_wage', 'pop']
QW_VARS = ['q_ff_emp', 'q_ff_earn', 'q_ff_sep', 'q_ff_seprate', 'q_fs_emp', 'q_fs_earn', 'q_fs_sep',
           'q_lw_emp', 'q_lw_earn', 'q_nonff_emp', 'q_nonff_earn']
miss = pd.concat([qcs[QC_VARS].isnull().sum(), qws[QW_VARS].isnull().sum()]).rename('missing cells')
print(miss[miss > 0] if (miss > 0).any() else 'no missing values')
miss.to_frame().T
''')
code(r'''
# Where do the QCEW gaps come from? Every suppressed cell (disclosure code N) among our 21 states
sup = q[q['suppressed']][['state', 'yq', 'industry_code', 'disclosure_code']]
print('suppressed QCEW cells, 21 states, 2015Q1-2025Q4:', len(sup))
sup
''')
code(r'''
# QWI status flags for the cells we use (2015Q1-2024Q4), by industry
flags = w[w['yq'] <= QWI_END].melt(id_vars=['industry'], value_vars=['sEmp', 'sEarnBeg', 'sSep'],
                                    var_name='variable', value_name='flag')
pd.crosstab([flags['variable'], flags['industry']], flags['flag'])
''')
code(r'''
# Logical consistency
c = qcs.merge(wide, on=['state', 'yq']).dropna(subset=['emp_72'])     # skip the suppressed NAICS 72 cells
cw = qws.merge(ww, on=['state', 'yq'])
checks = {
    'QCEW: all employment and wages > 0':        (qcs[QC_VARS].dropna() > 0).all().all(),
    'QCEW: 722513 + 722511 < NAICS 72':          ((c['emp_722513'] + c['emp_722511']) < c['emp_72']).all(),
    'QCEW: NAICS 72 < all private (10)':         (c['emp_72'] < c['emp_10']).all(),
    'QCEW: FF wage < all-private wage':          (qcs['ff_wage'] < qcs['nonff_wage']).all(),
    'QWI: 722513 + 722511 < NAICS 72':           ((cw['Emp_722513'] + cw['Emp_722511']) < cw['Emp_72']).all(),
    'QWI: NAICS 72 < all private (00)':          (cw['Emp_72'] < cw['Emp_00']).all(),
    'QWI: FF separation rate in (0, 1)':         qws['q_ff_seprate'].between(0, 1).all(),
    'population > 0':                            (pop_q['pop'] > 0).all(),
}
print(pd.Series(checks))
assert all(checks.values())
''')
md("C1")

# ============================================================== Section 2: univariate
md("D0")
code(r'''
# Pooled state-quarter sample used in Dube's regressions: 21 states, his window, COVID quarters dropped
est_qc = qcs[~qcs['covid']].copy()
est_qw = qws[~qws['covid']].copy()
both = est_qc.merge(est_qw, on=['state', 'yq', 'pop', 'covid', 'ca'], suffixes=('', '_qwi'))
both['log_qcew_qwi_ff'] = np.log(both['ff_emp'] / both['q_ff_emp'])   # QCEW / QWI fast-food headcount gap

UNI = {'ff_rate': 'QCEW FF jobs per 1,000', 'ff_wage': 'QCEW FF weekly wage ($)',
       'fs_wage': 'QCEW full-service weekly wage ($)', 'lw_wage': 'QCEW low-wage composite weekly wage ($)',
       'nonff_wage': 'QCEW all non-FF weekly wage ($)', 'q_ff_rate': 'QWI FF jobs per 1,000',
       'q_ff_earn': 'QWI FF monthly earnings ($)', 'q_ff_seprate': 'QWI FF separation rate',
       'log_qcew_qwi_ff': 'log(QCEW / QWI) FF employment'}
uni = both[['state', 'yq'] + list(UNI)].copy()

desc = uni[list(UNI)].describe()
desc.loc['skew'] = uni[list(UNI)].apply(stats.skew, nan_policy='omit')
desc.loc['kurtosis'] = uni[list(UNI)].apply(stats.kurtosis, nan_policy='omit')
print('pooled sample:', len(uni), 'state-quarters (QWI window, COVID quarters dropped)')
desc.round(3)
''')
code(r'''
# The same summary for California alone, before (2015Q1-2023Q4) and after (2024Q2-2024Q4) AB 1228
ca = uni[uni['state'] == 'CA']
pd.DataFrame({'CA pre (mean)': ca[ca['yq'] <= BASE][list(UNI)].mean(),
              'CA post (mean)': ca[ca['yq'] >= Q('2024Q2')][list(UNI)].mean(),
              'controls pre (mean)': uni[(uni['state'] != 'CA') & (uni['yq'] <= BASE)][list(UNI)].mean(),
              'controls post (mean)': uni[(uni['state'] != 'CA') & (uni['yq'] >= Q('2024Q2'))][list(UNI)].mean()}).round(3)
''')
md("D1")
code(r'''
fig1, ax1 = plt.subplots(3, 3, figsize=(12, 9))
for a, (c, lab) in zip(ax1.flat, UNI.items()):
    sns.histplot(uni[c], kde=True, ax=a)
    a.axvline(uni.loc[uni['state'] == 'CA', c].mean(), color='C3', ls='--', lw=1.2)   # CA mean
    a.set_title(lab, fontsize=9)
    a.set_xlabel('')
plt.suptitle('Pooled distributions (dashed red line = California mean)', y=1.0)
plt.tight_layout()
''')
code(r'''
# Same variables in logs (the outcomes in Dube's regressions are logs)
LOGV = ['ff_rate', 'ff_wage', 'fs_wage', 'lw_wage', 'q_ff_rate', 'q_ff_earn', 'q_ff_seprate']
fig2, ax2 = plt.subplots(2, 4, figsize=(14, 6))
for a, c in zip(ax2.flat, LOGV):
    sns.histplot(np.log(uni[c]), kde=True, ax=a)
    a.set_title(f'log {UNI[c]}', fontsize=8)
    a.set_xlabel('')
ax2.flat[-1].axis('off')
plt.tight_layout()
''')
md("D2")
code(r'''
fig3, ax3 = plt.subplots(3, 3, figsize=(12, 9))
for a, (c, lab) in zip(ax3.flat, UNI.items()):
    sm.qqplot(uni[c].dropna(), line='s', ax=a)
    a.set_title(lab, fontsize=9)
plt.tight_layout()
''')
code(r'''
# Within-state demeaned logs: the variation a state fixed-effects model actually uses
logs = np.log(uni[LOGV]).assign(log_qcew_qwi_ff=uni['log_qcew_qwi_ff'])
demeaned = logs - logs.groupby(uni['state']).transform('mean')

fig4, ax4 = plt.subplots(2, 4, figsize=(14, 6))
for a, c in zip(ax4.flat, demeaned.columns):
    sm.qqplot(demeaned[c].dropna(), line='s', ax=a)
    a.set_title(f'{c} (log, demeaned)', fontsize=8)
plt.tight_layout()
''')
code(r'''
# Jarque-Bera: raw levels, and within-state demeaned logs
def jb_pair(x):
    return list(stats.jarque_bera(x.dropna()))

jb = pd.DataFrame({c: jb_pair(uni[c]) + (jb_pair(demeaned[c]) if c in demeaned else [np.nan, np.nan])
                   for c in UNI}, index=['JB (raw)', 'p (raw)', 'JB (log, demeaned)', 'p (log, demeaned)']).T
jb.round(3)
''')
md("D3")
code(r'''
# Boxplots by state; California in red
order = ['CA'] + sorted(CONTROLS)
pal = {s: ('C3' if s == 'CA' else 'C0') for s in order}
fig5, ax5 = plt.subplots(3, 1, figsize=(12, 10))
for a, c in zip(ax5, ['ff_rate', 'ff_wage', 'q_ff_seprate']):
    sns.boxplot(data=uni, x='state', y=c, order=order, hue='state', palette=pal, legend=False, ax=a)
    a.set_title(UNI[c])
    a.set_xlabel('')
plt.tight_layout()
''')
code(r'''
# 1.5 x IQR outliers, pooled vs within state (log, demeaned)
def iqr_flags(d):
    q1, q3 = d.quantile(0.25), d.quantile(0.75)
    return (d > q3 + 1.5 * (q3 - q1)) | (d < q1 - 1.5 * (q3 - q1))

out_raw = iqr_flags(uni[list(UNI)])
out_dm = iqr_flags(demeaned)
pd.DataFrame({'pooled outliers': out_raw.sum(), 'within-state outliers (log)': out_dm.sum()}).fillna('-')
''')
code(r'''
# Which states and quarters do the within-state outliers come from?
flagged = out_dm.join(uni[['state', 'yq']])
flagged = flagged[out_dm.any(axis=1)]
print('states with the most flagged quarters:')
print(flagged.groupby('state').size().sort_values(ascending=False).head(8))
print('\nquarters with a flag, by year:')
print(flagged['yq'].dt.year.value_counts().sort_index())
''')
md("D4")

# ============================================================== Section 3: CA vs controls over time
md("E0")
code(r'''
def control_mean(d, col):
    """Population-weighted average across the 20 control states, by quarter."""
    c = d[d['state'] != 'CA'].dropna(subset=[col])
    return c.groupby('yq').apply(lambda g: np.average(g[col], weights=g['pop']))

def plot_ca_vs_controls(d, col, ax, title, label=None):
    s_ca = d[d['state'] == 'CA'].set_index('yq')[col]
    s_ct = control_mean(d, col)
    for s, style, lab in [(s_ca, dict(color='C3'), 'California'),
                          (s_ct, dict(color='C0', ls='--'), 'Controls (pop-weighted)')]:
        pre, post = s[s.index < COVID_START], s[s.index > COVID_END]
        ax.plot(pre.index.to_timestamp(), pre.values, **style, label=lab)
        ax.plot(post.index.to_timestamp(), post.values, **style)
        ax.plot([pre.index[-1].to_timestamp(), post.index[0].to_timestamp()],
                [pre.values[-1], post.values[0]], color=style['color'], ls=':', lw=0.8)
    ax.axvline(Q('2024Q2').to_timestamp(), color='k', ls=':', lw=1)
    ax.set_title(title)
    ax.legend(fontsize=8)

fig6, ax6 = plt.subplots(figsize=(10, 4.5))
plot_ca_vs_controls(qcs, 'ff_rate', ax6, 'Figure 1 replica: fast-food jobs per 1,000 residents (QCEW, not seasonally adjusted)')
plt.tight_layout()
plt.savefig(FIG / 'fig1_replica_ff_rate.png', bbox_inches='tight')
''')
code(r'''
# Levels Dube describes in the text of Section 3.1 and reads off Figure 1
lvl = pd.DataFrame({'California': qcs[qcs['ca']].set_index('yq')['ff_rate'],
                    'Controls': control_mean(qcs, 'ff_rate')})
lvl.loc[[Q('2015Q1'), Q('2015Q4'), Q('2019Q4'), Q('2022Q1'), Q('2023Q4'), Q('2025Q3')]].round(2)
''')
code(r'''
fig7, ax7 = plt.subplots(2, 2, figsize=(13, 8))
qcs_l = qcs.assign(log_ff_wage=np.log(qcs['ff_wage']), log_fs_wage=np.log(qcs['fs_wage']))
qws_l = qws.assign(log_q_ff_earn=np.log(qws['q_ff_earn']))
plot_ca_vs_controls(qcs_l, 'log_ff_wage', ax7[0, 0], 'log fast-food weekly wage (QCEW)')
plot_ca_vs_controls(qcs_l, 'log_fs_wage', ax7[0, 1], 'log full-service weekly wage (QCEW)')
plot_ca_vs_controls(qws_l, 'log_q_ff_earn', ax7[1, 0], 'log fast-food monthly earnings, EarnBeg (QWI)')
plot_ca_vs_controls(qws, 'q_ff_seprate', ax7[1, 1], 'fast-food quarterly separation rate (QWI)')
plt.tight_layout()
''')
md("E1")

# ============================================================== Section 4: seasonality
md("F0")
code(r'''
def seasonal_factors(s):
    """Dube's method: 2x4 centered moving average on 2015Q1-2019Q4, average deviation by quarter, sum to zero."""
    pre = s[(s.index >= Q('2015Q1')) & (s.index <= Q('2019Q4'))]
    trend = (0.5 * pre.shift(2) + pre.shift(1) + pre + pre.shift(-1) + 0.5 * pre.shift(-2)) / 4
    dev = pre - trend
    f = dev.groupby(dev.index.quarter).mean()
    return f - f.mean()

def seasonally_adjust(d, col):
    """Subtract each state's own seasonal factors from the full series of col (a log outcome)."""
    out = []
    for st, g in d.groupby('state'):
        s = g.set_index('yq')[col]
        f = seasonal_factors(s)
        out.append(pd.Series(s.values - f.loc[s.index.quarter].values, index=g.index))
    return pd.concat(out).reindex(d.index)

# Seasonal factors of log FF employment per capita, in log points, by state
qc['log_ff_rate'] = np.log(qc['ff_rate'])
sf = pd.DataFrame({st: 100 * seasonal_factors(g.set_index('yq')['log_ff_rate'])
                   for st, g in qc.groupby('state')}).T
sf.columns = ['Q1', 'Q2', 'Q3', 'Q4']
sf['amplitude (max-min)'] = sf.max(axis=1) - sf.min(axis=1)
sf.sort_values('amplitude (max-min)').round(2)
''')
code(r'''
qc['log_ff_rate_sa'] = seasonally_adjust(qc, 'log_ff_rate')
qc['ff_rate_sa'] = np.exp(qc['log_ff_rate_sa'])
qcs = qc[qc['in_sample']]

fig8, ax8 = plt.subplots(figsize=(10, 4.5))
plot_ca_vs_controls(qcs, 'ff_rate_sa', ax8, 'Figure 3 replica (without the SDID line): seasonally adjusted FF jobs per 1,000')
plt.tight_layout()
plt.savefig(FIG / 'fig3_replica_ff_rate_sa.png', bbox_inches='tight')
''')
md("F1")

# ============================================================== Section 5: QCEW vs QWI
md("G0")
code(r'''
# Dube Section 2.1: correlation of log per-capita fast-food employment across the two sources,
# CA + 20 controls, 2015Q1-2024Q4. He does not say whether COVID quarters are in; we show both.
m = qc.merge(qw, on=['state', 'yq', 'pop', 'covid', 'ca'])
m = m[m['yq'] <= QWI_END].sort_values(['state', 'yq']).copy()
m['lq'], m['lw'] = np.log(m['ff_emp'] / m['pop']), np.log(m['q_ff_emp'] / m['pop'])
m['dq'] = m.groupby('state')['lq'].diff(4)                 # 4-quarter log changes, on the full series
m['dw'] = m.groupby('state')['lw'].diff(4)
m['touches_covid'] = m['covid'] | m.groupby('state')['covid'].shift(4, fill_value=False)

def corr_set(drop_covid):
    lev = m[~m['covid']] if drop_covid else m
    chg = m[~m['touches_covid']] if drop_covid else m
    dm = lev[['lq', 'lw']] - lev.groupby('state')[['lq', 'lw']].transform('mean')
    return pd.Series({'raw': lev['lq'].corr(lev['lw']),
                      'state-demeaned': dm['lq'].corr(dm['lw']),
                      '4-quarter log change': chg['dq'].corr(chg['dw'])})

corr_tab = pd.DataFrame({'Dube reports': [0.99, 0.87, 0.83],
                         'ours, all quarters': corr_set(False),
                         'ours, COVID quarters dropped': corr_set(True)}, index=corr_set(False).index)
corr_tab.round(3)
''')
code(r'''
# The QCEW/QWI headcount gap in fast food: CA vs controls over time (log points x 100)
m['gap'] = 100 * np.log(m['ff_emp'] / m['q_ff_emp'])
fig9, ax9 = plt.subplots(figsize=(10, 4))
plot_ca_vs_controls(m.assign(gap=m['gap']), 'gap', ax9, '100 x log(QCEW / QWI) fast-food employment')
plt.tight_layout()

pre = m[(m['yq'] <= BASE) & ~m['covid']]
print('mean gap, 2015Q1-2023Q4 excl. COVID: CA %.2f, controls (unweighted) %.2f log points'
      % (pre.loc[pre['ca'], 'gap'].mean(), pre.loc[~pre['ca'], 'gap'].mean()))
''')
code(r'''
# Dube Appendix B: a DD on log(QCEW emp / QWI emp), post (2024Q2-2024Q4) minus 2023Q4, seasonally adjusted.
# He reports -0.98 log points for fast food and +0.06 for non-fast-food private employment.
def raw_dd(d, col, post_end=QWI_END):
    """CA change minus population-weighted control change in a seasonally adjusted series, x100."""
    d = d[~d['covid'] & (d['yq'] <= post_end)].copy()
    d['y_sa'] = seasonally_adjust(d, col)
    post = d[d['yq'].between(Q('2024Q2'), post_end)].groupby('state')['y_sa'].mean()
    chg = post - d[d['yq'] == BASE].set_index('state')['y_sa']
    wts = d.groupby('state')['pop'].mean()
    ctrl = chg.drop('CA')
    return 100 * (chg['CA'] - np.average(ctrl, weights=wts[ctrl.index]))

m['lr_ff'] = np.log(m['ff_emp'] / m['q_ff_emp'])
m['lr_nonff'] = np.log(m['nonff_emp'] / m['q_nonff_emp'])
ratio_dd = pd.DataFrame({'Dube App. B': [-0.98, 0.06],
                         'ours': [raw_dd(m, 'lr_ff'), raw_dd(m, 'lr_nonff')]},
                        index=['fast food', 'all non-FF private'])
ratio_dd.round(2)
''')
code(r'''
# Dube Appendix B: CA pre-period separation rate (~0.28) and the double-counting model's predicted gap
ca_sep = qw[qw['ca']].set_index('yq')['q_ff_seprate']
windows = {'2015Q1-2019Q4': ('2015Q1', '2019Q4'), '2022Q1-2023Q4': ('2022Q1', '2023Q4'),
           '2023Q1-2023Q4': ('2023Q1', '2023Q4'), '2015Q1-2023Q4 excl. COVID': ('2015Q1', '2023Q4')}
sep_tab = pd.Series({k: ca_sep[(ca_sep.index >= Q(a)) & (ca_sep.index <= Q(b))
                               & ~ca_sep.index.to_series().between(COVID_START, COVID_END).values].mean()
                     for k, (a, b) in windows.items()}, name='CA FF separation rate')
print(sep_tab.round(3).to_string())
s0 = sep_tab['2022Q1-2023Q4']
print('\nmodel-implied baseline QCEW/QWI gap, 0.156 x s (2022-23): %.1f log points' % (100 * 0.156 * s0))

# CA-minus-controls gap in the seasonally adjusted log separation rate, x100.
# In levels CA is far BELOW the controls. Dube's "10-15 log points above" (Section 4.2, Figure A1) refers to
# event-study coefficients, i.e. the gap measured relative to its 2023Q4 value, so we show both.
lsr = qw[qw['in_sample'] & ~qw['covid']].copy()
lsr['lsr'] = np.log(lsr['q_ff_seprate'])
lsr['lsr_sa'] = seasonally_adjust(lsr, 'lsr')
gap_sep = 100 * (lsr[lsr['ca']].set_index('yq')['lsr_sa'] - control_mean(lsr, 'lsr_sa'))
rel_sep = gap_sep - gap_sep[BASE]                     # event-study style, base 2023Q4
period = np.select([gap_sep.index <= Q('2019Q4'), gap_sep.index < BASE, gap_sep.index == BASE],
                   ['2015-2019', '2022Q1-2023Q3', '2023Q4 (base)'], 'post (2024)')
pd.DataFrame({'level gap (CA - controls)': gap_sep, 'relative to 2023Q4': rel_sep}).groupby(period, sort=False).mean().round(1)
''')
md("G1")

# ============================================================== Section 6: raw DD preview
md("H0")
code(r'''
def dd_table(d, outcomes, post_end, comps):
    """CA minus population-weighted control change in seasonally adjusted log outcomes, x100.
    Panel A: post mean (2024Q2..post_end) minus 2023Q4.  Panel B: post mean minus 2022Q1-2023Q3 mean.
    outcomes maps a name to a column template such as '{g}_wage'; comps maps a spec name to the
    comparison-sector prefix (None = plain DD)."""
    d = d[(d['yq'] <= post_end) & ~d['covid']].copy()
    wts = d.groupby('state')['pop'].mean()                          # fixed population weights
    post = d['yq'].between(Q('2024Q2'), post_end)
    preB = d['yq'].between(Q('2022Q1'), Q('2023Q3'))
    base = d['yq'] == BASE
    rows = {}
    for spec, comp in comps.items():
        for out, tmpl in outcomes.items():
            y = np.log(d[tmpl.format(g='ff')])
            if comp is None and out == 'emp':
                y = y - np.log(d['pop'])                      # DD: employment-to-population
            elif comp is not None:
                y = y - np.log(d[tmpl.format(g=comp)])        # DDD: log gap to the comparison sector
            d['y'] = y
            d['y_sa'] = seasonally_adjust(d, 'y')
            post_m = d[post].groupby('state')['y_sa'].mean()
            A = post_m - d[base].set_index('state')['y_sa']
            B = post_m - d[preB].groupby('state')['y_sa'].mean()
            for panel, chg in [('A', A), ('B', B)]:
                ctrl = chg.drop('CA').dropna()
                rows[(panel, spec, out)] = 100 * (chg['CA'] - np.average(ctrl, weights=wts[ctrl.index]))
    t = pd.Series(rows).unstack()
    t['OWE'] = t['emp'] / t['wage']
    return t
''')
code(r'''
# QCEW: outcomes are log weekly wage and log employment-to-population (DD) or log differences (DDD)
qc_comps = {'1 Fast food (DD)': None, '2 vs Full-service': 'fs', '3 vs Low-wage non-FF': 'lw', '4 vs All non-FF private': 'nonff'}
ours_qc = dd_table(qc, {'wage': '{g}_wage', 'emp': '{g}_emp'}, QCEW_END, qc_comps)

dube_t1 = pd.DataFrame({
    'wage': [7.50, 7.61, 7.55, 7.61, 6.75, 7.19, 6.00, 4.70],
    'emp': [-1.39, -0.38, -1.50, -2.19, -1.28, 0.28, -0.44, -1.02],
    'OWE': [-0.19, -0.05, -0.20, -0.29, -0.19, 0.04, -0.07, -0.22]}, index=ours_qc.index)
cmp_qc = pd.concat({'ours': ours_qc[['wage', 'emp', 'OWE']], 'Dube Table 1': dube_t1}, axis=1)
cmp_qc[('diff', 'wage')] = cmp_qc[('ours', 'wage')] - cmp_qc[('Dube Table 1', 'wage')]
cmp_qc[('diff', 'emp')] = cmp_qc[('ours', 'emp')] - cmp_qc[('Dube Table 1', 'emp')]
cmp_qc.round(2)
''')
code(r'''
# Discrepancy check for row A4 (DDD vs all non-FF, wage): California's all-private average wage jumps
# in Q4 and Q1 (bonuses and stock vesting), so a single Q4 base quarter is fragile
ca_nonff = qc[qc['ca']].set_index('yq')['nonff_wage']
pd.DataFrame({'CA all non-FF weekly wage ($)': ca_nonff,
              'year-on-year log change (x100)': 100 * np.log(ca_nonff).diff(4)}).loc[Q('2022Q1'):QCEW_END].round(1).T
''')
code(r'''
# QWI: log EarnBeg, log Emp/pop, log separation rate; post window 2024Q2-2024Q4
qw_out = {'wage': 'q_{g}_earn', 'emp': 'q_{g}_emp', 'sep': 'q_{g}_seprate'}
qw_comps = {'1 Main (DD)': None, '2 vs Full-service': 'fs', '3 vs Low-wage non-FF': 'lw', '4 vs All non-FF private': 'nonff'}
ours_qw = dd_table(qw, qw_out, QWI_END, qw_comps)

dube_t2 = pd.DataFrame({
    'wage': [7.62, 7.00, 8.77, 7.67, 6.44, 6.91, 5.77, 5.99],
    'emp': [-0.34, 0.25, -0.30, -0.54, -0.62, 0.59, 0.31, 0.14],
    'sep': [-12.74, -13.08, -15.37, -18.84, -22.49, -19.80, -22.47, -25.12],
    'OWE': [-0.04, 0.04, -0.03, -0.07, -0.10, 0.09, 0.05, 0.02]}, index=ours_qw.index)
cmp_qw = pd.concat({'ours': ours_qw[['wage', 'emp', 'sep', 'OWE']], 'Dube Table 2': dube_t2}, axis=1)
for v in ['wage', 'emp', 'sep']:
    cmp_qw[('diff', v)] = cmp_qw[('ours', v)] - cmp_qw[('Dube Table 2', v)]
cmp_qw.round(2)
''')
md("H1")

# ============================================================== Section 7: firm size (CA)
md("I0")
code(r'''
fs_raw = pd.read_csv(RAW / 'qwi' / 'qwi_ca_firmsize_722513_722511.csv', dtype={'industry': str})
fs_raw = fs_raw[(fs_raw['year'] >= 2015)].copy()
fs_raw['yq'] = pd.PeriodIndex.from_fields(year=fs_raw['year'], quarter=fs_raw['quarter'], freq='Q')
BINS = {0: 'all', 1: '0-19', 2: '20-49', 3: '50-249', 4: '250-499', 5: '500+'}
fs_raw['bin'] = fs_raw['firmsize'].map(BINS)
ffs = fs_raw[fs_raw['industry'] == '722513'].copy()
for v in ['Emp', 'EarnBeg', 'Sep']:
    ffs[v] = ffs[v].where(~ffs['s' + v].isin(BAD))
print('quarters:', ffs['yq'].min(), 'to', ffs['yq'].max())

# Do the five size bins add up to the all-sizes total?
tot = ffs[ffs['firmsize'] == 0].set_index('yq')['Emp']
parts = ffs[ffs['firmsize'] > 0].groupby('yq')['Emp'].sum()
print('max |sum of bins / total - 1|: %.4f' % (parts / tot - 1).abs().max())
# ... and does the all-sizes total match the file used for the main panel?
main = qw[qw['ca']].set_index('yq')['q_ff_emp']
print('max |firm-size file total / main file - 1|: %.4f' % (tot / main - 1).dropna().abs().max())
''')
code(r'''
# California fast food by firm size: employment share in 2023Q4, and raw pre/post changes (no control group)
piv = ffs[ffs['firmsize'] > 0].pivot(index='yq', columns='bin', values=['Emp', 'EarnBeg', 'Sep'])
post_q = piv.index.to_series().between(Q('2024Q2'), QWI_END)
size = pd.DataFrame({
    'Emp 2023Q4': piv.loc[BASE, 'Emp'],
    'share of FF jobs 2023Q4 (%)': 100 * piv.loc[BASE, 'Emp'] / piv.loc[BASE, 'Emp'].sum(),
    'EarnBeg 2023Q4 ($/month)': piv.loc[BASE, 'EarnBeg'],
    'raw change log EarnBeg, post - 2023Q4 (x100)': 100 * (np.log(piv.loc[post_q, 'EarnBeg']).mean() - np.log(piv.loc[BASE, 'EarnBeg'])),
    'sep rate 2023Q4': piv.loc[BASE, 'Sep'] / piv.loc[BASE, 'Emp'],
})
size.loc[['0-19', '20-49', '50-249', '250-499', '500+']].round(3)
''')
code(r'''
# Year-on-year log change in EarnBeg by bin: compares each quarter with the same quarter a year earlier,
# which removes seasonality without a control group
yoy = 100 * np.log(piv['EarnBeg']).diff(4)
fig10, ax10 = plt.subplots(figsize=(10, 4.5))
for b in ['0-19', '20-49', '50-249', '250-499', '500+']:
    s = yoy[b][yoy.index >= Q('2022Q1')]
    ax10.plot(s.index.to_timestamp(), s.values, marker='o', label=b)
ax10.axvline(Q('2024Q2').to_timestamp(), color='k', ls=':', lw=1)
ax10.set_title('California fast food: year-on-year % change in EarnBeg, by firm size (QWI)')
ax10.legend(title='firm size', fontsize=8)
plt.tight_layout()
''')
md("I1")

# ============================================================== Section 8: summary table
md("J0")
code(r'''
lw_by_year = qc[qc['ca']].groupby(qc['yq'].dt.year)[['lw_emp', 'lw_wage']].mean()
summary = pd.DataFrame([
    ['CA FF jobs per 1,000, 2015', 'about 12', f"{lvl.loc[lvl.index.year == 2015, 'California'].mean():.2f}"],
    ['Control FF jobs per 1,000, 2015', 'about 14', f"{lvl.loc[lvl.index.year == 2015, 'Controls'].mean():.2f}"],
    ['CA low-wage composite employment', 'about 5.4 million (year not stated)',
     f"{lw_by_year.loc[2023, 'lw_emp'] / 1e6:.2f} m (2023), {lw_by_year.loc[2024, 'lw_emp'] / 1e6:.2f} m (2024)"],
    ['CA low-wage composite weekly wage', '$1,195 (year not stated)',
     f"${lw_by_year.loc[2023, 'lw_wage']:,.0f} (2023), ${lw_by_year.loc[2024, 'lw_wage']:,.0f} (2024)"],
    ['Suppressed FF cells, 21 states (QCEW / QWI)', 'none / none',
     f"{int(q[(q['industry_code'] == '722513') & q['suppressed']].shape[0])} / "
     f"{int(w[(w['industry'] == '722513') & (w['yq'] <= QWI_END)]['sEmp'].isin(BAD).sum())}"],
    ['corr. log FF emp/pop, QCEW vs QWI (raw / demeaned / 4q change)', '0.99 / 0.87 / 0.83',
     ' / '.join(f'{x:.2f}' for x in corr_tab['ours, all quarters'])],
    ['CA FF separation rate before AB 1228', 'about 0.28 (baseline 0.25-0.30)',
     f"{sep_tab['2022Q1-2023Q4']:.3f} (2022-23), {sep_tab['2015Q1-2019Q4']:.3f} (2015-19)"],
    ['DD on log(QCEW/QWI) employment, FF / non-FF', '-0.98 / +0.06',
     f"{ratio_dd.loc['fast food', 'ours']:+.2f} / {ratio_dd.loc['all non-FF private', 'ours']:+.2f}"],
    ['CA - controls, log separation rate before 2023Q4, relative to 2023Q4', '+10 to +15 log points',
     f'{rel_sep[rel_sep.index < BASE].quantile(0.25):.1f} to {rel_sep[rel_sep.index < BASE].quantile(0.75):.1f} (IQR); '
     f'level gap {gap_sep[gap_sep.index < BASE].mean():.0f}'],
    ['Seasonality of CA FF employment', 'much more dampened than controls',
     f"CA amplitude {sf.loc['CA', 'amplitude (max-min)']:.1f} vs control median {sf.drop('CA')['amplitude (max-min)'].median():.1f} log pts"],
    ['Smallest CA FF firm-size bin', '250-499', size['Emp 2023Q4'].idxmin()],
    ['Raw DD, QCEW wage / emp (Table 1, A)', '+7.50 / -1.39', f"{ours_qc.iloc[0]['wage']:+.2f} / {ours_qc.iloc[0]['emp']:+.2f}"],
    ['Raw DD, QWI wage / emp / sep (Table 2, A)', '+7.62 / -0.34 / -12.74',
     f"{ours_qw.iloc[0]['wage']:+.2f} / {ours_qw.iloc[0]['emp']:+.2f} / {ours_qw.iloc[0]['sep']:+.2f}"],
], columns=['quantity', 'Dube (2026)', 'ours'])
summary
''')
md("J1")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = ROOT / "notebooks" / "01_descriptives.ipynb"
nbf.write(nb, out)
print("wrote", out, len(cells), "cells")

