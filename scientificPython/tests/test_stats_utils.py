import math

import numpy as np
import pytest
from scipy import stats

from stats_utils import cohens_d, format_p, hedges_g, mean_ci


def test_mean_ci_matches_scipy():
    data = [44.1, 47.3, 39.8, 50.2, 46.0, 42.7]
    m, low, high = mean_ci(data)
    ci = stats.t.interval(0.95, len(data) - 1, loc=np.mean(data),
                          scale=stats.sem(data))
    assert math.isclose(m, np.mean(data))
    assert math.isclose(low, ci[0]) and math.isclose(high, ci[1])


def test_mean_ci_requires_two_values():
    with pytest.raises(ValueError):
        mean_ci([1.0])


def test_cohens_d_known_value():
    # Średnie różnią się o 2, wspólne SD = sqrt(5/3)
    assert math.isclose(cohens_d([3, 4, 5, 6], [1, 2, 3, 4]),
                        2 / math.sqrt(5 / 3))


def test_cohens_d_is_antisymmetric():
    x, y = [1, 3, 5, 7], [2, 2, 3, 4]
    assert math.isclose(cohens_d(x, y), -cohens_d(y, x))


def test_hedges_g_is_smaller_than_d():
    x, y = [3, 4, 5, 6], [1, 2, 3, 4]
    assert abs(hedges_g(x, y)) < abs(cohens_d(x, y))


@pytest.mark.parametrize("p, expected", [
    (0.0004, "p < .001"),
    (0.0312, "p = .031"),
    (0.5, "p = .500"),
])
def test_format_p(p, expected):
    assert format_p(p) == expected
