"""Research Question 1: least squares regression of completion rate
(C150_4) on median family income (MD_FAMINC) across four-year
institutions, plus checks of the regression assumptions for result
validity."""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

from data_loader import load_scorecard

OUT_DIR = 'figures'


def prepare(df):
    """Keeps rows with both completion rate and median family income,
    and adds income in $10,000 units so the slope is easy to read.
    Any non-numeric text in these columns becomes NaN."""
    d = df.copy()
    d['C150_4'] = pd.to_numeric(d['C150_4'], errors='coerce')
    d['MD_FAMINC'] = pd.to_numeric(d['MD_FAMINC'], errors='coerce')
    d = d.dropna(subset=['C150_4', 'MD_FAMINC'])
    d['income_10k'] = d['MD_FAMINC'] / 10000
    return d

def fit_model(d):
    """Fits OLS: completion rate explained by income ($10,000s), using
    heteroskedasticity-robust (HC3) standard errors because the
    Breusch-Pagan test showed unequal residual variance."""
    return smf.ols('C150_4 ~ income_10k', data=d).fit(cov_type='HC3')
    


def report(model):
    """Prints the model summary and the values used to interpret it."""
    print(model.summary())
    low, high = model.conf_int().loc['income_10k']
    print('\nSlope per $10,000:', round(model.params['income_10k'], 4))
    print('95% CI:', (round(low, 4), round(high, 4)))
    print('p-value:', model.pvalues['income_10k'])
    print('R-squared:', round(model.rsquared, 3))
    print('Institutions used:', int(model.nobs))


def check_assumptions(model):
    """Prints tests of the regression assumptions: Breusch-Pagan for
    equal variance of residuals and Shapiro-Wilk for normality (on a
    sample of 500 residuals, matching the RQ2 EDA)."""
    bp = sm.stats.het_breuschpagan(model.resid, model.model.exog)
    print('\nBreusch-Pagan p-value:', bp[1])
    resid = model.resid.sample(min(len(model.resid), 500), random_state=0)
    print('Shapiro-Wilk p-value (residuals):', stats.shapiro(resid).pvalue)


def save(name):
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, name), dpi=200)
    plt.close()


def plot_fit(d):
    """Scatter plot of completion rate vs income with the fitted line."""
    sns.regplot(data=d, x='income_10k', y='C150_4',
                scatter_kws={'alpha': 0.3, 's': 12},
                line_kws={'color': 'black', 'label': 'OLS fit'})
    plt.title('Completion rate vs median family income')
    plt.xlabel('Median family income ($10,000s)')
    plt.ylabel('Completion rate (C150_4)')
    plt.legend()
    save('fig6_rq1_regression.png')


def plot_residuals(model):
    """Residuals vs fitted values (linearity and equal variance) and a
    Q-Q plot of residuals (normality)."""
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ax[0].scatter(model.fittedvalues, model.resid, alpha=0.3, s=12)
    ax[0].axhline(0, color='red')
    ax[0].set_title('Residuals vs fitted')
    ax[0].set_xlabel('Fitted completion rate')
    ax[0].set_ylabel('Residual')
    stats.probplot(model.resid, plot=ax[1])
    ax[1].set_title('Q-Q plot of residuals')
    save('fig7_rq1_residuals.png')


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        'Most-Recent-Cohorts-Institution-2.csv'
    os.makedirs(OUT_DIR, exist_ok=True)
    df = load_scorecard(path)
    d = prepare(df)
    print('4-year rows:', len(df), '| rows used in model:', len(d))
    model = fit_model(d)
    report(model)
    check_assumptions(model)
    plot_fit(d)
    plot_residuals(model)


if __name__ == '__main__':
    main()
