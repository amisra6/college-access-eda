"""Research Question 2: multiple regression of completion rate
on net price, Pell share, admission rate and institution type across
four year universities, and also checks regression assumptions for
result validity challenge goal."""

import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from data_loader import load_scorecard

OUT_DIR = 'figures'
FORMULA = ('C150_4 ~ net_price_10k + PCTPELL + ADM_RATE'
           ' + private_nonprofit + private_forprofit')
LABELS = {'net_price_10k': 'Net price (per $10,000)',
          'PCTPELL': 'Pell share (0 to 1)',
          'ADM_RATE': 'Admission rate (0 to 1)',
          'private_nonprofit': 'Private nonprofit (vs public)',
          'private_forprofit': 'Private for-profit (vs public)'}


def prepare(df):
    """This keeps the rows with every model's variables, then adds net price in
    $10,000 units, and 0/1 columns for institution type, since public schools are
    the comparison group."""
    d = df.copy()
    d['net_price_10k'] = d['net_price'] / 10000
    d['private_nonprofit'] = (d['type'] == 'Private nonprofit').astype(int)
    d['private_forprofit'] = (d['type'] == 'Private for-profit').astype(int)
    return d.dropna(subset=['C150_4', 'net_price_10k', 'PCTPELL',
                            'ADM_RATE', 'type'])


def fit_model(d, formula=FORMULA):
    """Fits the regression model using robust standard errors, because the 
    prediction errors from Breusch-Pagan test weren't evenly distributed."""
    return smf.ols(formula, data=d).fit(cov_type='HC3')


def report(model):
    """Prints a summary of the model and its interpretation values."""
    print(model.summary())
    print('\n95% confidence intervals:')
    print(model.conf_int().round(4))
    print('\nR-squared:', round(model.rsquared, 3))
    print('Institutions used:', int(model.nobs))


def compare_models(d):
    """Adds r-squared measures and net price slope as predictor values."""
    steps = ['C150_4 ~ net_price_10k',
             'C150_4 ~ net_price_10k + PCTPELL',
             'C150_4 ~ net_price_10k + PCTPELL + ADM_RATE', FORMULA]
    rows = []
    for f in steps:
        m = fit_model(d, f)
        rows.append({'predictors': len(m.params) - 1,
                     'r_squared': round(m.rsquared, 3),
                     'net_price_slope': round(m.params['net_price_10k'], 4)})
    print('\nModel build-up:')
    print(pd.DataFrame(rows))


def check_assumptions(model):
    """Prints a Breusch-Pagan, equal variance of residuals, and
    Shapiro-Wilk, for normality, on a sample size of 500 residuals."""
    bp = sm.stats.het_breuschpagan(model.resid, model.model.exog)
    print('\nBreusch-Pagan p-value:', bp[1])
    resid = model.resid.sample(min(len(model.resid), 500), random_state=0)
    print('Shapiro-Wilk p-value (residuals):', stats.shapiro(resid).pvalue)


def save(name):
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, name), dpi=200)
    plt.close()


def plot_coefs(model):
    """This plots every coefficient with a 95% confidence interval."""
    ci = model.conf_int().drop('Intercept')
    coef = model.params.drop('Intercept')
    names = [LABELS[i] for i in coef.index]
    plt.figure(figsize=(7, 3.6))
    plt.errorbar(coef, range(len(coef)),
                 xerr=[coef - ci[0], ci[1] - coef],
                 fmt='o', color='navy', capsize=4)
    plt.axvline(0, color='gray', linestyle='--')
    plt.yticks(range(len(coef)), names)
    plt.gca().invert_yaxis()
    plt.title('RQ2 regression coefficients')
    plt.xlabel('Change in completion rate (95% CI)')
    save('fig8_rq2_coefs.png')


def plot_residuals(model):
    """Plots residuals vs fitted values and a Q-Q plot of
    just the residuals."""
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].scatter(model.fittedvalues, model.resid, alpha=0.3, s=12)
    ax[0].axhline(0, color='red')
    ax[0].set_title('Residuals vs fitted')
    ax[0].set_xlabel('Fitted completion rate')
    ax[0].set_ylabel('Residual')
    stats.probplot(model.resid, plot=ax[1])
    ax[1].set_title('Q-Q plot of residuals')
    save('fig9_rq2_residuals.png')


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        'Most-Recent-Cohorts-Institution-2.csv'
    os.makedirs(OUT_DIR, exist_ok=True)
    df = load_scorecard(path)
    d = prepare(df)
    print('4-year rows:', len(df), '| rows used in model:', len(d))
    print(d['type'].value_counts())
    model = fit_model(d)
    report(model)
    compare_models(d)
    check_assumptions(model)
    plot_coefs(model)
    plot_residuals(model)


if __name__ == '__main__':
    main()
