"""Rozwiązania ćwiczeń z modułu 03."""
import math


def mean(values):
    return sum(values) / len(values)


def sd(values):
    m = mean(values)
    return math.sqrt(sum((x - m) ** 2 for x in values) / (len(values) - 1))


# 1. Kategoria BMI
def bmi_category(mass_kg, height_cm):
    if mass_kg <= 0 or height_cm <= 0:
        raise ValueError("Masa i wzrost muszą być dodatnie.")
    bmi = mass_kg / (height_cm / 100) ** 2
    if bmi < 18.5:
        return "niedowaga"
    if bmi < 25:
        return "norma"
    if bmi < 30:
        return "nadwaga"
    return "otyłość"


print(bmi_category(72.4, 178), bmi_category(95, 175))
try:
    bmi_category(-1, 170)
except ValueError as e:
    print("Błąd:", e)


# 2. Mediana
def median(values):
    s = sorted(values)          # sorted tworzy kopię, oryginał bez zmian
    n = len(s)
    mid = n // 2
    return s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2


data = [5, 1, 4, 2]
print(median(data), median([3, 1, 2]), data)


# 3. Wyniki standaryzowane
def z_scores(values):
    m, s = mean(values), sd(values)
    return [(x - m) / s for x in values]


print([round(z, 2) for z in z_scores([10, 12, 14, 16, 18])])


# 4. Wartości odstające (reguła IQR)
def detect_outliers(values, k=1.5):
    s = sorted(values)
    half = len(s) // 2
    lower = s[:half]
    upper = s[half + 1:] if len(s) % 2 else s[half:]
    q1, q3 = median(lower), median(upper)
    iqr = q3 - q1
    lo, hi = q1 - k * iqr, q3 + k * iqr
    return [x for x in values if x < lo or x > hi]


print(detect_outliers([4.5, 4.4, 4.6, 4.3, 4.7, 4.5, 47.1, 4.4]))

# 5. Najmniejsze n
n = 1
while 1.96 / math.sqrt(n) >= 0.1:
    n += 1
print("n =", n)   # 385
