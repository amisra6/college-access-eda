"""
This performs tests for the Research Question 3 helpers in eda_rq3
using small samples of custom data with known answers.
"""

import os
import tempfile

import numpy as np
import pandas as pd

import eda
import eda_rq3 as rq3


def make_df():
    """
    Four institutions with known race shares.
    """
    return pd.DataFrame({
        'selectivity': ['<25%', '<25%', '>75%', '>75%'],
        'type': ['Public', 'Public', 'Private nonprofit', 'Public'],
        'UGDS_WHITE': [0.5, 0.3, 0.6, 0.2],
        'UGDS_BLACK': [0.1, 0.1, 0.2, 0.4],
        'UGDS_HISP': [0.2, 0.2, 0.1, 0.2],
        'UGDS_ASIAN': [0.1, 0.3, 0.05, 0.1],
        'UGDS_AIAN': [0.0, 0.0, 0.0, 0.1]})


def test_drop_missing_race():
    df = make_df()
    df.loc[1, 'UGDS_ASIAN'] = np.nan
    out = rq3.drop_missing_race(df)
    assert len(out) == 3
    assert list(out.index) == [0, 2, 3]


def test_drop_missing_race_ignores_other_columns():
    df = make_df()
    df['ADM_RATE'] = [np.nan, 0.1, 0.5, 0.9]
    assert len(rq3.drop_missing_race(df)) == 4


def test_race_summary_values():
    df = pd.DataFrame({'UGDS_WHITE': [0.0, 0.5, 1.0],
                       'UGDS_BLACK': [0.2, 0.2, 0.2],
                       'UGDS_HISP': [0.0, 0.0, 0.0],
                       'UGDS_ASIAN': [0.1, 0.2, 0.3],
                       'UGDS_AIAN': [0.0, 0.0, 0.0]})
    out = rq3.race_summary(df)
    assert list(out.index) == ['White', 'Black', 'Hispanic', 'Asian',
                               'American Indian']
    assert out.loc['White', 'count'] == 3
    assert out.loc['White', 'mean'] == 0.5
    assert out.loc['White', 'min'] == 0.0
    assert out.loc['White', '50%'] == 0.5
    assert out.loc['White', 'max'] == 1.0
    assert out.loc['Black', 'std'] == 0.0
    assert out.loc['Asian', 'mean'] == 0.2


def test_mean_share_by_selectivity():
    out = rq3.mean_share_by(make_df(), 'selectivity', ['<25%', '>75%'])
    assert list(out.index) == ['<25%', '>75%']
    assert out.loc['<25%', 'White'] == 0.4
    assert out.loc['>75%', 'White'] == 0.4
    assert out.loc['<25%', 'Asian'] == 0.2
    assert out.loc['>75%', 'Black'] == 0.3


def test_mean_share_by_type_respects_order():
    order = ['Public', 'Private nonprofit', 'Private for-profit']
    out = rq3.mean_share_by(make_df(), 'type', order)
    assert list(out.index) == order
    assert out.loc['Private nonprofit', 'White'] == 0.6
    assert out.loc['Public', 'Black'] == 0.2
    assert out.loc['Private for-profit'].isna().all()


def test_to_long_shape_and_labels():
    long = rq3.to_long(make_df())
    assert len(long) == 4 * 5
    assert set(long['race']) == {'White', 'Black', 'Hispanic', 'Asian',
                                 'American Indian'}
    white = long[(long['race'] == 'White')]
    assert list(white['share']) == [0.5, 0.3, 0.6, 0.2]
    assert list(long.columns) == ['selectivity', 'type', 'race', 'share']


def test_plot_by_group_saves_file():
    old_dir = eda.OUT_DIR
    eda.OUT_DIR = tempfile.mkdtemp()
    try:
        long = rq3.to_long(make_df())
        rq3.plot_by_group(long, 'selectivity', ['<25%', '>75%'], 'Title',
                          'Selectivity', 'test_plot.png')
        assert os.path.exists(os.path.join(eda.OUT_DIR, 'test_plot.png'))
    finally:
        eda.OUT_DIR = old_dir


def test_share_comparison_weights_by_enrollment():
    df = pd.DataFrame({'UGDS': [100, 300],
                       'UGDS_WHITE': [1.0, 0.0],
                       'UGDS_BLACK': [0.0, 1.0],
                       'UGDS_HISP': [0.0, 0.0],
                       'UGDS_ASIAN': [0.0, 0.0],
                       'UGDS_AIAN': [0.0, 0.0]})
    out = rq3.share_comparison(df)
    assert out.loc['White', 'avg_school'] == 0.5
    assert out.loc['White', 'all_students'] == 0.25
    assert out.loc['Black', 'avg_school'] == 0.5
    assert out.loc['Black', 'all_students'] == 0.75
    assert list(out.columns) == ['avg_school', 'all_students']


def test_share_comparison_ignores_zero_enrollment():
    df = pd.DataFrame({'UGDS': [0, 200],
                       'UGDS_WHITE': [0.0, 0.4],
                       'UGDS_BLACK': [0.0, 0.6],
                       'UGDS_HISP': [0.0, 0.0],
                       'UGDS_ASIAN': [0.0, 0.0],
                       'UGDS_AIAN': [0.0, 0.0]})
    out = rq3.share_comparison(df)
    assert out.loc['White', 'avg_school'] == 0.4
    assert out.loc['White', 'all_students'] == 0.4


def main():
    tests = [v for k, v in globals().items() if k.startswith('test_')]
    for t in tests:
        t()
    print('All', len(tests), 'tests passed')


if __name__ == '__main__':
    main()