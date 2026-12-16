"""Rozwiązania ćwiczeń z modułu 02."""

# 1. Mediana bez bibliotek
scores = [12, 15, 11, 19, 15, 14, 22, 15]
s = sorted(scores)
n = len(s)
mid = n // 2
median = s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2
print("mediana:", median)

# 2. Częstości względne
labels = ["A", "B", "A", "C", "B", "A"]
counts = {}
for lab in labels:
    counts[lab] = counts.get(lab, 0) + 1
rel = {k: round(100 * v / len(labels), 1) for k, v in counts.items()}
print(rel)

# 3. Obecność w sesjach
s1, s2, s3 = {1, 2, 3, 4, 5, 8}, {2, 3, 4, 6, 8}, {1, 2, 3, 8, 9}
print("we wszystkich:", sorted(s1 & s2 & s3))
all_ids = s1 | s2 | s3
only_one = [i for i in sorted(all_ids) if (i in s1) + (i in s2) + (i in s3) == 1]
print("tylko w jednej:", only_one)

# 4. i 5. Rekordy
records = [
    {"id": 1, "group": "T", "pre": 44.1, "post": 47.3},
    {"id": 2, "group": "K", "pre": 39.8, "post": 40.1},
    {"id": 3, "group": "T", "pre": 50.2, "post": 53.0},
    {"id": 4, "group": "K", "pre": 46.0, "post": 45.6},
]
improved = [r["id"] for r in records if r["post"] - r["pre"] > 0]
print("poprawa:", improved)

columns = {key: [r[key] for r in records] for key in records[0]}
print(columns)
