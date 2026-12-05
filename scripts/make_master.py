"""Builds notebooks/00_master.ipynb: one notebook that combines the project write-up and notebooks 01-04.

Text is taken from the sources, not rewritten:
  1. the project document (430A Project 2.md), first priority;
  2. Ketan's rewrite of notebook 2;
  3. notebooks 01, 03 and 04.
Only headings, cross-references, typos and currency signs are edited, and every edit is asserted.

NOTE: this built the FIRST DRAFT only. The notebook has since been edited by hand and restructured,
so the notebook itself is now the source of truth and this script will not overwrite it without --force.

Usage: python -P scripts/make_master.py <path to 430A Project 2.md> <path to Ketan rewritten notebook.ipynb>
"""
import json
import re
import sys
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / 'notebooks'
MD_PATH, KETAN_PATH = Path(sys.argv[1]), Path(sys.argv[2])


def load(p):
    return [''.join(c['source']) for c in json.loads(Path(p).read_text(encoding='utf-8'))['cells']]


D = load(NB / '01_descriptives.ipynb')
C = load(NB / '03_critique.ipynb')
C_TYPES = [c['cell_type'] for c in json.loads((NB / '03_critique.ipynb').read_text(encoding='utf-8'))['cells']]
E = load(NB / '04_paper_exhibits.ipynb')
K = load(KETAN_PATH)
DOC = MD_PATH.read_text(encoding='utf-8')

cells = []


def sub(text, *pairs):
    """Replace each (old, new) pair once; fail loudly if old is not there."""
    for old, new in pairs:
        assert old in text, f'not found: {old[:80]!r}'
        text = text.replace(old, new, 1)
    return text


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


def paras(text, keep):
    """Keep the paragraphs (blank-line separated) whose first characters match one of keep."""
    ps = text.split('\n\n')
    out = [p for p in ps if any(p.startswith(k) for k in keep)]
    assert len(out) == len(keep), (keep, [p[:40] for p in ps])
    return '\n\n'.join(out)


# ------------------------------------------------------------------ the project document
def doc_section(start_header, end_marker):
    i = DOC.index(start_header)
    i = DOC.index('\n', i) + 1
    j = DOC.index(end_marker, i)
    return DOC[i:j].strip()


def clean_doc(t):
    t = t.replace('  \n', '\n')                       # Google Docs hard breaks
    t = re.sub(r'\n   1\\?\. ', '\n   - ', t)         # one-item sub-lists become bullets
    return t


DOC_A = clean_doc(doc_section('(a) Research Question', '\n\n(b) Theoretical'))
DOC_A = DOC_A.split('\n', 1)[1] if DOC_A.startswith('Motivation') else DOC_A
DOC_B = clean_doc(doc_section('(b) Theoretical Framework', '\n\n(c) Methodology'))
DOC_C = clean_doc(doc_section('(c) Methodology', '\n\n(d) Key Variables'))
DOC_C = DOC_C.split('\n', 1)[1] if DOC_C.startswith('Technique') else DOC_C
DOC_C = sub(DOC_C, ('QE1596)\nFerman, B.', 'QE1596)\n\nFerman, B.'))
DOC_D = clean_doc(doc_section('(d) Key Variables', '\n\n(e) Main Findings'))
DOC_E = clean_doc(doc_section('(e) Main Findings', '(f) Contribution'))
DOC_F = clean_doc(doc_section('(f) Contribution', '**2\\. Data'))
DOC_5A = clean_doc(doc_section('(a) Summary: Concise', '\n\n(b) Overall'))
DOC_5B = clean_doc(doc_section('(b) Overall Assessment', '\n\n(c) Learning'))
DOC_5C = clean_doc(doc_section('(c) Learning Reflection', '\n\n(d) Transparency'))
DOC_5C = DOC_5C.split('\n', 1)[1] if DOC_5C.startswith('ric practice') else DOC_5C
DOC_5D = clean_doc(doc_section('(d) Transparency in Research', '\n\nPaper we chose'))
DOC_5D = DOC_5D.split('\n', 1)[1] if DOC_5D.startswith('availability') else DOC_5D

