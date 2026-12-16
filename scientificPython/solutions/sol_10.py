"""Rozwiązania ćwiczeń z modułu 10."""
import numpy as np
from scipy import stats

# 1. Wzrost kobiet ~ N(167, 6.5)
h = stats.norm(167, 6.5)
print(f"P(wzrost > 180) = {h.sf(180):.4f}")
print(f"górne 5%: powyżej {h.ppf(0.95):.1f} cm")

# 2. Co najmniej 6 kontuzji wśród 25 zawodników przy p = 0.12
print(f"P(X >= 6) = {stats.binom.sf(5, 25, 0.12):.4f}")

# 3. Pokrycie CI dla małej próby z rozkładu skośnego
rng = np.random.default_rng(3)
n, reps, true_mean = 5, 20_000, 1.0
x = rng.exponential(1.0, size=(reps, n))
m = x.mean(axis=1)
se = x.std(axis=1, ddof=1) / np.sqrt(n)
t = stats.t.ppf(0.975, n - 1)
coverage = np.mean((m - t * se <= true_mean) & (true_mean <= m + t * se))
print(f"pokrycie dla n = 5: {coverage:.3f}")
# Pokrycie jest wyraźnie niższe od 95%: przy małej próbie ze skośnej
# populacji przybliżenie rozkładem t nie jest wystarczające.

# 4. Wartość p dla chi2 = 9.2, df = 3
print(f"p = {stats.chi2.sf(9.2, 3):.4f}")
