"""Shared code for the AB 1228 replication notebooks (02_estimation, 03_critique).

Data loading and variable construction are copied from notebook 01 (scripts/make_nb.py, cells B1-B4)
so that all three notebooks build identical series. Estimators follow Dube (2026), Sections 2.3-2.5
and Appendix C.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# California and Dube's 20 federal-$7.25 control states (Section 2.2), keyed by state FIPS code
STATES = {'06': 'CA', '01': 'AL', '13': 'GA', '19': 'IA', '16': 'ID', '18': 'IN', '20': 'KS',
          '21': 'KY', '22': 'LA', '28': 'MS', '37': 'NC', '38': 'ND', '33': 'NH', '40': 'OK',
          '42': 'PA', '45': 'SC', '47': 'TN', '48': 'TX', '49': 'UT', '55': 'WI', '56': 'WY'}
CONTROLS = [s for s in STATES.values() if s != 'CA']
# States above $7.25 whose minimum wage did not change between 2023Q4 and 2025Q3 (DOL state minimum wage
# history: same rate on Jan 1 2023 or earlier, Jan 1 2024 and on DOL's Nov 2026 "State Minimum Wage Laws" page)
NONINCREASERS = {'05': 'AR', '25': 'MA', '35': 'NM', '54': 'WV'}
REGIONS = {'South': ['AL', 'GA', 'KY', 'LA', 'MS', 'NC', 'OK', 'SC', 'TN', 'TX'],
           'Mountain West': ['ID', 'UT', 'WY'],
           'Midwest': ['IA', 'IN', 'KS', 'ND', 'WI'],
           'Northeast': ['NH', 'PA']}


def Q(s):
    """Quarter helper, e.g. Q('2023Q4')."""
    return pd.Period(s, freq='Q')


COVID_START, COVID_END = Q('2020Q1'), Q('2021Q4')
QCEW_END, QWI_END = Q('2025Q3'), Q('2024Q4')
BASE = Q('2023Q4')                  # Dube's omitted base quarter
TRANSITION = Q('2024Q1')            # excluded from both pre and post averages
POST_START = Q('2024Q2')
PANEL_B = (Q('2022Q1'), Q('2023Q3'))
COVID_QS = pd.period_range(COVID_START, COVID_END, freq='Q')

# Comparison sectors: DD = fast food alone; DDD = fast food minus a within-state comparison sector
SPECS = {'DD': None, 'FS': 'fs', 'LW': 'lw', 'NF': 'nonff'}
SPEC_LABELS = {'DD': 'Fast food (DD)', 'FS': 'vs Full-service', 'LW': 'vs Low-wage non-FF',
               'NF': 'vs All non-FF private'}


# ============================================================== data
def load_pop(states=None):
    """Quarterly state population, log-linear between July-1 (Q3) anchors (Dube Section 2.1)."""
    states = STATES if states is None else states
    pop10 = pd.read_csv(RAW / 'census_pop' / 'sc-est2020int-alldata6.csv', encoding='latin-1')
    pop10 = pop10[(pop10['SEX'] == 0) & (pop10['ORIGIN'] == 0)]
    pop10 = pop10.groupby('STATE')[[f'POPESTIMATE{y}' for y in range(2010, 2020)]].sum()
    pop20 = pd.read_csv(RAW / 'census_pop' / 'NST-EST2025-ALLDATA.csv', encoding='latin-1')
    pop20 = pop20[pop20['SUMLEV'] == 40].set_index('STATE')[[f'POPESTIMATE{y}' for y in range(2020, 2026)]]
    pa = pop10.join(pop20, how='inner')
    pa.columns = [int(c[-4:]) for c in pa.columns]
    pa.index = [states.get(f'{s:02d}') for s in pa.index]
    pa = pa.loc[list(states.values())]

    quarters = pd.period_range('2015Q1', '2025Q4', freq='Q')
    t = quarters.year * 4 + (quarters.quarter - 1)
    anchor = np.array(pa.columns) * 4 + 2
    rows = []
    for st, p in pa.iterrows():
        logp = np.log(p.values.astype(float))
        lp = np.interp(t, anchor, logp)
        slope = (logp[-1] - logp[-2]) / 4
        lp = np.where(t > anchor[-1], logp[-1] + slope * (t - anchor[-1]), lp)
        rows.append(pd.DataFrame({'state': st, 'yq': quarters, 'pop': np.exp(lp)}))
    return pd.concat(rows, ignore_index=True)


def load_qcew(pop_q=None, states=None):
    """State x quarter QCEW panel: employment and average weekly wage by sector (Dube Section 2.3)."""
    states = STATES if states is None else states
    pop_q = load_pop(states) if pop_q is None else pop_q
    q = pd.read_csv(RAW / 'qcew' / 'qcew_state_private_2015_2025.csv',
                    dtype={'area_fips': str, 'own_code': str, 'industry_code': str,
                           'agglvl_code': str, 'size_code': str})
    q['state'] = q['area_fips'].str[:2].map(states)
    q = q[q['state'].notna()].copy()
    q['yq'] = pd.PeriodIndex.from_fields(year=q['year'], quarter=q['qtr'], freq='Q')
    sup = q['disclosure_code'].eq('N')
    q['emp'] = q[['month1_emplvl', 'month2_emplvl', 'month3_emplvl']].mean(axis=1).where(~sup)
    q['wages'] = q['total_qtrly_wages'].astype(float).where(~sup)
    wide = q.set_index(['state', 'yq', 'industry_code'])[['emp', 'wages']].unstack('industry_code')
    wide.columns = [f'{v}_{i}' for v, i in wide.columns]
    wide = wide.reset_index()

    qc = wide[['state', 'yq']].copy()
    qc['ff_emp'], qc['ff_wages'] = wide['emp_722513'], wide['wages_722513']
    qc['fs_emp'], qc['fs_wages'] = wide['emp_722511'], wide['wages_722511']
    qc['lw_emp'] = wide['emp_72'] - wide['emp_722513'] + wide['emp_1021'] + wide['emp_56']
    qc['lw_wages'] = wide['wages_72'] - wide['wages_722513'] + wide['wages_1021'] + wide['wages_56']
    qc['nonff_emp'] = wide['emp_10'] - wide['emp_722513']
    qc['nonff_wages'] = wide['wages_10'] - wide['wages_722513']
    for g in ['ff', 'fs', 'lw', 'nonff']:
        qc[f'{g}_wage'] = qc[f'{g}_wages'] / qc[f'{g}_emp'] / 13
    qc = qc.merge(pop_q, on=['state', 'yq'], how='left', validate='one_to_one')
    return qc[qc['yq'] <= QCEW_END].reset_index(drop=True)


def load_qwi(pop_q=None):
    """State x quarter QWI panel: beginning-of-quarter jobs, EarnBeg and separations by sector."""
    pop_q = load_pop() if pop_q is None else pop_q
    w = pd.concat([
        pd.read_csv(RAW / 'qwi' / 'qwi_state_722513_722511.csv', dtype={'geography': str, 'industry': str}),
        pd.read_csv(RAW / 'qwi' / 'qwi_state_sectors.csv', dtype={'geography': str, 'industry': str}),
    ], ignore_index=True)
    w['state'] = w['geography'].str.zfill(2).map(STATES)
    w = w[w['state'].notna() & (w['year'] >= 2015)].copy()
    w['yq'] = pd.PeriodIndex.from_fields(year=w['year'], quarter=w['quarter'], freq='Q')
    for v in ['Emp', 'EarnBeg', 'Sep']:
        w[v] = w[v].where(~w['s' + v].isin([-2, -1, 5, 11]))
    ww = w.set_index(['state', 'yq', 'industry'])[['Emp', 'EarnBeg', 'Sep']].unstack('industry')
    ww.columns = [f'{v}_{i}' for v, i in ww.columns]
    ww = ww.reset_index()

    def earn_total(i):
        return ww[f'EarnBeg_{i}'] * ww[f'Emp_{i}']

    qw = ww[['state', 'yq']].copy()
    for g, i in [('ff', '722513'), ('fs', '722511')]:
        qw[f'{g}_emp'], qw[f'{g}_wage'], qw[f'{g}_sep'] = ww[f'Emp_{i}'], ww[f'EarnBeg_{i}'], ww[f'Sep_{i}']
    LW = ['22', '42', '44-45', '48-49', '56']
    qw['lw_emp'] = ww['Emp_72'] - ww['Emp_722513'] + ww[[f'Emp_{i}' for i in LW]].sum(axis=1, min_count=len(LW))
    qw['lw_wage'] = (earn_total('72') - earn_total('722513') + sum(earn_total(i) for i in LW)) / qw['lw_emp']
    qw['lw_sep'] = ww['Sep_72'] - ww['Sep_722513'] + ww[[f'Sep_{i}' for i in LW]].sum(axis=1, min_count=len(LW))
    qw['nonff_emp'] = ww['Emp_00'] - ww['Emp_722513']
    qw['nonff_wage'] = (earn_total('00') - earn_total('722513')) / qw['nonff_emp']
    qw['nonff_sep'] = ww['Sep_00'] - ww['Sep_722513']
    for g in ['ff', 'fs', 'lw', 'nonff']:
        qw[f'{g}_seprate'] = qw[f'{g}_sep'] / qw[f'{g}_emp']
    qw = qw.merge(pop_q, on=['state', 'yq'], how='left', validate='one_to_one')
    return qw[qw['yq'] <= QWI_END].reset_index(drop=True)


def load_stringency():
    """OxCGRT state stringency index (0-100), quarterly mean; zero outside 2020Q1-2022Q4."""
    s = pd.read_csv(RAW / 'covid' / 'oxcgrt_state_quarter.csv')
    s['state'] = s['state'].str.upper()
    s['yq'] = pd.PeriodIndex(s['yq'], freq='Q')
    return s


# ============================================================== seasonal adjustment
def seasonal_factors(s, start='2015Q1', end='2019Q4'):
    """Dube's method: 2x4 centered moving average on 2015Q1-2019Q4, mean deviation by quarter, sum to zero."""
    pre = s[(s.index >= Q(start)) & (s.index <= Q(end))]
    trend = (0.5 * pre.shift(2) + pre.shift(1) + pre + pre.shift(-1) + 0.5 * pre.shift(-2)) / 4
    f = (pre - trend).groupby((pre - trend).index.quarter).mean()
    return f - f.mean()


