"""
Moduł 02. Struktury danych: listy, krotki, słowniki, zbiory.

Cele:
- dobierać strukturę danych do zadania,
- rozumieć różnicę między obiektami modyfikowalnymi i niemodyfikowalnymi,
- stosować wyrażenia listowe (list comprehensions) do prostych przekształceń.
"""

# ---------------------------------------------------------------------------
# 1. Listy: uporządkowane, modyfikowalne
# ---------------------------------------------------------------------------
times = [4.52, 4.31, 4.78, 4.40, 4.65]
print(times[0], times[-1])         # pierwszy i ostatni element
print(times[1:4])                  # wycinek (slice): indeksy 1, 2, 3
print(times[::2])                  # co drugi element
print(len(times), min(times), max(times), sum(times))
print(sum(times) / len(times))     # średnia

times.append(4.47)
times.extend([4.60, 4.33])
times.insert(0, 4.90)
print(times)
times.remove(4.90)                 # usuwa pierwsze wystąpienie wartości
last = times.pop()                 # usuwa i zwraca ostatni element
print(last, times)

print(sorted(times))               # nowa, posortowana lista
print(sorted(times, reverse=True))
times.sort()                       # sortowanie w miejscu
print(times.index(4.40), 4.40 in times)

# Pułapka: przypisanie nie kopiuje listy
a = [1, 2, 3]
b = a
b.append(4)
print(a)                           # [1, 2, 3, 4] - ta sama lista
c = a.copy()
c.append(5)
print(a, c)

# ---------------------------------------------------------------------------
# 2. Krotki: uporządkowane, niemodyfikowalne
# ---------------------------------------------------------------------------
ci = (0.14, 2.91)                  # przedział ufności
low, high = ci                     # rozpakowanie
print(f"szerokość przedziału: {high - low:.2f}")

def mean_and_sd(values):
    n = len(values)
    m = sum(values) / n
    sd = (sum((x - m) ** 2 for x in values) / (n - 1)) ** 0.5
    return m, sd                   # funkcja zwraca krotkę

m, sd = mean_and_sd(times)
print(f"M = {m:.3f}, SD = {sd:.3f}")

# ---------------------------------------------------------------------------
# 3. Słowniki: pary klucz -> wartość
# ---------------------------------------------------------------------------
athlete = {
    "id": 17,
    "sex": "K",
    "age": 24,
    "vo2max": [44.1, 47.3],
}
print(athlete["age"])
print(athlete.get("club", "brak danych"))  # wartość domyślna
athlete["club"] = "B"
athlete["age"] += 1
print(athlete.keys())
print(athlete.values())
for key, value in athlete.items():
    print(f"{key:>7}: {value}")

# Słownik jako tabela przeliczeń / kodowanie zmiennych
sex_codes = {"K": 0, "M": 1}
print(sex_codes[athlete["sex"]])

# Zliczanie kategorii
groups = ["T", "K", "T", "T", "K", "T", "K"]
counts = {}
for g in groups:
    counts[g] = counts.get(g, 0) + 1
print(counts)

from collections import Counter
print(Counter(groups))
print(Counter(groups).most_common(1))

# ---------------------------------------------------------------------------
# 4. Zbiory: unikalne elementy, operacje mnogościowe
# ---------------------------------------------------------------------------
pre_ids = {1, 2, 3, 4, 5, 6}
post_ids = {2, 3, 5, 6, 7}
print("w obu pomiarach:", pre_ids & post_ids)
print("tylko przed:", pre_ids - post_ids)
print("łącznie:", pre_ids | post_ids)
print("różnica symetryczna:", pre_ids ^ post_ids)
print(len(set(groups)), set(groups))

# ---------------------------------------------------------------------------
# 5. Wyrażenia listowe i słownikowe
# ---------------------------------------------------------------------------
speeds = [30 / t for t in times]                  # m/s
print([round(s, 2) for s in speeds])
fast = [t for t in times if t < 4.5]
print(fast)
z = [(t - m) / sd for t in times]                 # standaryzacja
print([f"{v:+.2f}" for v in z])

names = ["vo2max_pre", "vo2max_post", "sprint30_pre"]
print({name: name.upper() for name in names})

# zip łączy kilka sekwencji element po elemencie
pre = [44.1, 39.8, 50.2]
post = [47.3, 40.1, 53.0]
diffs = [b - a for a, b in zip(pre, post)]
print([round(d, 1) for d in diffs])

# enumerate zwraca indeks i element
for i, d in enumerate(diffs, start=1):
    print(f"zawodnik {i}: zmiana {d:+.1f}")

# ---------------------------------------------------------------------------
# 6. Struktury zagnieżdżone: lista słowników (rekordy)
# ---------------------------------------------------------------------------
records = [
    {"id": 1, "group": "T", "pre": 44.1, "post": 47.3},
    {"id": 2, "group": "K", "pre": 39.8, "post": 40.1},
    {"id": 3, "group": "T", "pre": 50.2, "post": 53.0},
    {"id": 4, "group": "K", "pre": 46.0, "post": 45.6},
]
for r in records:
    r["change"] = r["post"] - r["pre"]

by_group = {}
for r in records:
    by_group.setdefault(r["group"], []).append(r["change"])
for g, values in by_group.items():
    print(g, round(sum(values) / len(values), 2))

# Sortowanie rekordów według klucza
print(sorted(records, key=lambda r: r["change"], reverse=True)[0])

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_02.py)
# ---------------------------------------------------------------------------
# 1. Dla listy wyników [12, 15, 11, 19, 15, 14, 22, 15] wyznacz medianę
#    bez używania bibliotek (wskazówka: posortuj listę).
# 2. Na podstawie listy etykiet ["A", "B", "A", "C", "B", "A"] zbuduj słownik
#    częstości względnych (procent obserwacji w każdej kategorii).
# 3. Dane są listy id osób zbadanych w trzech sesjach. Wypisz id osób,
#    które uczestniczyły we wszystkich sesjach, oraz tych, które były tylko
#    na jednej: s1 = [1,2,3,4,5,8], s2 = [2,3,4,6,8], s3 = [1,2,3,8,9].
# 4. Z listy `records` utwórz listę id zawodników, u których zmiana była
#    dodatnia, korzystając z wyrażenia listowego.
# 5. Zamień listę rekordów `records` na słownik kolumn:
#    {"id": [...], "group": [...], "pre": [...], "post": [...]}.
