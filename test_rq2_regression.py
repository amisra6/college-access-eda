"""This contains tests for rq2_regression using a sample of simulated data
that we know the answers for already."""

import numpy as np
import pandas as pd

import rq2_regression as rg


def make_data(n=2000):
    """This makes a simulation sample of universities where completion
    rate follows an established formula."""
    rng = np.random.RandomState(0)
    df = pd.DataFrame({
        'net_price': rng.uniform(5000, 40000, n),
        'PCTPELL': rng.uniform(0, 1, n),
        'ADM_RATE': rng.uniform(0.1, 1, n),
        'type': rng.choice(['Public', 'Private nonprofit',
                            'Private for-profit'], n)})
    df['C150_4'] = (0.8 + 0.03 * df['net_price'] / 10000
                    - 0.5 * df['PCTPELL'] - 0.2 * df['ADM_RATE']
                    - 0.1 * (df['type'] == 'Private for-profit')
                    + rng.normal(0, 0.02, n))
    return df


def test_prepare():
    df = pd.DataFrame({'C150_4': [0.5, np.nan], 'net_price': [10000, 20000],
                       'PCTPELL': [0.3, 0.3], 'ADM_RATE': [0.5, 0.5],
                       'type': ['Private nonprofit', 'Public']})
    out = rg.prepare(df)
    assert len(out) == 1
    assert out['net_price_10k'].iloc[0] == 1.0
    assert out['private_nonprofit'].iloc[0] == 1


def test_fit_recovers_known_coefficients():
    m = rg.fit_model(rg.prepare(make_data()))
    assert abs(m.params['net_price_10k'] - 0.03) < 0.005
    assert abs(m.params['PCTPELL'] + 0.5) < 0.01
    assert abs(m.params['ADM_RATE'] + 0.2) < 0.01
    assert abs(m.params['private_forprofit'] + 0.1) < 0.01
    assert m.rsquared > 0.95


def main():
    tests = [v for k, v in globals().items() if k.startswith('test_')]
    for t in tests:
        t()
    print('All', len(tests), 'tests passed')


if __name__ == '__main__':
    main()