def seasonally_adjust(d, col):
    """Subtract each state's own seasonal factors from the full series of col (a log outcome)."""
    out = []
    for _, g in d.groupby('state'):
        s = g.set_index('yq')[col]
        f = seasonal_factors(s)
        out.append(pd.Series(s.values - f.loc[s.index.quarter].values, index=g.index))
    return pd.concat(out).reindex(d.index)


def build_outcomes(d, outcomes=('wage', 'emp'), adjust=True):
    """Long panel of (seasonally adjusted) log outcomes, one column per spec x outcome, e.g. 'DD_emp'.
    DD employment is log emp/pop; DDD outcomes are log(fast food) - log(comparison sector)."""
    o = d[['state', 'yq', 'pop']].copy()
    src = {'wage': '{g}_wage', 'emp': '{g}_emp', 'sep': '{g}_seprate'}
    for spec, comp in SPECS.items():
        for out in outcomes:
            y = np.log(d[src[out].format(g='ff')])
            if comp is None and out == 'emp':
                y = y - np.log(d['pop'])
            elif comp is not None:
                y = y - np.log(d[src[out].format(g=comp)])
            o[f'{spec}_{out}'] = y
            if adjust:
                o[f'{spec}_{out}'] = seasonally_adjust(o, f'{spec}_{out}')
    return o


