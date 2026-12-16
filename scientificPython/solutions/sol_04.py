"""Rozwiązania ćwiczeń z modułu 04."""
import csv
import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

with open(DATA_DIR / "study.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

# 1. Liczba zawodników w klubach
club_counts = {}
for r in rows:
    club_counts[r["club"]] = club_counts.get(r["club"], 0) + 1
print(dict(sorted(club_counts.items())))

# 2. Puste wartości vo2max_post
print("braki vo2max_post:", sum(1 for r in rows if r["vo2max_post"] == ""))

# 3. Zapis do JSON
(OUTPUT_DIR / "club_counts.json").write_text(
    json.dumps(club_counts, indent=2), encoding="utf-8")


# 4. Błąd standardowy średniej (tę funkcję można przenieść do stats_utils.py)
def sem(values):
    n = len(values)
    m = sum(values) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in values) / (n - 1))
    return sd / math.sqrt(n)


vo2 = [float(r["vo2max_pre"]) for r in rows]
print(f"SEM VO2max = {sem(vo2):.3f}")


# 5. Pliki CSV z rozmiarem
def list_csv(directory):
    return [(p.name, round(p.stat().st_size / 1024, 1))
            for p in sorted(Path(directory).glob("*.csv"))]


print(list_csv(DATA_DIR))