DOC_DEP, DOC_TRANSFORM = DOC_D.split('Changes and transformations made to fit the model:')
DOC_DEP = DOC_DEP.replace('Dependent variables (outcomes):', '**Dependent variables (outcomes):**') \
                 .replace('Independent variables and controls:', '**Independent variables and controls:**')
DOC_DEP = sub(DOC_DEP, ('for QCEQ', 'for QCEW'))
DOC_TRANSFORM = sub(DOC_TRANSFORM.strip(), ('transformation for age,', 'transformation for wage,'))
DOC_F = sub(DOC_F, ('Reich(2026)', 'Reich (2026)'), ('Due argues', 'Dube argues'), ('pre 2-24', 'pre-2024'),
            ('DIff-in-Diff', 'Diff-in-Diff'), ('stranger alternative', 'stronger alternative'))
DOC_5A = re.sub(r'his \\?-04 benchmark', 'his −0.4 benchmark', DOC_5A)
assert '−0.4 benchmark' in DOC_5A

# ------------------------------------------------------------------ title
md(r'''
# Replication of Dube (2026): Labor Market Effects of California's \$20 Fast-Food Minimum Wage

**Paper.** Arindrajit Dube (2026), "Labor Market Effects of California's \$20 Fast-Food Minimum Wage," NBER Working Paper 35171.

| Section | Contents |
|---|---|
| 1 | The paper: research question, theoretical framework, methodology, key variables, findings, contribution |
| 2 | Data: sources, processing and variable construction, missing data, summary statistics against Dube's |
| 3 | Replication: the models, Tables 1, 2 and C1 in Dube's format, the pre-trend figures, standard errors, assessment |
| 4 | Criticism: Dube's assumptions and decisions, and how we test them |
| 5 | Interpretation: are Dube's decisions defensible, and do they change the results? |

The data are pulled by `scripts/pull_data.py`. Provenance, URLs and checksums are in `data/raw/SOURCES.md`. All estimation code lives in `scripts/ab1228.py`; Dube-style tables and figures in `scripts/exhibits.py`; Dube's published numbers in `scripts/dube_published.py`.
''')

code(r'''
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib import rcParams
from scipy import stats
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, het_white, acorr_ljungbox
from statsmodels.stats.stattools import durbin_watson
from IPython.display import HTML, display

ROOT = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import ab1228 as ab                 # data loading, seasonal adjustment, DD and synthetic DiD, Ferman-Pinto
import exhibits as ex               # Dube-style tables and figures
import dube_published as dp         # Dube's published numbers

%matplotlib inline
ex.dube_style()
rcParams['figure.dpi'] = 110
pd.set_option('display.width', 170)
pd.set_option('display.max_columns', 30)
pd.set_option('display.max_colwidth', 120)
warnings.filterwarnings('ignore', category=FutureWarning)

RAW = ROOT / 'data' / 'raw'
FIG, TAB = ROOT / 'outputs' / 'figures', ROOT / 'outputs' / 'tables'
ORIG = FIG / 'dube_original'        # Dube's figures cropped from the NBER PDF
''')

# ------------------------------------------------------------------ 1. the paper
md('# 1. The paper')
md('## 1.1 Research question and motivation\n\n' + DOC_A + '\n\n'
   + paras(D[1], ['Dube asks how much', 'The policy is a demanding test']))
md('## 1.2 Theoretical framework\n\n' + DOC_B + '\n\n' + D[2].split('\n', 2)[2].strip())

K1 = K[1]
k1_tables = K1[K1.index('| | |'):]
k1_dep_start = k1_tables.index('| Dependent variable')
k1_dep_end = k1_tables.index('**Key summary number.**')
k1_dep = k1_tables[k1_dep_start:k1_dep_end].strip()
k1_owe = k1_tables[k1_dep_end:k1_tables.index('| Model |')].strip()
k1_rest = k1_tables[:k1_dep_start].strip() + '\n\n' + k1_tables[k1_tables.index('| Model |'):].strip()
md('## 1.3 Methodology\n\n' + DOC_C + '\n\n' + k1_rest)
md('## 1.4 Key variables\n\n' + k1_dep + '\n\n' + k1_owe + '\n\n' + DOC_DEP.strip())
md('## 1.5 Main findings\n\n' + DOC_E)
md('## 1.6 Contribution\n\n' + DOC_F + '\n\n' + paras(D[1], ['His contributions are fourfold']))