def wide(o, col):
    """State x quarter matrix of one outcome column."""
    return o.pivot(index='state', columns='yq', values=col)


def pop_weights(o):
    """Fixed population weights: each state's mean population over the sample (as in notebook 01)."""
    return o.groupby('state')['pop'].mean()


# ============================================================== windows
def default_windows(end, drop_covid=True, pre_start='2015Q1', base=BASE, post_start=POST_START,
                    transition=(TRANSITION,), panel_b=PANEL_B):
    """Quarters used by every estimator. pre = SDID fitting window; post = averaging window."""
    allq = pd.period_range(pre_start, end, freq='Q')
    keep = [q for q in allq if not (drop_covid and COVID_START <= q <= COVID_END)]
    pre = [q for q in keep if q <= base]
    post = [q for q in keep if q >= post_start]
    used = [q for q in keep if q <= base or q >= post_start or q in transition]
    return {'quarters': used, 'pre': pre, 'post': post, 'base': base,
            'panel_b': [q for q in pre if panel_b[0] <= q <= panel_b[1]]}


# ============================================================== DD (closed form)
def dd_event(Y, treated, controls, w, base):
    """Event-study coefficients of a saturated DD with one treated unit:
    (treated change since base) minus (population-weighted control change since base).
    Identical to the WLS regression with state FE, quarter FE and treated x quarter dummies."""
    ch = Y.sub(Y[base], axis=0)
    c = ch.loc[controls]
    ww = w[controls].values[:, None] * c.notna().values
    ctrl = (c.fillna(0).values * ww).sum(0) / ww.sum(0)
    return pd.Series(ch.loc[treated].values - ctrl, index=Y.columns)


