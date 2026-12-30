"""Offline analytic checks using invented counts."""
import numpy as np
from verify import bootstrap, gate


def test():
    assert not gate(0, 1)
    assert not gate(.01, -.50001)
    assert gate(.01, -.5)
    n = [1, 2, 3, 4, 5, 6, 41]
    offsets = [0, 0, 0, 0, 0, 0, 20.5]
    delta, leave, interval = bootstrap(n, offsets)
    assert delta == 20.5/62 and leave[-1] == 0
    rng = np.random.default_rng(42)
    samples = []
    for counts in rng.multinomial(7, np.ones(7)/7, size=10000):
        passages = [value for size, x, copies in zip(n, offsets, counts)
                    for value in [x/size]*(size*copies)]
        samples.append(sum(passages)/len(passages))
    np.testing.assert_allclose(interval, np.percentile(samples,[2.5,97.5]))


if __name__ == '__main__':
    test()
    print('Grouped weighting and strict improvement threshold passed.')