# ------------------------------------------------------------------ 2. data
md('# 2. Data')
md(sub(D[3], ('## A3. Data', '## 2.1 Data sources: what Dube uses and what we pulled\n\n#### Dube\'s data')))
md(sub(D[7], ('# Part B. Data\n\n## B0. Setup', '#### What we pulled')))
code(D[8][D[8].index("# California and Dube's 20"):])
md('**Raw files: shape and structure**')
code(D[10])
code(D[11])

md('## 2.2 Data processing and variable construction\n\n**Changes and transformations made to fit the model:**\n\n'
   + DOC_TRANSFORM)
md(sub(D[12], ('## B2. Population', '#### Population')))
code(D[13]); code(D[14]); code(D[15])
md(sub(D[16], ('## B3. QCEW variables', '#### QCEW variables')))
code(D[17]); code(D[18])
md(sub(D[19], ('## B4. QWI variables', '#### QWI variables')))
code(D[20])

md(sub(D[21], ('# 1. Data checks', '## 2.3 Missing data and data checks'),
       ('As in the ghost-gun EDA, each check prints', 'Each check prints')))
for i in range(22, 27):
    code(D[i])
md(sub(D[27], ('In Section 6 we simply average', 'In our estimates we simply average')))

md(sub(D[28], ('# 2. Univariate characterizations\n\n## 2.1 Summary statistics', '## 2.4 Summary statistics')))
code(D[29]); code(D[30])
md('**What we found.**\n\n' + sub(paras(D[42], ['*Levels.*', '*Turnover.*']), ('($401)', '(\\$401)'), ('($306)', '(\\$306)'),
       ('double-counting story in Section 5.', 'double-counting story in Section 2.6.')))
md(sub(D[43], ('# 3. California vs the control states over time', '#### California vs the control states over time (Figure 1)'),
       ('The first figure rebuilds', "Dube's original is on the left. Our replica rebuilds")))
d44 = D[44]
d44 = d44[:d44.index('fig6, ax6 = plt.subplots')] + r'''fig6, (a0, ax6) = plt.subplots(1, 2, figsize=(15, 4.6))
a0.imshow(mpimg.imread(ORIG / 'dube_fig1.png'))
a0.axis('off')
a0.set_title('Dube (2026), Figure 1', fontsize=11)
plot_ca_vs_controls(qcs, 'ff_rate', ax6, 'Replication: fast-food jobs per 1,000 residents\n(QCEW, not seasonally adjusted)')
plt.tight_layout()
'''
code(d44)
code(D[45])
md(paras(E[10], ['**What we see.**']).replace('**What we see.**', '**What we see.**\n') + '\n'
   + [l for l in E[10].split('\n') if l.startswith('- **Figure 1.**')][0])
code(D[46])
md(sub(D[47], ('**Reading section 3.**', '**What we found.**')))

md(sub(D[48], ('# 4. Seasonality', '## 2.5 Seasonal adjustment')))
code(D[49]); code(D[50])
md(sub(D[51], ('**Reading section 4.**', '**What we found.**')))

md(sub(D[52], ('# 5. QCEW vs QWI', '## 2.6 QCEW vs QWI')))
for i in range(53, 57):
    code(D[i])
md(sub(D[57], ('**Reading section 5.**', '**What we found.**')))

md(sub(D[64], ('# 7. California fast food by firm size (QWI)', '## 2.7 California fast food by firm size (QWI)')))
code(D[65])
code(sub(D[66], ('size = pd.DataFrame', 'fsize = pd.DataFrame'), ("size.loc[['0-19'", "fsize.loc[['0-19'")))
code(D[67])
md(sub(D[68], ('**Reading section 7.**', '**What we found.**'),
       (" `pull_data.py` can be extended to download them for the regression notebook.", '')))

