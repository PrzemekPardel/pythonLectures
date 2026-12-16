"""
Moduł 01. Podstawy języka: typy, operatory, zmienne, formatowanie tekstu.

Cele:
- rozróżniać podstawowe typy danych (int, float, bool, str, None),
- rozumieć ograniczenia arytmetyki zmiennoprzecinkowej,
- formatować wyniki liczbowe tak, jak wymaga tego raport naukowy.
"""
import math

# ---------------------------------------------------------------------------
# 1. Zmienne i typy
# ---------------------------------------------------------------------------
n_participants = 120          # int
mean_vo2 = 47.35              # float
is_randomised = True          # bool
study_name = "Interwencja 8 tyg."  # str
missing = None                # brak wartości

for value in (n_participants, mean_vo2, is_randomised, study_name, missing):
    print(repr(value), "->", type(value).__name__)

# Konwersje typów
print(int("42") + 1)
print(float("3.14") * 2)
print(str(2026) + " r.")
print(int(4.99))      # obcina część ułamkową, nie zaokrągla
print(round(4.99))    # zaokrągla

# ---------------------------------------------------------------------------
# 2. Operatory arytmetyczne
# ---------------------------------------------------------------------------
a, b = 17, 5
print("dodawanie:", a + b)
print("dzielenie:", a / b)          # zawsze float
print("dzielenie całkowite:", a // b)
print("reszta:", a % b)
print("potęga:", a ** 2)
print("pierwiastek:", math.sqrt(a), a ** 0.5)

# ---------------------------------------------------------------------------
# 3. Arytmetyka zmiennoprzecinkowa
# ---------------------------------------------------------------------------
# Liczby float są zapisywane binarnie, dlatego niektóre ułamki dziesiętne
# nie mają dokładnej reprezentacji.
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)                 # False
print(math.isclose(0.1 + 0.2, 0.3))     # True: porównujemy z tolerancją

# Zaokrąglanie w Pythonie stosuje regułę "do parzystej" (banker's rounding)
print(round(0.5), round(1.5), round(2.5))

# Wartości specjalne
print(float("inf"), -math.inf, math.nan)
print(math.nan == math.nan)             # NaN nie jest równe niczemu
print(math.isnan(math.nan))

# ---------------------------------------------------------------------------
# 4. Operatory porównania i logiczne
# ---------------------------------------------------------------------------
p_value = 0.032
alpha = 0.05
print(p_value < alpha)
print(0 < p_value < alpha)              # porównanie łańcuchowe
print(p_value < alpha and is_randomised)
print(not is_randomised or p_value > 0.1)

# Sprawdzanie braku wartości: zawsze "is None", nie "== None"
print(missing is None)

# ---------------------------------------------------------------------------
# 5. Napisy i formatowanie wyników (f-stringi)
# ---------------------------------------------------------------------------
t_stat = 2.18734
df_ = 58
p = 0.03312
ci_low, ci_high = 0.14, 2.91

print(f"t({df_}) = {t_stat:.2f}, p = {p:.3f}")
print(f"95% CI [{ci_low:.2f}; {ci_high:.2f}]")
print(f"Udział: {0.4231:.1%}")
print(f"Notacja naukowa: {0.000012345:.2e}")
print(f"Wyrównanie: |{'VO2max':<10}|{47.3:>8.1f}|")
print(f"Diagnostyka: {t_stat=}")        # wypisuje nazwę i wartość

# Konwencja APA: p < .001 zamiast p = 0.000
def format_p(p):
    """Zwraca wartość p sformatowaną zgodnie z konwencją APA."""
    if p < 0.001:
        return "p < .001"
    return f"p = {p:.3f}".replace("0.", ".", 1)

print(format_p(0.00002), format_p(0.0451))

# Podstawowe metody napisów
label = "  Grupa_Treningowa  "
print(label.strip().lower().replace("_", " "))
print("vo2max_pre".split("_"))
print("_".join(["vo2max", "post"]))
print("vo2max_pre".startswith("vo2"), "vo2max_pre".endswith("_post"))

# ---------------------------------------------------------------------------
# 6. Moduł math
# ---------------------------------------------------------------------------
print(math.pi, math.e)
print(math.log(100, 10), math.log10(100), math.log(math.e))
print(math.exp(1))
print(math.factorial(5), math.comb(10, 3))   # silnia, symbol Newtona

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_01.py)
# ---------------------------------------------------------------------------
# 1. Zawodnik ma masę 72.4 kg i wzrost 178 cm. Oblicz BMI i wypisz je
#    z dokładnością do jednego miejsca po przecinku.
# 2. Przelicz czas 4.37 s na 30 m na prędkość w km/h (dwa miejsca po przecinku).
# 3. Napisz wyrażenie logiczne, które jest prawdziwe, gdy wiek mieści się
#    w przedziale [18, 35] i zawodnik nie jest kontuzjowany.
# 4. Sprawdź, czy 0.1 * 3 jest równe 0.3. Wyjaśnij wynik i wykonaj
#    poprawne porównanie.
# 5. Wypisz wynik testu chi-kwadrat w formacie:
#    chi2(2) = 7.81, p = .020   (dla chi2 = 7.8146, df = 2, p = 0.02012).
