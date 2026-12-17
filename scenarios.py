"""Scenario math shared by the dashboard and tests. Rates are fractions."""
from math import isfinite

def project(result, n=1000, retained=1., hurdle=50):
    if not (isfinite(n) and n > 0 and 0 <= retained <= 1 and 0 <= hurdle <= 1000):
        raise ValueError('Check reach, retention, and hurdle.')
    scale = n * retained
    est, lo, hi = (scale * result[k] for k in ('estimate','lower','upper'))
    cutoff = n * hurdle / 1000.
    if lo > cutoff:
        decision = 'Clears the target'
    elif est > cutoff:
        decision = 'Pilot only'
    else:
        decision = 'Hold expansion'
    return dict(reach=n, retained=retained, hurdle_per_1000=hurdle, target=cutoff,
                estimate=est, lower=lo, upper=hi, decision=decision)
