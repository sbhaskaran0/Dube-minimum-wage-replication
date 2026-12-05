"""Tables and figures in the style of Dube (2026), for side-by-side comparison with the paper.

- latex_compare_table / html_compare_table: Dube's Table 1/2 layout with a "Dube (2026)" and a
  "Replication" row for every specification (FP SEs in brackets, OWE SEs in parentheses).
- latex_c1_table / html_c1_table: Table C1 with Dube's and our columns side by side.
- dube_style, time_axis, plot_gapped, mark_policy: matplotlib helpers that mimic his figures.
- crop_paper_figure: render one of his figures from the PDF to a PNG for comparison.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import rcParams

COLORS = {'ca': '#c8382a', 'ctrl': '#4a6cc8', 'sdid': '#2e7d32', 'sdid_int': '#8e44ad',
          'dd': '#22398f', 'sdid_es': '#d5452f', 'dd_cf': '#4a6cc8'}
COVID_START, COVID_END = pd.Period('2020Q1', 'Q'), pd.Period('2021Q4', 'Q')
POLICY = pd.Period('2024Q2', 'Q')


# ============================================================== number formatting
def _est(x, d=2):
    return '' if pd.isna(x) else f'{x:+.{d}f}'


def _tex_est(x, d=2):
    s = _est(x, d)
    return f'${s}$' if s else ''


def _br(x, d=2, kind='['):
    if pd.isna(x):
        return ''
    o, c = ('[', ']') if kind == '[' else ('(', ')')
    return f'{o}{x:.{d}f}{c}'


# ============================================================== Tables 1 and 2
def _blocks(ours, dube, outcomes):
    """Yield (panel, spec, source, estimate cells, SE cells) in Dube's row order."""
    for panel in ['A', 'B']:
        for spec in dube['dd'].loc[panel].index:
            for source, src in [('Dube (2026)', dube), ('Replication', ours)]:
                est, se = [], []
                for m in ['dd', 'sdid']:
                    r = src[m].loc[(panel, spec)]
                    for v in outcomes:
                        est.append(r[v])
                        se.append(r.get(f'se_{v}', np.nan))
                    est.append(r['OWE'])
                    se.append(('owe', r.get('se_OWE', np.nan)))
                yield panel, spec, source, est, se


def _tex_quotes(t):
    """Straight double quotes -> LaTeX ``quotes''."""
    import re
    return re.sub(r'"([^"]*)"', lambda m: '``' + m.group(1) + "''", t)


def latex_compare_table(ours, dube, outcomes, labels, panel_titles, caption, label, notes,
                        size='\\footnotesize', colsep='4pt'):
    """LaTeX (booktabs + threeparttable) version of Dube's Table 1/2 with a replication row under each of his."""
    notes = _tex_quotes(notes)
    heads = {'wage': 'Wage (\\%)', 'emp': 'Emp (\\%)', 'sep': 'Sep (\\%)'}
    k = len(outcomes) + 1
    ncol = 2 + 2 * k
    L = ['\\begin{table}[!htbp]', '\\centering', f'\\caption{{{caption}}}', f'\\label{{{label}}}',
         size, f'\\setlength{{\\tabcolsep}}{{{colsep}}}', '\\begin{threeparttable}',
         f'\\begin{{tabular}}{{ll*{{{2 * k}}}{{c}}}}', '\\toprule',
         f' & & \\multicolumn{{{k}}}{{c}}{{DD, DDD}} & \\multicolumn{{{k}}}{{c}}{{Synthetic DD, DDD}} \\\\',
         f'\\cmidrule(lr){{3-{2 + k}}}\\cmidrule(lr){{{3 + k}-{ncol}}}',
         ' & & ' + ' & '.join([heads[v] for v in outcomes] + ['OWE']) * 1 + ' & '
         + ' & '.join([heads[v] for v in outcomes] + ['OWE']) + ' \\\\', '\\midrule']
    last_panel, last_spec = None, None
    for panel, spec, source, est, se in _blocks(ours, dube, outcomes):
        if panel != last_panel:
            if last_panel is not None:
                L.append('\\midrule')
            L.append(f'\\multicolumn{{{ncol}}}{{l}}{{\\textit{{{panel_titles[panel]}}}}} \\\\')
            last_spec = None
        elif spec != last_spec:
            L.append('\\addlinespace')
        name = labels[spec] if spec != last_spec else ''
        cells = []
        for i, x in enumerate(est):
            cells.append(_tex_est(x, 2))
        secells = [(_br(s[1], 2, '(') if isinstance(s, tuple) else _br(s, 2, '[')) for s in se]
        L.append(f'{name} & {source} & ' + ' & '.join(cells) + ' \\\\')
        L.append(' & & ' + ' & '.join(secells) + ' \\\\')
        last_panel, last_spec = panel, spec
    L += ['\\bottomrule', '\\end{tabular}', '\\begin{tablenotes}[flushleft]', '\\footnotesize',
          f'\\item \\textit{{Notes:}} {notes}', '\\end{tablenotes}', '\\end{threeparttable}', '\\end{table}']
    return '\n'.join(L)


