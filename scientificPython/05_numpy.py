"""
Moduł 05. NumPy: obliczenia na tablicach.

Cele:
- tworzyć tablice i rozumieć ich kształt (shape) oraz typ (dtype),
- wykonywać obliczenia wektorowe zamiast pętli,
- stosować indeksowanie logiczne, agregacje wzdłuż osi i broadcasting,
- generować liczby losowe w sposób powtarzalny.
"""
import numpy as np

# ---------------------------------------------------------------------------
# 1. Tworzenie tablic
# ---------------------------------------------------------------------------
x = np.array([4.52, 4.31, 4.78, 4.40, 4.65])
print(x, x.dtype, x.shape, x.ndim, x.size)

print(np.zeros(3), np.ones((2, 3)))
print(np.arange(0, 1, 0.25))           # krok
print(np.linspace(0, 1, 5))            # liczba punktów
print(np.full(4, np.nan))
print(np.eye(3))

# Tablica dwuwymiarowa: wiersze = zawodnicy, kolumny = pomiary
m = np.array([
    [44.1, 45.0, 47.3],
    [39.8, 40.2, 40.1],
    [50.2, 51.9, 53.0],
    [46.0, 45.1, 45.6],
])
print(m.shape)                          # (4, 3)
print(m[0], m[:, 0], m[1, 2])           # wiersz, kolumna, element
print(m[1:3, 1:])                       # wycinek 2D
print(m.T.shape)                        # transpozycja
print(m.reshape(2, 6))
print(m.ravel())                        # spłaszczenie

# ---------------------------------------------------------------------------
# 2. Operacje wektorowe
# ---------------------------------------------------------------------------
speed = 30 / x                          # działanie na każdym elemencie
print(speed.round(2))
print(x * 1000)                         # sekundy -> milisekundy
print(np.log(x), np.sqrt(x))

pre = m[:, 0]
post = m[:, 2]
change = post - pre
pct_change = 100 * change / pre
print(change, pct_change.round(1))

# Porównanie wydajności: pętla vs wektoryzacja
big = np.random.default_rng(0).normal(size=1_000_000)
squares_loop = [v ** 2 for v in big[:5]]
squares_vec = big ** 2                  # dla milionów elementów wielokrotnie szybciej
print(np.allclose(squares_loop, squares_vec[:5]))

# ---------------------------------------------------------------------------
# 3. Agregacje i osie
# ---------------------------------------------------------------------------
print(m.mean(), m.std(ddof=1))         # cała tablica
print(m.mean(axis=0))                   # średnia każdej kolumny (pomiaru)
print(m.mean(axis=1))                   # średnia każdego wiersza (zawodnika)
print(m.min(axis=0), m.max(axis=1))
print(np.median(m, axis=0))
print(np.percentile(pre, [25, 50, 75]))
print(np.argmax(change), np.argsort(pre))
print(np.cumsum([1, 2, 3, 4]))
print(np.corrcoef(pre, post)[0, 1])

# UWAGA: np.std domyślnie liczy odchylenie populacyjne (ddof=0).
# Dla próby należy podać ddof=1, aby uzyskać estymator zgodny z pandas i R.
print(np.std(pre), np.std(pre, ddof=1))

# ---------------------------------------------------------------------------
# 4. Indeksowanie logiczne
# ---------------------------------------------------------------------------
mask = change > 0
print(mask, change[mask])
print(mask.sum(), mask.mean())          # liczba i odsetek True
print(pre[(pre > 40) & (pre < 50)])     # & zamiast and, nawiasy obowiązkowe
print(np.where(change > 0, "poprawa", "brak poprawy"))

y = np.array([4.5, np.nan, 4.7, 4.4])
print(np.mean(y), np.nanmean(y))        # NaN "zaraża" zwykłe agregacje
print(np.isnan(y), y[~np.isnan(y)])

# ---------------------------------------------------------------------------
# 5. Broadcasting
# ---------------------------------------------------------------------------
# Odejmowanie średnich kolumn od każdego wiersza: (4, 3) - (3,) -> (4, 3)
centered = m - m.mean(axis=0)
z = centered / m.std(axis=0, ddof=1)
print(z.round(2))
print(z.mean(axis=0).round(10))         # ~0 w każdej kolumnie

# Normalizacja wierszy: kształt (4, 1) rozciąga się na kolumny
row_means = m.mean(axis=1, keepdims=True)
print((m / row_means).round(3))

# ---------------------------------------------------------------------------
# 6. Liczby losowe
# ---------------------------------------------------------------------------
# Generator z ustalonym ziarnem zapewnia powtarzalność wyników.
rng = np.random.default_rng(seed=42)
print(rng.normal(loc=45, scale=5, size=5).round(1))
print(rng.uniform(0, 1, size=3).round(3))
print(rng.integers(1, 7, size=10))      # rzut kostką
print(rng.binomial(n=10, p=0.3, size=5))
print(rng.choice(["A", "B", "C"], size=6, p=[0.5, 0.3, 0.2]))
print(rng.permutation(10))

# Losowy przydział do grup (randomizacja)
ids = np.arange(1, 21)
shuffled = rng.permutation(ids)
group_t, group_k = shuffled[:10], shuffled[10:]
print(sorted(group_t), sorted(group_k))

# Prawo wielkich liczb: średnia z próby zbliża się do wartości oczekiwanej
for n in (10, 100, 10_000, 1_000_000):
    print(n, rng.normal(45, 5, n).mean().round(3))

# ---------------------------------------------------------------------------
# 7. Algebra liniowa: metoda najmniejszych kwadratów
# ---------------------------------------------------------------------------
# y = b0 + b1 * x, rozwiązanie równań normalnych
x_lin = np.array([1, 2, 3, 4, 5], dtype=float)
y_lin = np.array([2.1, 3.9, 6.2, 7.8, 10.1])
X = np.column_stack([np.ones_like(x_lin), x_lin])
beta = np.linalg.solve(X.T @ X, X.T @ y_lin)
print("b0, b1 =", beta.round(3))
beta_lstsq, *_ = np.linalg.lstsq(X, y_lin, rcond=None)
print(np.allclose(beta, beta_lstsq))

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_05.py)
# ---------------------------------------------------------------------------
# 1. Wygeneruj (rng z ziarnem 1) macierz 50 x 4 z rozkładu N(100, 15).
#    Oblicz średnią i SD (ddof=1) każdej kolumny.
# 2. Wystandaryzuj kolumny tej macierzy i sprawdź, że średnie wynoszą 0,
#    a odchylenia standardowe 1.
# 3. Policz, jaki odsetek wszystkich wartości przekracza 130.
# 4. Zastąp wartości poniżej 70 przez NaN i oblicz średnie kolumn
#    z pominięciem braków.
# 5. Zasymuluj 10 000 rzutów dwiema kostkami. Oszacuj prawdopodobieństwo,
#    że suma oczek wynosi 7, i porównaj z wartością teoretyczną 1/6.
