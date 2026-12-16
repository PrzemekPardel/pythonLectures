import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def cfg(workflow, tmp_path):
    return workflow.Config(output_dir=tmp_path, n_bootstrap=500)


@pytest.fixture
def raw(workflow, cfg):
    return workflow.load_data(cfg.data_file)


def test_load_data_has_expected_columns(workflow, raw):
    assert workflow.EXPECTED_COLUMNS <= set(raw.columns)
    assert raw["id"].is_unique


def test_load_data_rejects_missing_columns(workflow, tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"id": [1, 2]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="Brak kolumn"):
        workflow.load_data(path)


def test_clean_data_normalises_sex_codes(workflow, raw, cfg):
    clean = workflow.clean_data(raw, cfg)
    assert set(clean["sex"]) == {"K", "M"}


def test_clean_data_does_not_modify_input(workflow, raw, cfg):
    before = raw.copy()
    workflow.clean_data(raw, cfg)
    pd.testing.assert_frame_equal(raw, before)


def test_clean_data_removes_implausible_sprint(workflow, raw, cfg):
    clean = workflow.clean_data(raw, cfg)
    assert clean["sprint30_pre"].max() <= cfg.sprint_max_s


def test_clean_data_rejects_unknown_sex(workflow, raw, cfg):
    broken = raw.copy()
    broken.loc[0, "sex"] = "X"
    with pytest.raises(ValueError, match="Nieznane kody płci"):
        workflow.clean_data(broken, cfg)


def test_analysis_is_reproducible(workflow, cfg):
    _, comp1, _ = workflow.run_analysis(cfg)
    _, comp2, _ = workflow.run_analysis(cfg)
    pd.testing.assert_frame_equal(comp1, comp2)


def test_training_effect_is_positive(workflow, cfg):
    _, comparisons, ancovas = workflow.run_analysis(cfg)
    vo2 = ancovas.set_index("outcome").loc["vo2max"]
    assert vo2["ci_low"] > 0
    assert np.all(comparisons["n_training"] > 50)