CSS = """
<style>
table.dube {border-collapse: collapse; font-family: 'Latin Modern Roman', 'Computer Modern', 'Times New Roman', serif;
            font-size: 13px; margin: 6px 0 4px 0;}
table.dube caption {caption-side: top; font-size: 14px; padding-bottom: 6px;}
table.dube td, table.dube th {padding: 1px 9px; text-align: center; border: none; background: none;}
table.dube td.l {text-align: left;}
table.dube tr.top th {border-top: 1.6px solid black;}
table.dube tr.grp th.g {border-bottom: 0.8px solid black;}
table.dube tr.hdr th {border-bottom: 0.8px solid black;}
table.dube tr.panel td {font-style: italic; text-align: left; padding-top: 4px;}
table.dube tr.rep td {color: #8b1a10;}
table.dube tr.se td {color: #444; font-size: 12px;}
table.dube tr.rep.se td {color: #b5574a;}
table.dube tr.bottom td {border-top: 1.6px solid black; padding: 0;}
table.dube tr.sp td {padding-top: 5px;}
div.dubenotes {font-family: 'Times New Roman', serif; font-size: 12px; max-width: 900px; margin-bottom: 14px;}
</style>
"""


def html_compare_table(ours, dube, outcomes, labels, panel_titles, caption, notes):
    heads = {'wage': 'Wage (%)', 'emp': 'Emp (%)', 'sep': 'Sep (%)'}
    k = len(outcomes) + 1
    h = [CSS, f'<table class="dube"><caption>{caption}</caption>',
         f'<tr class="top grp"><th></th><th></th><th class="g" colspan="{k}">DD, DDD</th>'
         f'<th class="g" colspan="{k}">Synthetic DD, DDD</th></tr>',
         '<tr class="hdr"><th></th><th></th>' + ''.join(f'<th>{heads[v]}</th>' for v in outcomes) + '<th>OWE</th>'
         + ''.join(f'<th>{heads[v]}</th>' for v in outcomes) + '<th>OWE</th></tr>']
    last_panel, last_spec = None, None
    for panel, spec, source, est, se in _blocks(ours, dube, outcomes):
        if panel != last_panel:
            h.append(f'<tr class="panel"><td colspan="{2 + 2 * k}">{panel_titles[panel]}</td></tr>')
            last_spec = None
        cls = 'rep' if source == 'Replication' else ''
        sp = ' sp' if (spec != last_spec and last_spec is not None) else ''
        name = labels[spec] if spec != last_spec else ''
        h.append(f'<tr class="{cls}{sp}"><td class="l">{name}</td><td class="l">{source}</td>'
                 + ''.join(f'<td>{_est(x).replace("-", "&minus;")}</td>' for x in est) + '</tr>')
        h.append(f'<tr class="{cls} se"><td></td><td></td>'
                 + ''.join(f'<td>{_br(s[1], 2, "(") if isinstance(s, tuple) else _br(s, 2, "[")}</td>' for s in se) + '</tr>')
        last_panel, last_spec = panel, spec
    h.append(f'<tr class="bottom"><td colspan="{2 + 2 * k}"></td></tr></table>')
    h.append(f'<div class="dubenotes"><i>Notes:</i> {notes}</div>')
    return ''.join(h)


# ============================================================== Table C1
def latex_c1_table(ours, dube, caption, label, notes):
    notes = _tex_quotes(notes)
    L = ['\\begin{table}[!htbp]', '\\centering', f'\\caption{{{caption}}}', f'\\label{{{label}}}',
         '\\footnotesize', '\\begin{threeparttable}', '\\begin{tabular}{l*{6}{c}}', '\\toprule',
         ' & \\multicolumn{3}{c}{Dube (2026)} & \\multicolumn{3}{c}{Replication} \\\\',
         '\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}',
         'Specification & Wage (\\%) & Emp (\\%) & OWE & Wage (\\%) & Emp (\\%) & OWE \\\\', '\\midrule']
    for name in dube.index:
        d, o = dube.loc[name], ours.loc[name]
        L.append(f'{name} & {_tex_est(d.wage)} & {_tex_est(d.emp)} & {_tex_est(d.OWE, 3)} & '
                 f'{_tex_est(o.wage)} & {_tex_est(o.emp)} & {_tex_est(o.OWE, 3)} \\\\')
    L += ['\\bottomrule', '\\end{tabular}', '\\begin{tablenotes}[flushleft]', '\\footnotesize',
          f'\\item \\textit{{Notes:}} {notes}', '\\end{tablenotes}', '\\end{threeparttable}', '\\end{table}']
    return '\n'.join(L)


