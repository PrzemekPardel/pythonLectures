"""
Zbiór pomocniczych funkcji statystycznych używanych w kursie.

Moduł pokazuje, jak wydzielić wielokrotnie używany kod do osobnego pliku.
Funkcje są przetestowane w tests/test_stats_utils.py.
"""
import math

from scipy import stats


def mean_ci(values, confidence=0.95):
    """
    Średnia i przedział ufności oparty na rozkładzie t-Studenta.

    Returns
    -------
    tuple (mean, lower, upper)
    """
    n = len(values)
    if n < 2:
        raise ValueError("Potrzebne są co najmniej dwie obserwacje.")
    m = sum(values) / n
    s = math.sqrt(sum((x - m) ** 2 for x in values) / (n - 1))
    t_crit = stats.t.ppf((1 + confidence) / 2, df=n - 1)
    half_width = t_crit * s / math.sqrt(n)
    return m, m - half_width, m + half_width


def cohens_d(x, y):
    """d Cohena dla dwóch prób niezależnych (łączone odchylenie standardowe)."""
    nx, ny = len(x), len(y)
    mx, my = sum(x) / nx, sum(y) / ny
    vx = sum((v - mx) ** 2 for v in x) / (nx - 1)
    vy = sum((v - my) ** 2 for v in y) / (ny - 1)
    pooled = math.sqrt(((nx - 1) * vx + (ny - 1) * vy) / (nx + ny - 2))
    return (mx - my) / pooled


def hedges_g(x, y):
    """g Hedgesa: d Cohena z poprawką na małą próbę."""
    n = len(x) + len(y)
    correction = 1 - 3 / (4 * n - 9)
    return cohens_d(x, y) * correction


def format_p(p):
    """Wartość p w konwencji APA (bez zera wiodącego, p < .001)."""
    if p < 0.001:
        return "p < .001"
    return "p = " + f"{p:.3f}".lstrip("0")


if __name__ == "__main__":
    print(mean_ci([1, 2, 3, 4, 5]))
    print(format_p(0.0004), format_p(0.0312))
