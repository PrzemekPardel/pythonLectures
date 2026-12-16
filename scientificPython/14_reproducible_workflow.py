"""
Moduł 14. Powtarzalny przepływ pracy analitycznej.

Cele:
- zorganizować analizę jako ciąg funkcji: wczytanie -> czyszczenie ->
  analiza -> raport,
- zapewnić powtarzalność (ziarno losowania, wersje pakietów, ścieżki),
- zapisywać wyniki w formatach gotowych do publikacji,
- testować własny kod (pytest).

Ten plik jest wzorcem skryptu analitycznego. Uruchomienie:
    python 14_reproducible_workflow.py
Testy:
    pytest tests/
"""
import json
import logging
import platform
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

# ---------------------------------------------------------------------------
# Konfiguracja: wszystkie parametry w jednym miejscu
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Config:
    data_file: Path = Path(__file__).resolve().parent / "data" / "study.csv"
    output_dir: Path = Path(__file__).resolve().parent / "output" / "analysis"
    seed: int = 2026
    alpha: float = 0.05
    n_bootstrap: int = 5000
    sprint_max_s: float = 7.0       # górna granica wiarygodnego czasu 30 m


logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s",
                    datefmt="%H:%M:%S")
log = logging.getLogger("analysis")


# ---------------------------------------------------------------------------
# Etap 1: wczytanie i walidacja
# ---------------------------------------------------------------------------
EXPECTED_COLUMNS = {"id", "sex", "age", "club", "group", "height_cm",
                    "mass_kg", "vo2max_pre", "vo2max_post", "sprint30_pre",
                    "sprint30_post", "sessions", "injury"}


def load_data(path):
    df = pd.read_csv(path)
    missing = EXPECTED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Brak kolumn w pliku: {sorted(missing)}")
    if df["id"].duplicated().any():
        raise ValueError("Identyfikatory zawodników nie są unikalne.")
    log.info("Wczytano %d wierszy z %s", len(df), path.name)
    return df


# ---------------------------------------------------------------------------
# Etap 2: czyszczenie (funkcja czysta: nie modyfikuje danych wejściowych)
# ---------------------------------------------------------------------------
def clean_data(df, cfg):
    out = df.copy()
    out["sex"] = out["sex"].str.strip().str.upper()
    invalid_sex = ~out["sex"].isin(["K", "M"])
    if invalid_sex.any():
        raise ValueError(f"Nieznane kody płci: {out.loc[invalid_sex, 'sex'].unique()}")

    bad_sprint = out["sprint30_pre"] > cfg.sprint_max_s
    log.info("Usunięto %d nieprawdopodobnych czasów sprintu", bad_sprint.sum())
    out.loc[bad_sprint, "sprint30_pre"] = np.nan

    out["group"] = pd.Categorical(out["group"],
                                  categories=["kontrolna", "treningowa"])
    out["vo2_change"] = out["vo2max_post"] - out["vo2max_pre"]
    out["sprint_change"] = out["sprint30_post"] - out["sprint30_pre"]
    return out


# ---------------------------------------------------------------------------
# Etap 3: analiza
# ---------------------------------------------------------------------------
def compare_groups(df, outcome, cfg, rng):
    a = df.loc[df["group"] == "treningowa", outcome].dropna().to_numpy()
    b = df.loc[df["group"] == "kontrolna", outcome].dropna().to_numpy()
    t = stats.ttest_ind(a, b, equal_var=False)
    pooled_sd = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
                        / (len(a) + len(b) - 2))
    boot = stats.bootstrap((a, b), lambda x, y: x.mean() - y.mean(),
                           n_resamples=cfg.n_bootstrap, random_state=rng)
    return {
        "outcome": outcome,
        "n_training": len(a),
        "n_control": len(b),
        "mean_training": a.mean(),
        "mean_control": b.mean(),
        "difference": a.mean() - b.mean(),
        "ci_low": boot.confidence_interval.low,
        "ci_high": boot.confidence_interval.high,
        "t": t.statistic,
        "df": t.df,
        "p": t.pvalue,
        "cohens_d": (a.mean() - b.mean()) / pooled_sd,
    }