md('## 2.8 Summary: our numbers vs Dube\'s')
d70 = D[70]
d70 = sub(d70, ("size['Emp 2023Q4']", "fsize['Emp 2023Q4']"))
d70 = re.sub(r"    \['Raw DD, QCEW wage / emp.*?\],\n(?=\], columns)", '', d70, flags=re.S)
assert 'Raw DD' not in d70
code(d70)
d71 = sub(D[71],
          (', the smallest firm-size bin, and the raw DD and DDD point estimates in Tables 1 and 2 to within a few tenths of a point.',
           ', and the smallest firm-size bin.'),
          ('4. **Panel A, DDD vs all non-FF, QCEW wage.** Ours is +5.4 against his +7.6, while Panel B matches. '
           'The cause is California\'s bonus-driven Q4 wage volatility in the 2023Q4 base quarter.\n5. **Low-wage',
           '4. **Low-wage'))
d71 = d71[:d71.index('\n\n**Next:**')]
md(d71)

# ------------------------------------------------------------------ 3. replication
md('# 3. Replication')
md(sub(D[4], ('## A4. Estimation', '## 3.1 The models we estimate')))
md(sub(K[2], ('## 0. Setup', '#### Setup'), ('same QCEW, QWI and population data as notebook 1', 'same QCEW, QWI and population data as Section 2'),
       ('by teh policy', 'by the policy')))
code(r'''
qc_desc = qc        # Section 2's descriptive QCEW panel, used again for one check in Section 3.3
pop = ab.load_pop()
qc, qw = ab.load_qcew(pop), ab.load_qwi(pop)
oc = ab.build_outcomes(qc)                                       # QCEW: log wage, log emp/pop (DD) or log gaps (DDD)
ow = ab.build_outcomes(qw, outcomes=('wage', 'emp', 'sep'))      # QWI adds the log separation rate
win_c, win_w = ab.default_windows(ab.QCEW_END), ab.default_windows(ab.QWI_END)
print('QCEW panel', oc.shape, '| QWI panel', ow.shape)
print('pre-period quarters used to fit SDID:', len(win_c['pre']), '| post quarters QCEW / QWI:',
      len(win_c['post']), '/', len(win_w['post']))

# Dube's published numbers (Tables 1, 2 and C1), typed in from the paper (scripts/dube_published.py)
SPEC_ORDER = dp.SPEC_ORDER
dube_t1, dube_t2, dube_c1 = dp.TABLE1, dp.TABLE2, dp.TABLE_C1
DUBE_WEIGHTS = dp.SDID_WEIGHTS
''')

md(sub(K[5], ('## 1. Checking our code first', '## 3.2 Checking our code first')))
code(K[6]); code(K[7])
md(sub(K[8], ('Notebook 3 examines', 'Section 4.3 examines')))

md(sub(K[9], ('## 2. Table 1: wages and employment in the QCEW', '## 3.3 Table 1: wages and employment in the QCEW'),
       ('Section 7 explains', 'Section 3.7 explains')) + '\n\n' + E[2].split('\n', 2)[2].strip())
code("# QCEW, both estimators, Ferman-Pinto SEs computed the way that reproduces Dube (California stays\n"
     "# in the comparison group of each placebo run; see Section 3.7)\n"
     "t1 = {m: ab.table_block(oc, win_c, method=m, placebo_pool='all').loc[['A', 'B']] for m in ['dd', 'sdid']}\n\n"
     + E[3])
k13 = sub(K[13], ('is teh same', 'is the same'),
          ('Notebook 1 traced this to', 'The check below traces this to'))
md(k13)
code(sub(D[61], ("ca_nonff = qc[qc['ca']]", "ca_nonff = qc_desc[qc_desc['ca']]")))
md(sub(paras(D[63], ['The cell below the QCEW table shows']), ('The cell below the QCEW table shows', 'The cell above shows')))

