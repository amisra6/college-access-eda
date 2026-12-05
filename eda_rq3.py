"""
EDA for Research Question 3: how enrollment across racial and ethnic
groups varies by institutional selectivity and type (College Scorecard).
"""

import os
import sys

import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import PercentFormatter

from data_loader import load_scorecard, SEL_ORDER, TYPE_LABELS
from eda import missing_report, save, OUT_DIR

RACE_COLS = {'UGDS_WHITE': 'White', 'UGDS_BLACK': 'Black',
             'UGDS_HISP': 'Hispanic', 'UGDS_ASIAN': 'Asian',
             'UGDS_AIAN': 'American Indian'}
TYPE_ORDER = list(TYPE_LABELS.values())


def drop_missing_race(df):
    """
    Drops institutions that have no race and ethnicity enrollment
    shares.
    """
    return df.dropna(subset=list(RACE_COLS))


def race_summary(df):
    """
    Seven-number summary (plus count) of each race share.
    """
    cols = list(RACE_COLS)
    out = df[cols].describe().T
    out = out[['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max']]
    return out.rename(index=RACE_COLS).round(3)


def mean_share_by(df, group, order):
    """
    Mean enrollment share of each race within each group.
    """
    means = df.groupby(group)[list(RACE_COLS)].mean()
    return means.reindex(order).rename(columns=RACE_COLS).round(3)


def to_long(df):
    """
    One row per institution and race, so seaborn can group by race.
    """
    long = df.melt(id_vars=['selectivity', 'type'],
                   value_vars=list(RACE_COLS), var_name='race',
                   value_name='share')
    long['race'] = long['race'].map(RACE_COLS)
    return long


def plot_by_group(long, x, order, title, xlabel, filename):
    """
    Grouped bar chart of mean enrollment share by race for each
    value of x.
    """
    plt.figure(figsize=(9, 4.5))
    ax = sns.barplot(data=long, x=x, y='share', hue='race', order=order,
                     hue_order=list(RACE_COLS.values()), errorbar=None)
    ax.yaxis.set_major_formatter(PercentFormatter(1.0))
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel('Mean share of undergraduate enrollment')
    plt.legend(title='Race/ethnicity', bbox_to_anchor=(1.01, 1),
               loc='upper left')
    save(filename)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        'Most-Recent-Cohorts-Institution-2.csv'
    os.makedirs(OUT_DIR, exist_ok=True)
    df = load_scorecard(path)
    print('4-year (PREDDEG==3) shape:', df.shape)
    print('\nMissing (race shares and ADM_RATE):')
    print(missing_report(df, list(RACE_COLS) + ['ADM_RATE']))
    clean = drop_missing_race(df)
    print('\nRows with race shares:', len(clean))
    print('\nRace share summary:')
    print(race_summary(clean))
    print('\nSelectivity counts:')
    print(df['selectivity'].value_counts().reindex(SEL_ORDER))
    print('\nType counts:')
    print(df['type'].value_counts().reindex(TYPE_ORDER))
    print('\nMean share by selectivity:')
    print(mean_share_by(clean, 'selectivity', SEL_ORDER))
    print('\nMean share by type:')
    print(mean_share_by(clean, 'type', TYPE_ORDER))
    long = to_long(clean)
    plot_by_group(long, 'selectivity', SEL_ORDER,
                  'Enrollment share by race/ethnicity and selectivity',
                  'Admission rate group', 'rq3_fig1_race_selectivity.png')
    plot_by_group(long, 'type', TYPE_ORDER,
                  'Enrollment share by race/ethnicity and institution type',
                  'Institution type', 'rq3_fig2_race_type.png')


if __name__ == '__main__':
    main()