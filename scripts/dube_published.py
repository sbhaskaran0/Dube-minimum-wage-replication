"""Dube (2026) published estimates, typed in from NBER WP 35171 (Tables 1, 2 and C1).

Rows are panel x spec, in the order Dube prints them. Effects are in %, OWE is an elasticity.
se_* are Ferman-Pinto SEs (brackets in the paper); se_OWE are delta-method SEs (parentheses).
"""
import pandas as pd

SPEC_ORDER = ['Fast food (DD)', 'vs Full-service', 'vs Low-wage non-FF', 'vs All non-FF private']
IDX = pd.MultiIndex.from_product([['A', 'B'], SPEC_ORDER], names=['panel', 'spec'])

TABLE1 = {
    'dd': pd.DataFrame({'wage': [7.50, 7.61, 7.55, 7.61, 6.75, 7.19, 6.00, 4.70],
                        'se_wage': [.81, .80, .96, .90, .61, .52, .65, .57],
                        'emp': [-1.39, -.38, -1.50, -2.19, -1.28, .28, -.44, -1.02],
                        'se_emp': [.44, .58, .43, .39, .60, .77, .71, .63],
                        'OWE': [-.19, -.05, -.20, -.29, -.19, .04, -.07, -.22],
                        'se_OWE': [.06, .08, .06, .06, .09, .11, .12, .14]}, index=IDX),
    'sdid': pd.DataFrame({'wage': [6.99, 6.91, 7.48, 6.36, 6.71, 6.53, 6.13, 5.46],
                          'se_wage': [.71, .54, .65, .71, .60, .57, .52, .53],
                          'emp': [-.26, .07, -.23, .04, -.02, .35, .32, .57],
                          'se_emp': [.54, .58, .46, .49, .66, .74, .63, .66],
                          'OWE': [-.04, .01, -.03, .01, .00, .05, .05, .10],
                          'se_OWE': [.08, .08, .06, .08, .10, .11, .10, .12]}, index=IDX)}

TABLE2 = {
    'dd': pd.DataFrame({'wage': [7.62, 7.00, 8.77, 7.67, 6.44, 6.91, 5.77, 5.99],
                        'se_wage': [.67, .71, .87, .73, .59, .75, .58, .64],
                        'emp': [-.34, .25, -.30, -.54, -.62, .59, .31, .14],
                        'se_emp': [.49, .57, .50, .61, .47, .88, .62, .55],
                        'sep': [-12.74, -13.08, -15.37, -18.84, -22.49, -19.80, -22.47, -25.12],
                        'se_sep': [1.17, 1.13, 1.07, 1.14, 1.58, 2.61, 1.37, 1.44],
                        'OWE': [-.04, .04, -.03, -.07, -.10, .09, .05, .02],
                        'se_OWE': [.06, .08, .06, .08, .07, .13, .11, .09]}, index=IDX),
    'sdid': pd.DataFrame({'wage': [5.60, 6.75, 6.35, 5.01, 6.00, 6.23, 5.90, 5.72],
                          'se_wage': [.66, .59, .52, .38, .61, .76, .47, .57],
                          'emp': [.74, 1.49, .70, .77, .87, 1.65, .97, .98],
                          'se_emp': [.46, .72, .42, .50, .49, .85, .52, .50],
                          'sep': [-18.97, -17.67, -17.95, -15.71, -21.71, -23.14, -19.21, -18.67],
                          'se_sep': [1.30, 3.37, .71, .97, 1.81, 4.38, .75, 1.00],
                          'OWE': [.13, .22, .11, .15, .15, .26, .16, .17],
                          'se_OWE': [.08, .11, .07, .10, .08, .14, .09, .09]}, index=IDX)}

TABLE_C1 = pd.DataFrame({'wage': [6.99, 7.08, 6.80, 6.99, 5.24, 8.04, 6.85],
                         'emp': [-.26, -.05, -.36, -.24, -.26, -.79, -.46],
                         'OWE': [-.037, -.007, -.054, -.034, -.049, -.098, -.068]},
                        index=['1 Baseline', '2 No ridge penalty', '3 Penalty x 0.5', '4 Penalty x 2',
                               '5 Separate wage and emp weights', '6 No simplex constraint',
                               '7 Stata sdid / ADHS with intercept'])

SDID_WEIGHTS = pd.Series({'ID': 61, 'UT': 22, 'PA': 7, 'TX': 7, 'GA': 4}, name='Dube (%)')