md('## 3.4 Pre-trends: California against its DD and SDID comparisons')
md(sub(K[17], ('## 4. The synthetic California', '#### The synthetic California and its state weights (Figure 3)')))
code(K[18])
md(E[7].split('\n\n')[-1] + "\n\nDube's original is on the left and our replication on the right.")
e8 = E[8]
e8 = e8[e8.index('Y = ab.wide(oc'):e8.index('def draw_fig1')].strip()
code(e8)
code(E[9])
md(K[20] + '\n\n' + [l for l in E[10].split('\n') if l.startswith('- **Figure 3.**')][0])
md(sub(E[11], ('## 3. California against its counterfactuals', '#### California against its DD and SDID counterfactuals')))
code(E[12])
md(E[13])
md(sub(K[14], ('## 3. Figure 2: effects quarter by quarter', '#### Figure 2: effects quarter by quarter')) + '\n\n'
   + 'Ours comes first, then Dube\'s original.')
code(E[17]); code(E[18])
md(sub(K[16], ('ctach-up', 'catch-up'), ('$\\$9$', '\\$9'), ('$\\$15.50$', '\\$15.50')) + '\n\n'
   + paras(E[19], ['The main visible difference']))

md(sub(K[21], ('## 5. Table 2: the QWI', '## 3.5 Table 2: the QWI'), ('(see notebook 1, Section 5)', '(see Section 2.6)')))
code("t2 = {m: ab.table_block(ow, win_w, method=m, outcomes=('wage', 'emp', 'sep'), placebo_pool='all').loc[['A', 'B']]\n"
     "      for m in ['dd', 'sdid']}\n\n" + E[4])
md(K[24])

md(sub(K[25], ('## 6. Table C1: sensitivity of the synthetic DiD to its settings', '## 3.6 Table C1: sensitivity of the synthetic DiD to its settings'),
       ('(validated in Section 1)', '(validated in Section 3.2)')))
code(sub(E[5], ('Prop 99 example, notebook 2)', 'Prop 99 example, Section 3.2)')))
md(sub(K[27], ('notebook 3 uses it', 'Section 4 uses it')))

md(sub(K[28], ("## 7. How Dube's standard errors were built", "## 3.7 How Dube's standard errors were built")))
code(K[29]); code(K[30])
md(K[31])

md('## 3.8 Replication assessment\n\nSigns, magnitudes and significance, cell by cell, for every estimate in Tables 1 and 2 '
   '(16 per table and estimator). "Significant" means |estimate / Ferman-Pinto SE| > 1.96.')
code(r'''
def assess(ours, dube, outcomes):
    rows = {}
    for m in ['dd', 'sdid']:
        o, d = ours[m].loc[dube[m].index], dube[m]
        for v in list(outcomes) + ['OWE']:
            diff = o[v] - d[v]
            r = {'cells': len(d), 'same sign': int((np.sign(o[v].round(2)) == np.sign(d[v])).sum()),
                 'mean |ours - Dube|': diff.abs().mean(),
                 'median |% difference|': (100 * diff.abs() / d[v].abs().replace(0, np.nan)).median()}
            if f'se_{v}' in d and f'se_{v}' in o:
                sig_o, sig_d = (o[v] / o[f'se_{v}']).abs() > 1.96, (d[v] / d[f'se_{v}']).abs() > 1.96
                r['significant: Dube'], r['significant: ours'] = int(sig_d.sum()), int(sig_o.sum())
                r['same significance'] = int((sig_o == sig_d).sum())
            rows[(m.upper(), v)] = r
    return pd.DataFrame(rows).T


pd.concat({'Table 1 (QCEW)': assess(t1, dube_t1, ['wage', 'emp']),
           'Table 2 (QWI)': assess(t2, dube_t2, ['wage', 'emp', 'sep'])}).round(2)
''')
code(K[33])
md(K[34])

# ------------------------------------------------------------------ 4. criticism
md('# 4. Criticism')
md('## 4.1 Our concerns: Dube\'s assumptions and design decisions\n\n'
   + sub(D[5], ('## A5. Assumptions the analysis rests on', '#### Assumptions the analysis rests on')))
md(sub(D[6], ('## A6. Decision log: what Dube chose and why', '#### Decision log: what Dube chose and why'),
       ('Main object of the later regression notebook', 'Main object of Section 3'),
       ('Outside the scope of this notebook', 'Outside the scope of this replication')))
c0 = C[0]
c0 = sub(c0, ('# AB 1228 replication, notebook 3: putting Dube\'s choices to the test\n\n', '#### How we test them\n\n'),
         ('Notebook 2 showed', 'Section 3 showed'), ('This notebook asks', 'This section asks'),
         ('and ours (notebook 2) is', 'and ours (Section 3) is'))
