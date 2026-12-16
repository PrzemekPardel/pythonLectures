"""
Moduł 04. Pliki, ścieżki, formaty danych i moduły.

Cele:
- posługiwać się ścieżkami niezależnie od systemu operacyjnego (pathlib),
- czytać i zapisywać pliki tekstowe, CSV i JSON bez dodatkowych bibliotek,
- importować moduły i organizować własny kod w pliki.
"""
import csv
import json
import statistics
from datetime import date, datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Ścieżki
# ---------------------------------------------------------------------------
# Ścieżki budujemy względem położenia skryptu, a nie bieżącego katalogu.
# Dzięki temu skrypt działa niezależnie od tego, skąd zostanie uruchomiony.
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

study_file = DATA_DIR / "study.csv"
print(study_file.name, study_file.suffix, study_file.stem)
print(study_file.exists())
print(sorted(p.name for p in DATA_DIR.glob("*.csv")))

# ---------------------------------------------------------------------------
# 2. Pliki tekstowe
# ---------------------------------------------------------------------------
# Konstrukcja "with" zamyka plik automatycznie, także w razie błędu.
notes = OUTPUT_DIR / "notes.txt"
with open(notes, "w", encoding="utf-8") as f:
    f.write("Protokół pomiaru\n")
    f.write(f"Data: {date.today().isoformat()}\n")
    for i in range(1, 4):
        f.write(f"Pomiar {i}: OK\n")

with open(notes, encoding="utf-8") as f:
    for line in f:
        print(line.rstrip())

# Krótsza forma dla małych plików
print(notes.read_text(encoding="utf-8").splitlines()[0])

# ---------------------------------------------------------------------------
# 3. CSV: moduł csv z biblioteki standardowej
# ---------------------------------------------------------------------------
with open(study_file, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

print(len(rows), "wierszy")
print(rows[0])

# Wszystkie wartości są napisami: konwersję trzeba wykonać samodzielnie
vo2_pre = [float(r["vo2max_pre"]) for r in rows]
print(f"średnie VO2max przed: {statistics.mean(vo2_pre):.2f}")
print(f"mediana: {statistics.median(vo2_pre):.2f}")
print(f"SD: {statistics.stdev(vo2_pre):.2f}")

# Zapis podsumowania do CSV
summary = []
for group in ("kontrolna", "treningowa"):
    values = [float(r["vo2max_pre"]) for r in rows if r["group"] == group]
    summary.append({
        "group": group,
        "n": len(values),
        "mean": round(statistics.mean(values), 2),
        "sd": round(statistics.stdev(values), 2),
    })

with open(OUTPUT_DIR / "summary.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["group", "n", "mean", "sd"])
    writer.writeheader()
    writer.writerows(summary)
print(summary)

# ---------------------------------------------------------------------------
# 4. JSON: metadane, konfiguracja, wyniki analiz
# ---------------------------------------------------------------------------
metadata = {
    "study": "Interwencja treningowa 8 tyg.",
    "created": datetime.now().isoformat(timespec="seconds"),
    "variables": {
        "vo2max_pre": "ml/kg/min",
        "sprint30_pre": "s",
    },
    "alpha": 0.05,
    "summary": summary,
}
json_file = OUTPUT_DIR / "metadata.json"
json_file.write_text(json.dumps(metadata, indent=2, ensure_ascii=False),
                     encoding="utf-8")
loaded = json.loads(json_file.read_text(encoding="utf-8"))
print(loaded["variables"]["vo2max_pre"], loaded["alpha"])

# ---------------------------------------------------------------------------
# 5. Daty
# ---------------------------------------------------------------------------
start = date(2026, 3, 2)
end = date(2026, 4, 27)
print("czas interwencji:", (end - start).days, "dni")
print(datetime.strptime("27.04.2026", "%d.%m.%Y").date())
print(start.strftime("%A, %d %B %Y"))

# ---------------------------------------------------------------------------
# 6. Moduły i pakiety
# ---------------------------------------------------------------------------
# Każdy plik .py jest modułem. Własne funkcje warto trzymać w osobnym pliku
# i importować je w skryptach analitycznych. Przykład: plik stats_utils.py
# w tym katalogu.
import stats_utils
from stats_utils import cohens_d, mean_ci

print(stats_utils.__doc__.strip().splitlines()[0])
print(mean_ci([44.1, 47.3, 39.8, 50.2, 46.0]))
print(round(cohens_d([3, 4, 5, 6], [1, 2, 3, 4]), 3))

# Blok if __name__ == "__main__" uruchamia się tylko wtedy, gdy plik jest
# wykonywany bezpośrednio, a nie importowany (zob. stats_utils.py).

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_04.py)
# ---------------------------------------------------------------------------
# 1. Wczytaj data/study.csv modułem csv i policz zawodników w każdym klubie.
# 2. Policz, ile wierszy ma pustą wartość w kolumnie vo2max_post.
# 3. Zapisz do output/club_counts.json słownik {klub: liczba zawodników}.
# 4. Dodaj do stats_utils.py funkcję sem(values) (błąd standardowy średniej)
#    i użyj jej w tym skrypcie.
# 5. Napisz funkcję, która dla zadanego katalogu zwraca listę plików CSV
#    wraz z ich rozmiarem w kilobajtach.