def panel_effects(es, win):
    """Panel A: post mean minus base (es[base] = 0). Panel B: post mean minus mean of 2022Q1-2023Q3."""
    post = es[win['post']].mean()
    return {'A': post - es[win['base']], 'B': post - es[win['panel_b']].mean()}


def dd_estimate(Y, treated, controls, w, win):
    es = dd_event(Y[win['quarters']], treated, controls, w, win['base'])
    return es, panel_effects(es, win)


# ============================================================== DD (regression, for diagnostics)
def fe_design(o, y, win, treated='CA', saturated=True, weights='mean', extra=None):
    """Design matrix for the event-study / pooled DD regression. Returns (y, X, w, frame)."""
    d = o[o['yq'].isin(win['quarters'])].dropna(subset=[y]).copy()
    X = pd.concat([pd.get_dummies(d['state'], prefix='s', dtype=float),
                   pd.get_dummies(d['yq'].astype(str), prefix='q', dtype=float)], axis=1)
    X = X.drop(columns=[f's_{treated}', f"q_{win['base']}"])
    X.insert(0, 'const', 1.0)
    tr = (d['state'] == treated).astype(float)
    if saturated:
        for q in win['quarters']:
            if q != win['base']:
                X[f'ca_{q}'] = tr * (d['yq'] == q)
    else:
        X['ca_post'] = tr * d['yq'].isin(win['post'])
        X['ca_transition'] = tr * (d['yq'] == TRANSITION)
    if extra is not None:
        X = pd.concat([X, extra.loc[d.index]], axis=1)
    X = X.loc[:, X.abs().sum() > 0]
    if weights == 'mean':
        wv = d['state'].map(pop_weights(o)).values
    elif weights == 'time':
        wv = d['pop'].values
    elif weights == 'sqrt':
        wv = np.sqrt(d['state'].map(pop_weights(o)).values)
    else:
        wv = np.ones(len(d))
    return d[y].values, X, wv / wv.mean(), d


def wls(yv, X, wv):
    import statsmodels.api as sm
    return sm.WLS(yv, X, weights=wv).fit()


# ============================================================== SDID
def _simplex_ls(A, b, pen, intercept, simplex=True):
    """min_w ||(b - b0) - (A - A0) w||^2 + pen ||w||^2 over the simplex (or unconstrained ridge).
    A: T x N (columns = control units), b: T. intercept=True centers b and A over rows (ADHS omega_0)."""
    if intercept:
        A = A - A.mean(0)
        b = b - b.mean()
    n = A.shape[1]
    if not simplex:
        return np.linalg.solve(A.T @ A + pen * np.eye(n), A.T @ b)
    H = A.T @ A + pen * np.eye(n)
    g = A.T @ b
    f = lambda x: 0.5 * x @ H @ x - g @ x
    jac = lambda x: H @ x - g
    res = minimize(f, np.full(n, 1 / n), jac=jac, method='SLSQP', bounds=[(0, 1)] * n,
                   constraints=[{'type': 'eq', 'fun': lambda x: x.sum() - 1, 'jac': lambda x: np.ones(n)}],
                   options={'ftol': 1e-14, 'maxiter': 1000})
    x = np.clip(res.x, 0, None)
    return x / x.sum()