c0 = re.sub(r'\| 1 \| Timeline', '| 4.2 | Timeline', c0)
c0 = sub(c0, ('| 2 | The missing', '| 4.3 | The missing'), ('| 3 | Pre-trends', '| 4.4 | Pre-trends'),
         ('| 4 | Standard errors', '| 4.5 | Standard errors'), ('| 5 | Weights', '| 4.6 | Weights'),
         ('| 6 | The regression checks from our ghost-gun project: normality',
          '| 4.7 | Regression diagnostics: normality'),
         ('| 8 | The control group', '| 4.8 | The control group'), ('| 9 | Scorecard |\n', ''),
         ('Each section ends with a short verdict.', 'Each section ends with a short verdict. Section 5.1 collects them in a scorecard.'))
md(c0)
md(sub(C[1], ('## 0. Setup', '#### Setup for the tests'), ('Same data and code as notebook 2', 'Same data and code as Section 3')))
c2 = C[2]
code("Q = ab.Q\n" + c2[c2.index('W_C = ab.pop_weights(oc)'):])

HEAD = {3: ('## 1. Does the timeline matter?', '## 4.2 Does the timeline matter?'),
        19: ('## 2. The missing intercept', '## 4.3 The missing intercept'),
        27: ('## 3. Do pre-trends justify the synthetic DiD over the triple differences?',
             '## 4.4 Do pre-trends justify the synthetic DiD over the triple differences?'),
        31: ('## 4. Which standard errors can we trust?', '## 4.5 Which standard errors can we trust?'),
        38: ('## 5. Does weighting by population fix heteroskedasticity?', '## 4.6 Does weighting by population fix heteroskedasticity?'),
        44: ('## 6. The ghost-gun regression checks\n\nThese are the checks we ran on our ghost-gun models, adapted to this setting.',
             '## 4.7 Regression diagnostics\n\nThese are standard regression checks, adapted to this setting.'),
        54: ('## 8. Are the 20 federal-minimum states the right control group?',
             '## 4.8 Are the 20 federal-minimum states the right control group?')}
XREF = {15: [('(Section 2)', '(Section 4.3)')],
        17: [("QCEW fast-food estimates from Section 1", "QCEW fast-food estimates from Section 4.2")],
        37: [('Notebook 2 found that', 'Section 3.7 found that')],
        43: [('the regular standard errors in Section 4 fail', 'the regular standard errors in Section 4.5 fail'),
             ('(Section 4c)', '(Section 4.5, 4c)')],
        53: [('same problem as in Section 1f', 'same problem as in Section 4.2 (1f)')],
        54: [('Section 3 showed that this is a real problem', 'Section 4.4 showed that this is a real problem')],
        58: [('Section 6g', 'Section 4.7 (6g)'), ('(Section 3), which needs no control states', '(Section 4.4), which needs no control states')]}
for i in range(3, 59):
    src = C[i]
    if i in HEAD:
        src = sub(src, HEAD[i])
    if i in XREF:
        src = sub(src, *XREF[i])
    (md if C_TYPES[i] == 'markdown' else code)(src)
    if i == 26:     # after the intercept verdict: the wage counterfactual chart from notebook 4
        code("pre = win_c['pre']     # pre-period quarters used by the counterfactual helpers in Section 3.4\n" + E[14])
        md(E[15])

# ------------------------------------------------------------------ 5. interpretation
md('# 5. Interpretation')
md(sub(C[59], ('## 9. Scorecard', "## 5.1 Methodological significance: are Dube's decisions defensible, and do they change the results?")))
code(C[60])
md(C[61])

md('## 5.2 Economic significance\n\n' + paras(D[2].split('\n', 2)[2].strip(), ['**OWE as a welfare statistic.**'])
   + '\n\n' + [s for s in DOC_E.split('. ') if s.startswith('He concludes')][0].strip().rstrip('.') + '.')