def ancova(df, outcome):
    model = smf.ols(f"{outcome}_post ~ {outcome}_pre + group", data=df).fit()
    term = "group[T.treningowa]"
    ci = model.conf_int().loc[term]
    return {"outcome": outcome, "effect": model.params[term],
            "ci_low": ci[0], "ci_high": ci[1], "p": model.pvalues[term],
            "n": int(model.nobs)}


def run_analysis(cfg):
    rng = np.random.default_rng(cfg.seed)
    df = clean_data(load_data(cfg.data_file), cfg)
    comparisons = pd.DataFrame([compare_groups(df, v, cfg, rng)
                                for v in ("vo2_change", "sprint_change")])
    ancovas = pd.DataFrame([ancova(df, v) for v in ("vo2max", "sprint30")])
    return df, comparisons, ancovas


# ---------------------------------------------------------------------------
# Etap 4: zapis wyników i metadanych
# ---------------------------------------------------------------------------
def session_info():
    packages = ["numpy", "pandas", "scipy", "statsmodels", "matplotlib"]
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "packages": {p: version(p) for p in packages},
        "run_at": datetime.now().isoformat(timespec="seconds"),
    }


def save_results(comparisons, ancovas, cfg):
    cfg.output_dir.mkdir(parents=True, exist_ok=True)
    comparisons.round(4).to_csv(cfg.output_dir / "group_comparisons.csv", index=False)
    ancovas.round(4).to_csv(cfg.output_dir / "ancova.csv", index=False)

    # Tabela w formacie LaTeX (do wklejenia w manuskrypt)
    latex = (ancovas.rename(columns={"outcome": "Zmienna", "effect": "Efekt",
                                     "ci_low": "CI dolny", "ci_high": "CI górny",
                                     "p": "p", "n": "n"})
             .to_latex(index=False, float_format="%.3f"))
    (cfg.output_dir / "ancova.tex").write_text(latex, encoding="utf-8")

    meta = {"config": {k: str(v) for k, v in asdict(cfg).items()},
            "session": session_info()}
    (cfg.output_dir / "run_info.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    log.info("Wyniki zapisano w %s", cfg.output_dir)


def main():
    cfg = Config()
    _, comparisons, ancovas = run_analysis(cfg)
    for table in (comparisons, ancovas):
        shown = table.assign(p=table["p"].map("{:.2e}".format))
        print(shown.round(3).to_string(index=False))
    save_results(comparisons, ancovas, cfg)


if __name__ == "__main__":
    main()

# ---------------------------------------------------------------------------
# Dobre praktyki (lista kontrolna)
# ---------------------------------------------------------------------------
# - Dane surowe są tylko do odczytu; wszystkie zmiany wykonuje kod.
# - Każdy projekt ma własne środowisko wirtualne i plik requirements.txt
#   (lub environment.yml) z wersjami pakietów.
# - Ścieżki są względne wobec katalogu projektu (pathlib), nigdy absolutne.
# - Losowość jest kontrolowana jednym generatorem z zapisanym ziarnem.
# - Kod jest w systemie kontroli wersji (git), dane wrażliwe nie.
# - Funkcje są krótkie, mają jedną odpowiedzialność i testy.
# - Decyzje analityczne (wykluczenia, transformacje) są opisane w kodzie
#   i najlepiej zaplanowane przed analizą (preregistracja).
#
# ĆWICZENIA (rozwiązania: solutions/sol_14.py)
# 1. Dodaj do Config parametr min_sessions i wyklucz z analizy porównawczej
#    zawodników grupy treningowej, którzy odbyli mniej sesji (analiza
#    per protocol). Porównaj wyniki z analizą wszystkich zawodników.
# 2. Dodaj do tests/test_workflow.py test sprawdzający, że clean_data
#    zgłasza ValueError dla nieznanego kodu płci.
# 3. Dodaj do run_analysis porównanie odsetka kontuzji (test Fishera)
#    i zapisz wynik do osobnego pliku CSV.