def noise_sd(Yco_pre, sigma='dube'):
    """sd of first differences of the control pre-period panel. 'dube' two-way demeans first (his App. C
    wording); 'adhs' uses raw differences as in the synthdid package."""
    Z = Yco_pre
    if sigma == 'dube':
        Z = Yco_pre - Yco_pre.mean(1, keepdims=True) - Yco_pre.mean(0, keepdims=True) + Yco_pre.mean()
    return np.std(np.diff(Z, axis=1), ddof=1)


def adhs_zeta(Yco_pre, t_post, n_treated=1, sigma='dube'):
    """ADHS regularization: (N_tr T_post)^(1/4) x noise sd."""
    return (n_treated * t_post) ** 0.25 * noise_sd(Yco_pre, sigma)


def sdid_weights(Y, treated, controls, win, intercept=False, zeta_mult=1.0, simplex=True, pen_scale='T',
                 sigma='dube'):
    """Unit weights omega (on controls) and time weights lambda (on pre quarters), fitted on outcome matrix Y.
    intercept=False is Dube's Appendix C version (levels must match); True is ADHS Algorithm 1 (omega_0, lambda_0).
    pen_scale: 'T' multiplies zeta^2 by T_pre (ADHS), 'N' by the number of controls."""
    Yp = Y[win['pre']]
    Yco = Yp.loc[controls].values                   # N x T_pre
    ytr = Yp.loc[treated].values
    zeta = zeta_mult * adhs_zeta(Yco, len(win['post']), sigma=sigma)
    scale = Yco.shape[1] if pen_scale == 'T' else Yco.shape[0]
    omega = _simplex_ls(Yco.T, ytr, zeta ** 2 * scale, intercept, simplex)
    # time weights: pre quarters whose control outcomes best predict the control post-period mean
    post_mean = Y.loc[controls, win['post']].mean(axis=1).values
    zeta_l = 1e-6 * noise_sd(Yco, sigma)
    lam = _simplex_ls(Yco, post_mean, zeta_l ** 2 * Yco.shape[0], intercept, True)
    fit = Yco.T @ omega
    resid = ytr - fit - (ytr - fit).mean() * intercept
    return {'omega': pd.Series(omega, index=controls), 'lambda': pd.Series(lam, index=win['pre']),
            'zeta': zeta, 'rmse_pre': float(np.sqrt(np.mean(resid ** 2)))}


def sdid_apply(Y, treated, wts, win):
    """Gap series (treated minus omega-weighted controls) and the effects built from it.
    Panel A/B difference the gap like the DD event study; 'tau' is eq. (2) with the time weights."""
    om = wts['omega']
    Yc = Y.loc[om.index, win['quarters']]
    ww = om.values[:, None] * Yc.notna().values
    synth = (Yc.fillna(0).values * ww).sum(0) / ww.sum(0)
    gap = pd.Series(Y.loc[treated, win['quarters']].values - synth, index=win['quarters'])
    es = gap - gap[win['base']]
    eff = panel_effects(es, win)
    eff['tau'] = gap[win['post']].mean() - (wts['lambda'] * gap[wts['lambda'].index]).sum()
    return es, eff


def sdid_estimate(Y, treated, controls, win, wts=None, **kw):
    wts = sdid_weights(Y, treated, controls, win, **kw) if wts is None else wts
    es, eff = sdid_apply(Y, treated, wts, win)
    return es, eff, wts


# ============================================================== inference
def fp_inference(effect, placebos, pop, treated='CA', scale=True):
    """Ferman-Pinto as in Dube 2.5: SE = sd of placebo effects scaled by sqrt(pop_j / pop_treated).
    Returns SE, normal-approximation p, and the permutation rank p (min = 1/(J+1))."""
    p = pd.Series(placebos)
    s = p * np.sqrt(pop[p.index] / pop[treated]) if scale else p
    se = s.std(ddof=1)
    return {'se': se, 'p_normal': 2 * stats.norm.sf(abs(effect) / se),
            'p_rank': (1 + (s.abs() >= abs(effect)).sum()) / (len(s) + 1)}


