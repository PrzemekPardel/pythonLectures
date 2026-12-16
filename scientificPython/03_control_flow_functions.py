"""
Moduł 03. Instrukcje sterujące, funkcje i obsługa wyjątków.

Cele:
- pisać czytelne warunki i pętle,
- tworzyć funkcje z dokumentacją, argumentami domyślnymi i walidacją danych,
- obsługiwać błędy w sposób kontrolowany.
"""
import math

# ---------------------------------------------------------------------------
# 1. Instrukcje warunkowe
# ---------------------------------------------------------------------------
def interpret_cohens_d(d):
    """Słowna interpretacja wielkości efektu d Cohena (Cohen, 1988)."""
    d = abs(d)
    if d < 0.2:
        return "pomijalny"
    elif d < 0.5:
        return "mały"
    elif d < 0.8:
        return "średni"
    else:
        return "duży"

for d in (0.1, -0.35, 0.6, 1.2):
    print(d, interpret_cohens_d(d))

# Wyrażenie warunkowe w jednej linii
p = 0.07
decision = "odrzucamy H0" if p < 0.05 else "brak podstaw do odrzucenia H0"
print(decision)

# ---------------------------------------------------------------------------
# 2. Pętle
# ---------------------------------------------------------------------------
for i in range(3):
    print("pomiar", i + 1)

# Pętla while: iteracja do osiągnięcia zbieżności (metoda Newtona dla sqrt)
x, target = 10.0, 2.0
iteration = 0
while abs(x * x - target) > 1e-12:
    x = 0.5 * (x + target / x)
    iteration += 1
print(f"sqrt(2) ≈ {x:.12f} po {iteration} iteracjach")

# break i continue
values = [4.5, 4.4, -1.0, 4.6, 47.1, 4.3]
clean = []
for v in values:
    if v < 0:
        continue            # pomijamy wartość niepoprawną
    if v > 20:
        print("Wartość nierealna:", v, "- przerywam kontrolę")
        break
    clean.append(v)
print(clean)

# ---------------------------------------------------------------------------
# 3. Funkcje
# ---------------------------------------------------------------------------
def mean(values):
    """Średnia arytmetyczna."""
    return sum(values) / len(values)


def variance(values, ddof=1):
    """
    Wariancja z próby.

    Parameters
    ----------
    values : sekwencja liczb
    ddof : int
        Liczba stopni swobody odejmowana w mianowniku
        (1 - estymator nieobciążony, 0 - wariancja populacji).
    """
    n = len(values)
    if n - ddof <= 0:
        raise ValueError("Za mało obserwacji do obliczenia wariancji.")
    m = mean(values)
    return sum((x - m) ** 2 for x in values) / (n - ddof)


def sd(values, ddof=1):
    return math.sqrt(variance(values, ddof))


def cohens_d(x, y):
    """d Cohena dla dwóch niezależnych prób z łączonym odchyleniem."""
    nx, ny = len(x), len(y)
    pooled = math.sqrt(((nx - 1) * variance(x) + (ny - 1) * variance(y))
                       / (nx + ny - 2))
    return (mean(x) - mean(y)) / pooled


training = [3.1, 2.4, 4.0, 3.5, 2.9, 3.8]
control = [0.2, 0.9, -0.4, 0.6, 1.1, 0.0]
print(f"M = {mean(training):.2f}, SD = {sd(training):.2f}")
print(f"wariancja populacji: {variance(training, ddof=0):.3f}")
d = cohens_d(training, control)
print(f"d = {d:.2f} ({interpret_cohens_d(d)})")

# Argumenty nazwane poprawiają czytelność wywołań
print(variance(values=training, ddof=0))

# Zmienna liczba argumentów
def describe(*values, decimals=2):
    return f"n = {len(values)}, M = {round(mean(values), decimals)}"

print(describe(1, 2, 3, 4))
print(describe(*training, decimals=3))

# Pułapka: modyfikowalna wartość domyślna
def add_measurement_wrong(value, log=[]):
    log.append(value)
    return log

def add_measurement(value, log=None):
    if log is None:
        log = []
    log.append(value)
    return log

print(add_measurement_wrong(1), add_measurement_wrong(2))  # [1, 2] !
print(add_measurement(1), add_measurement(2))

# ---------------------------------------------------------------------------
# 4. Funkcje anonimowe (lambda) i funkcje jako argumenty
# ---------------------------------------------------------------------------
athletes = [("Ala", 4.52), ("Ola", 4.31), ("Ewa", 4.78)]
print(sorted(athletes, key=lambda a: a[1]))

def apply_to_all(func, data):
    return [func(x) for x in data]

print(apply_to_all(math.log, [1, math.e, 10]))
print(list(map(lambda t: round(30 / t, 2), [4.5, 4.3])))
print(list(filter(lambda t: t < 4.5, [4.5, 4.3, 4.7, 4.1])))

# ---------------------------------------------------------------------------
# 5. Wyjątki
# ---------------------------------------------------------------------------
raw = ["4.52", "4,31", "brak", "", "4.78"]
parsed = []
for item in raw:
    try:
        parsed.append(float(item.replace(",", ".")))
    except ValueError:
        parsed.append(math.nan)
print(parsed)

try:
    variance([5.0])
except ValueError as err:
    print("Błąd:", err)

def safe_ratio(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        return math.nan
    else:
        return result          # wykonywane, gdy nie było wyjątku
    finally:
        pass                   # wykonywane zawsze (np. zamknięcie zasobów)

print(safe_ratio(1, 0), safe_ratio(3, 4))

# Asercje: szybka kontrola założeń w trakcie pracy
probabilities = [0.2, 0.5, 0.3]
assert math.isclose(sum(probabilities), 1.0), "Prawdopodobieństwa nie sumują się do 1"

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_03.py)
# ---------------------------------------------------------------------------
# 1. Napisz funkcję bmi_category(mass_kg, height_cm), która zwraca kategorię
#    BMI według WHO: niedowaga (<18.5), norma (<25), nadwaga (<30), otyłość.
#    Funkcja ma zgłaszać ValueError dla wartości niedodatnich.
# 2. Napisz funkcję median(values), która działa dla parzystej i nieparzystej
#    liczby obserwacji i nie modyfikuje listy wejściowej.
# 3. Napisz funkcję z_scores(values), która zwraca listę wyników
#    standaryzowanych (użyj funkcji mean i sd z tego modułu).
# 4. Napisz funkcję detect_outliers(values, k=1.5) zwracającą wartości poza
#    przedziałem [Q1 - k*IQR, Q3 + k*IQR]. Kwartyle wyznacz jako mediany
#    dolnej i górnej połowy posortowanych danych.
# 5. Za pomocą pętli while znajdź najmniejsze n, dla którego 1.96 / sqrt(n)
#    jest mniejsze od 0.1 (połowa szerokości 95% CI dla SD = 1).