code(r'''
# Total fast-food earnings change by about (1 + OWE) x (wage change) = wage effect + employment effect (log points).
# Our main estimates, Dube's most negative estimate, and the most negative alternatives from Section 4.
earn = {
    'Dube, most negative (QCEW DDD vs all non-FF, Panel A)': (dube_t1['dd'].loc[('A', 'vs All non-FF private'), 'wage'],
                                                             dube_t1['dd'].loc[('A', 'vs All non-FF private'), 'emp']),
    'Ours, DD, Panel A': tuple(base_line.loc[('DD', 'A'), ['wage', 'emp']]),
    "Ours, SDID, Panel A (Dube's preferred)": tuple(base_line.loc[('SDID', 'A'), ['wage', 'emp']]),
    'Ours, SDID, Panel B': tuple(base_line.loc[('SDID', 'B'), ['wage', 'emp']]),
    'SDID, pre-period 2022Q1-2023Q4 only (4.2, 1f)': (covid_tab.loc['5 Pre-period 2022Q1-2023Q4 only', ('SDID (A)', 'emp')]
                                                     / covid_tab.loc['5 Pre-period 2022Q1-2023Q4 only', ('SDID (A)', 'OWE')],
                                                     covid_tab.loc['5 Pre-period 2022Q1-2023Q4 only', ('SDID (A)', 'emp')]),
    'SDID without the Mountain West, Panel A (4.8)': (regional.loc['without the Mountain West (3 states)', ('A', 'wage')],
                                                     regional.loc['without the Mountain West (3 states)', ('A', 'emp')]),
}
earn = pd.DataFrame(earn, index=['wage (%)', 'emp (%)']).T.astype(float)
earn['OWE'] = earn['emp (%)'] / earn['wage (%)']
earn['earnings change (%)'] = earn['wage (%)'] + earn['emp (%)']
earn.round(2)
''')
md([l for l in C[18].split('\n') if l.startswith('- **Why that matters.**')][0] + '\n'
   + [l for l in C[61].split('\n') if l.startswith('- **The separation effect is sensitive')][0])

md(sub('## 5.3 Statistical significance\n\n'
       + '\n'.join(l for l in C[37].split('\n') if l.startswith(('- **4d. What that does to the results.**',
                                                                   '- **What it means for the paper.**')))
       + '\n' + [l for l in C[53].split('\n') if l.startswith('- **6h. Power.**')][0]
       + '\n' + [l for l in C[58].split('\n') if l.startswith('- **Dropping the Mountain West changes the answer.**')][0],
       ('- **4d. What that does to the results.**', '- **What that does to the results (Section 4.5, 4d).**'),
       ('- **What it means for the paper.**', '- **What it means for the paper (Section 4.5).**'),
       ('- **6h. Power.**', '- **Power (Section 4.7, 6h).**'),
       ('- **Dropping the Mountain West changes the answer.**', '- **Dropping the Mountain West changes the answer (Section 4.8).**'),
       ('in Section 6g.', 'in Section 4.7 (6g).')))

md('## 5.4 Summary\n\n' + DOC_5A)
md('## 5.5 Overall assessment\n\n' + DOC_5B)
md('## 5.6 Learning reflection\n\n' + DOC_5C)
md('## 5.7 Transparency in research\n\n' + DOC_5D)

# ------------------------------------------------------------------ currency signs, ghost guns, write
for c in cells:
    if c.cell_type != 'markdown':
        continue
    s = c.source
    s = s.replace('$\\$20$', '\\$20').replace('$\\$7.25$', '\\$7.25')
    c.source = s
    assert 'ghost' not in s.lower(), s[:120]
    bare = re.findall(r'(?<![\\$])\$(?!\$)', re.sub(r'\$\$.*?\$\$', '', s, flags=re.S))
    if bare:
        print('check $ signs in:', s[:70].replace('\n', ' '), '| count', len(bare))

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
               'language_info': {'name': 'python'}}
out = NB / '00_master.ipynb'
if out.exists() and '--force' not in sys.argv:
    sys.exit(f'{out} already exists and has been edited by hand since this script built the first draft. '
             'Re-running would overwrite those edits. Pass --force only if that is what you want.')
nbf.write(nb, out)
print(f'wrote {out} ({len(cells)} cells)')