def owe(w, e, se_w, se_e):
    """Own-wage elasticity and its delta-method SE (Dube 2.3)."""
    r = e / w
    return r, np.sqrt((se_e / w) ** 2 + (r * se_w / w) ** 2)


def run_spec(o, spec, win, method='dd', w=None, treated='CA', controls=None, outcomes=('wage', 'emp'),
             weight_from='emp', placebo=True, placebo_pool='controls', **kw):
    """Wage/emp(/sep) effects for one spec with FP SEs. method 'dd' or 'sdid'.
    SDID weights come from the employment outcome (Dube) unless weight_from='own'."""
    controls = CONTROLS if controls is None else controls
    w = pop_weights(o) if w is None else w
    mats = {out: wide(o, f'{spec}_{out}') for out in outcomes}

    def est(tr, ctrls):
        res = {}
        if method == 'dd':
            for out, Y in mats.items():
                res[out] = dd_estimate(Y, tr, ctrls, w, win)[1]
        else:
            base_w = sdid_weights(mats['emp'], tr, ctrls, win, **kw) if weight_from == 'emp' else None
            for out, Y in mats.items():
                own = (out == 'sep') or weight_from == 'own'
                wts = sdid_weights(Y, tr, ctrls, win, **kw) if own else base_w
                res[out] = sdid_apply(Y, tr, wts, win)[1]
        return res

    main = est(treated, controls)
    rows = {}
    # placebo_pool='controls': each fake-treated state is compared with the other 19 controls (standard).
    # placebo_pool='all': California stays in the comparison group, which is what reproduces Dube's SEs.
    pool = controls + [treated] if placebo_pool == 'all' else controls
    plac = {j: est(j, [c for c in pool if c != j]) for j in controls} if placebo else {}
    for panel in (['A', 'B', 'tau'] if method == 'sdid' else ['A', 'B']):
        for out in outcomes:
            eff = 100 * main[out][panel]
            r = {'effect': eff}
            if placebo:
                r.update(fp_inference(eff, {j: 100 * plac[j][out][panel] for j in controls}, w, treated))
            rows[(panel, out)] = r
    return pd.DataFrame(rows).T


def table_block(o, win, method='dd', outcomes=('wage', 'emp'), **kw):
    """Table 1/2 block: rows = panel x spec, columns = effects, FP SEs, OWE and OWE SE."""
    out = []
    for spec in SPECS:
        r = run_spec(o, spec, win, method=method, outcomes=outcomes, **kw)
        for panel in r.index.get_level_values(0).unique():
            row = {'panel': panel, 'spec': SPEC_LABELS[spec]}
            for v in outcomes:
                row[v], row[f'se_{v}'] = r.loc[(panel, v), 'effect'], r.loc[(panel, v)].get('se', np.nan)
                row[f'p_{v}'] = r.loc[(panel, v)].get('p_normal', np.nan)
            row['OWE'], row['se_OWE'] = owe(row['wage'], row['emp'], row['se_wage'], row['se_emp'])
            out.append(row)
    return pd.DataFrame(out).set_index(['panel', 'spec'])


# ============================================================== covariates
def residualize(o, ycol, xcols, treated='CA', quarters=None):
    """ADHS-style covariate adjustment: regress y on x with state and quarter FE using the control
    states only, then subtract x * beta from every state's outcome."""
    d = o if quarters is None else o[o['yq'].isin(quarters)]
    c = d[d['state'] != treated].dropna(subset=[ycol])
    X = pd.concat([c[xcols], pd.get_dummies(c['state'], dtype=float),
                   pd.get_dummies(c['yq'].astype(str), dtype=float)], axis=1)
    beta = np.linalg.lstsq(X.values.astype(float), c[ycol].values, rcond=None)[0][:len(xcols)]
    return o[ycol] - o[xcols].values @ beta, pd.Series(beta, index=xcols)