def html_c1_table(ours, dube, caption, notes):
    h = [CSS, f'<table class="dube"><caption>{caption}</caption>',
         '<tr class="top grp"><th></th><th class="g" colspan="3">Dube (2026)</th><th class="g" colspan="3">Replication</th></tr>',
         '<tr class="hdr"><th style="text-align:left">Specification</th>'
         + '<th>Wage (%)</th><th>Emp (%)</th><th>OWE</th>' * 2 + '</tr>']
    for name in dube.index:
        d, o = dube.loc[name], ours.loc[name]
        f = lambda x, n=2: _est(x, n).replace('-', '&minus;')
        h.append(f'<tr><td class="l">{name}</td><td>{f(d.wage)}</td><td>{f(d.emp)}</td><td>{f(d.OWE, 3)}</td>'
                 f'<td style="color:#8b1a10">{f(o.wage)}</td><td style="color:#8b1a10">{f(o.emp)}</td>'
                 f'<td style="color:#8b1a10">{f(o.OWE, 3)}</td></tr>')
    h.append('<tr class="bottom"><td colspan="7"></td></tr></table>')
    h.append(f'<div class="dubenotes"><i>Notes:</i> {notes}</div>')
    return ''.join(h)


def standalone_tex(inputs):
    """A minimal LaTeX document that \\input's the table files (compile on Overleaf or with pdflatex)."""
    body = '\n\\clearpage\n'.join(f'\\input{{{f}}}' for f in inputs)
    return ('\\documentclass[11pt]{article}\n\\usepackage[margin=1in]{geometry}\n\\usepackage{booktabs}\n'
            '\\usepackage{threeparttable}\n\\usepackage{graphicx}\n\\usepackage{lmodern}\n\\usepackage[T1]{fontenc}\n'
            f'\\begin{{document}}\n{body}\n\\end{{document}}\n')


# ============================================================== figures
def dube_style():
    rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'DejaVu Serif'],
                     'mathtext.fontset': 'stix', 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#dddddd', 'grid.linestyle': (0, (6, 4)), 'grid.linewidth': 0.7,
                     'axes.edgecolor': 'black', 'axes.linewidth': 0.8, 'legend.frameon': False,
                     'xtick.labelsize': 7, 'ytick.labelsize': 9, 'axes.labelsize': 10, 'axes.titlesize': 11})


def time_axis(ax, ticks=('2015Q1', '2017Q1', '2019Q1', '2019Q4', '2022Q1', '2023Q4', '2025Q3')):
    qs = [pd.Period(t, 'Q') for t in ticks]
    ax.set_xticks([q.to_timestamp() for q in qs])
    ax.set_xticklabels([f'{q.year}\nQ{q.quarter}' for q in qs])


def plot_gapped(ax, s, connector=True, **kw):
    """Plot a quarterly series with the COVID quarters left out and a dotted grey connector across the gap."""
    s = s.dropna()
    pre, post = s[s.index < COVID_START], s[s.index > COVID_END]
    line = None
    for k, part in enumerate([pre, post]):
        if len(part):
            line = ax.plot(part.index.to_timestamp(), part.values, label=kw.get('label') if k == 0 else None,
                           **{a: b for a, b in kw.items() if a != 'label'})[0]
    if connector and len(pre) and len(post):
        ax.plot([pre.index[-1].to_timestamp(), post.index[0].to_timestamp()], [pre.iloc[-1], post.iloc[0]],
                ls=':', lw=0.8, color='#999999')
    return line


def mark_policy(ax, label=True, color='#1f5f99'):
    ax.axvline(POLICY.to_timestamp(), ls=(0, (3, 2)), lw=0.9, color=color)
    if label:
        ax.text(POLICY.to_timestamp() + pd.Timedelta(days=40), 0.95, 'AB 1228', transform=ax.get_xaxis_transform(),
                color=COLORS['ca'], fontsize=8, va='top')


def crop_paper_figure(pdf_path, page_no, caption_prefix, out_png, dpi=170):
    """Render the figure that sits above a caption on one page of the paper (1-based page number)."""
    import pymupdf
    doc = pymupdf.open(pdf_path)
    page = doc[page_no - 1]
    cap = page.search_for(caption_prefix)
    cap_y = cap[0].y0 if cap else page.rect.y1 - 60
    rects = [d['rect'] for d in page.get_drawings() if d['rect'].y1 <= cap_y + 1]
    rects += [pymupdf.Rect(b[:4]) for b in page.get_text('blocks') if b[3] <= cap_y - 1 and b[1] > 30]
    clip = rects[0]
    for r in rects[1:]:
        clip |= r
    clip = pymupdf.Rect(clip.x0 - 6, clip.y0 - 6, clip.x1 + 6, min(clip.y1 + 6, cap_y))
    page.get_pixmap(dpi=dpi, clip=clip).save(out_png)
    return out_png
