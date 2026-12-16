"""Rozwiązania ćwiczeń z modułu 05."""
import numpy as np

rng = np.random.default_rng(1)

# 1. Macierz 50 x 4
m = rng.normal(100, 15, size=(50, 4))
print("średnie:", m.mean(axis=0).round(2))
print("SD:", m.std(axis=0, ddof=1).round(2))

# 2. Standaryzacja kolumn
z = (m - m.mean(axis=0)) / m.std(axis=0, ddof=1)
print(np.allclose(z.mean(axis=0), 0), np.allclose(z.std(axis=0, ddof=1), 1))

# 3. Odsetek wartości > 130
print(f"{(m > 130).mean():.1%}")

# 4. NaN poniżej 70
m_nan = np.where(m < 70, np.nan, m)
print("braki:", np.isnan(m_nan).sum())
print("średnie bez braków:", np.nanmean(m_nan, axis=0).round(2))

# 5. Dwie kostki
dice = rng.integers(1, 7, size=(10_000, 2))
p7 = (dice.sum(axis=1) == 7).mean()
print(f"P(suma = 7) ≈ {p7:.4f}, teoretycznie {1 / 6:.4f}")