def event_with_se(o, spec, out, win, method='dd', placebo_pool='all', **kw):
    """Quarter-by-quarter effects (x100) with Ferman-Pinto SEs, for event-study plots.
    SDID weights come from the employment outcome of the same spec (own weights for separations)."""
    w = pop_weights(o)
    Y, Ye = wide(o, f'{spec}_{out}'), wide(o, f'{spec}_emp')

    def es(tr, ctrls):
        if method == 'dd':
            return dd_event(Y[win['quarters']], tr, ctrls, w, win['base'])
        wts = sdid_weights(Y if out == 'sep' else Ye, tr, ctrls, win, **kw)
        return sdid_apply(Y, tr, wts, win)[0]

    main = es('CA', CONTROLS)
    pool = CONTROLS + ['CA'] if placebo_pool == 'all' else CONTROLS
    P = pd.DataFrame({j: es(j, [c for c in pool if c != j]) for j in CONTROLS}).T
    S = P.mul(np.sqrt(w[P.index] / w['CA']), axis=0)
    return pd.DataFrame({'coef': 100 * main, 'se': 100 * S.std(ddof=1)})


# ============================================================== critique helpers (notebook 03)
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])


def pooled_design(o, y, quarters, post, treated='CA', trend=None, weights='mean', extra=None):
    """Pooled DD regression: state FE, quarter FE and one treated x post dummy ('ca_post').
    trend adds a treated-state-specific time trend: 'linear', 'quadratic' or 'spline' (4 df)."""
    d = o[o['yq'].isin(quarters)].dropna(subset=[y]).copy()
    X = pd.concat([pd.get_dummies(d['state'], prefix='s', dtype=float).drop(columns=f's_{treated}'),
                   pd.get_dummies(d['yq'].astype(str), prefix='q', dtype=float).iloc[:, 1:]], axis=1)
    X.insert(0, 'const', 1.0)
    tr = (d['state'] == treated).astype(float)
    X['ca_post'] = tr * d['yq'].isin(post)
    t = (d['yq'] - Q('2015Q1')).apply(lambda x: x.n).astype(float) / 4      # years since 2015Q1
    if trend in ('linear', 'quadratic', 'spline'):
        X['ca_t'] = tr * t
    if trend == 'quadratic':
        X['ca_t2'] = tr * t ** 2
    if trend == 'spline':
        from patsy import dmatrix
        B = dmatrix('bs(t, df=4) - 1', {'t': t}, return_type='dataframe')
        for k, c in enumerate(B.columns):
            X[f'ca_bs{k}'] = tr * B[c].values
        X = X.drop(columns='ca_t')
    if extra is not None:
        X = pd.concat([X, extra.loc[d.index]], axis=1)
    X = X.loc[:, X.abs().sum() > 0]
    wv = d['state'].map(pop_weights(o)).values if weights == 'mean' else np.ones(len(d))
    return d[y].values, X, wv / wv.mean(), d


def reg_inference(yv, X, wv, groups, coef='ca_post', boot=999, seed=430):
    """One coefficient, five ways: conventional, HC1, HC3, state-clustered (CR1) and the wild cluster
    restricted bootstrap with Webb weights (MacKinnon-Webb). Returns effect (x100), SEs (x100), p-values."""
    import statsmodels.api as sm
    g = pd.factorize(np.asarray(groups))[0]
    fit = sm.WLS(yv, X, weights=wv).fit()
    out = {'effect': 100 * fit.params[coef], 'se_conv': 100 * fit.bse[coef], 'p_conv': fit.pvalues[coef]}
    for ct in ['HC1', 'HC3']:
        f = sm.WLS(yv, X, weights=wv).fit(cov_type=ct)
        out[f'se_{ct}'], out[f'p_{ct}'] = 100 * f.bse[coef], f.pvalues[coef]
    fc = sm.WLS(yv, X, weights=wv).fit(cov_type='cluster', cov_kwds={'groups': g})
    out['se_cluster'], out['p_cluster'] = 100 * fc.bse[coef], fc.pvalues[coef]

    # wild cluster restricted bootstrap of the clustered t statistic
    sw = np.sqrt(wv)
    Xw, yw = X.values * sw[:, None], yv * sw
    k = list(X.columns).index(coef)
    A = np.linalg.pinv(Xw.T @ Xw)
    a = A[:, k]
    Xr = np.delete(Xw, k, axis=1)
    br = np.linalg.lstsq(Xr, yw, rcond=None)[0]
    fit_r, res_r = Xr @ br, yw - Xr @ br
    G, N, K = g.max() + 1, len(yw), Xw.shape[1]
    c = G / (G - 1) * (N - 1) / (N - K)
    xa = Xw @ a

    def tstat(Ystar):                       # Ystar: N x B
        bstar = a @ (Xw.T @ Ystar)
        E = Ystar - Xw @ (A @ (Xw.T @ Ystar))
        S = np.zeros((G, Ystar.shape[1]))
        np.add.at(S, g, xa[:, None] * E)
        return bstar / np.sqrt(c * (S ** 2).sum(0))

    t0 = tstat(yw[:, None])[0]
    rng = np.random.default_rng(seed)
    V = WEBB[rng.integers(0, 6, size=(G, boot))]
    tb = tstat(fit_r[:, None] + V[g] * res_r[:, None])
    out['p_wild'] = float((np.abs(tb) >= abs(t0)).mean())
    return out


def short_dd(Y, treated, controls, w, pre, post):
    """Closed form of the pooled DD on a short window: post mean change minus pre mean change."""
    es = dd_event(Y[pre + post], treated, controls, w, pre[-1])
    return es[post].mean() - es[pre].mean()


def covid_adjust(o, cols, how, quarters_fit):
    """Ways to keep the COVID quarters instead of dropping them.
    'stringency': remove the part of each outcome explained by the OxCGRT stringency index
                  (coefficient estimated on the control states with state and quarter FE).
    'shift':      remove each state's own average COVID-period shift (state x COVID dummies,
                  estimated with state and quarter FE on pre-policy quarters)."""
    o = o.copy()
    if how == 'stringency':
        s = load_stringency()
        o = o.merge(s, on=['state', 'yq'], how='left')
        o['stringency'] = o['stringency'].fillna(0) / 100
        for c in cols:
            o[c] = residualize(o, c, ['stringency'], quarters=quarters_fit)[0]
    elif how == 'shift':
        cov = o['yq'].between(COVID_START, COVID_END)
        D = pd.get_dummies(o['state'], dtype=float).mul(cov.astype(float), axis=0)
        D.columns = [f'cv_{c}' for c in D.columns]
        o = pd.concat([o, D], axis=1)
        fitq = o['yq'].isin(quarters_fit)
        for c in cols:
            f = o[fitq].dropna(subset=[c])
            X = pd.concat([f[D.columns], pd.get_dummies(f['state'], dtype=float).iloc[:, 1:],
                           pd.get_dummies(f['yq'].astype(str), dtype=float)], axis=1)
            beta = np.linalg.lstsq(X.values.astype(float), f[c].values, rcond=None)[0][:len(D.columns)]
            o[c] = o[c] - o[D.columns].values @ beta
        o = o.drop(columns=D.columns)
    return o


def pre_trend_stats(es, pre):
    """Root-mean-square of the pre-period event coefficients and their linear slope (per year)."""
    p = es[pre]
    t = np.array([(q - pre[-1]).n for q in pre]) / 4
    return np.sqrt((p ** 2).mean()), np.polyfit(t, p.values, 1)[0]


def cullen_frey(x, ax, title='', boot=500, seed=10):
    """Cullen-Frey graph: sample (skewness^2, kurtosis) against reference distributions, with bootstraps."""
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    rng = np.random.default_rng(seed)
    bs = [rng.choice(x, len(x)) for _ in range(boot)]
    ax.scatter([stats.skew(b) ** 2 for b in bs], [stats.kurtosis(b, fisher=False) for b in bs],
               s=4, color='orange', alpha=0.3, label='bootstrap')
    s2 = np.linspace(0, 4, 50)
    ax.plot(s2, 1.5 * s2 + 3, 'k--', lw=0.8, label='gamma')
    ax.plot(s2, 2 * s2 + 3, 'k:', lw=0.8, label='lognormal (approx.)')
    ax.scatter([0], [3], marker='*', s=120, color='black', label='normal')
    ax.scatter([0], [1.8], marker='^', s=60, color='grey', label='uniform')
    ax.scatter([stats.skew(x) ** 2], [stats.kurtosis(x, fisher=False)], s=80, color='navy', label='observed')
    ax.invert_yaxis()
    ax.set_xlabel('squared skewness')
    ax.set_ylabel('kurtosis')
    ax.set_title(title, fontsize=10)
