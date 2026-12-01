"""Basic tests for MATTERX. Run from the project folder with:  pytest"""
import numpy as np
import pandas as pd
import pytest

from src.chart import bubble_sizes, selected_name_from_event
from src.data_loader import (
    COL_CATEGORY, COL_DENSITY, COL_MODULUS, COL_NAME, COL_STRENGTH, DataError,
    check_dataset, clean_materials, load_materials, missing_value_report,
)
from src.filtering import (
    add_derived_properties, flag_matches, in_range, matching_materials, search_materials,
    sort_materials, validate_range, validate_ranges,
)


@pytest.fixture
def small():
    """A tiny hand-made dataset so the expected answers are easy to check."""
    return pd.DataFrame({
        COL_NAME: ["Light", "Mid", "Heavy", "NoModulus", "NoStrength"],
        COL_CATEGORY: ["Polymer", "Metal", "Metal", "Ceramic", "Ceramic"],
        COL_DENSITY: [1000.0, 3000.0, 8000.0, 2000.0, 3000.0],
        COL_MODULUS: [2.0, 70.0, 200.0, np.nan, 400.0],
        COL_STRENGTH: [50.0, 300.0, 500.0, 100.0, np.nan],
    })


# ---------------------------------------------------------------- range filtering
def test_material_inside_both_ranges_matches(small):
    result = flag_matches(small, (2500, 3500), (50, 100))
    assert result.loc[result[COL_NAME] == "Mid", "matches"].item()


def test_must_satisfy_both_ranges(small):
    # "Heavy" is inside the modulus range but outside the density range.
    names = matching_materials(small, (500, 3500), (100, 300))[COL_NAME].tolist()
    assert "Heavy" not in names


def test_limits_are_inclusive(small):
    names = matching_materials(small, (3000, 3000), (70, 70))[COL_NAME].tolist()
    assert names == ["Mid"]


def test_no_matches_returns_empty_table(small):
    assert matching_materials(small, (20000, 30000), (1, 2)).empty


def test_in_range_returns_booleans():
    out = in_range(pd.Series([1.0, 5.0, 10.0]), 2, 10)
    assert out.tolist() == [False, True, True]


# --------------------------------------------------------------------- validation
def test_valid_range_has_no_errors():
    assert validate_range("Density", 100, 5000) == []


def test_min_greater_than_max_is_rejected():
    errors = validate_range("Density", 5000, 100)
    assert len(errors) == 1 and "cannot be greater" in errors[0]


def test_negative_values_are_rejected():
    assert validate_range("Density", -5, 100)


def test_none_and_nan_are_rejected():
    assert validate_range("Density", None, 100)
    assert validate_range("Density", 10, float("nan"))


def test_text_is_rejected():
    assert validate_range("Density", "abc", 100)


def test_equal_min_and_max_is_allowed():
    assert validate_range("Density", 100, 100) == []


def test_validate_ranges_checks_both_properties():
    errors = validate_ranges((10, 5), (20, 1))
    assert len(errors) == 2


# ------------------------------------------------------------------- missing data
def test_missing_modulus_never_matches(small):
    names = matching_materials(small, (0, 100000), (0, 100000))[COL_NAME].tolist()
    assert "NoModulus" not in names


def test_missing_strength_can_still_match(small):
    names = matching_materials(small, (2500, 3500), (300, 500))[COL_NAME].tolist()
    assert "NoStrength" in names


def test_missing_values_are_not_filled_with_zero(small):
    cleaned = clean_materials(small)
    assert pd.isna(cleaned.loc[cleaned[COL_NAME] == "NoStrength", COL_STRENGTH]).item()


def test_text_in_numeric_column_becomes_missing():
    raw = pd.DataFrame({COL_NAME: ["A"], COL_CATEGORY: ["Metal"], COL_DENSITY: ["n/a"],
                        COL_MODULUS: [10], COL_STRENGTH: [""]})
    cleaned = clean_materials(raw)
    assert pd.isna(cleaned[COL_DENSITY]).all() and pd.isna(cleaned[COL_STRENGTH]).all()


def test_missing_value_report_counts(small):
    report = missing_value_report(small).set_index("Property")["Missing"]
    assert report["Young's modulus (GPa)"] == 1
    assert report["Tensile strength (MPa)"] == 1


def test_missing_strength_gets_fixed_small_bubble_not_zero():
    sizes = bubble_sizes(pd.Series([100.0, np.nan, 400.0]))
    assert sizes[1] > 0 and sizes[2] > sizes[0]


def test_derived_properties_stay_missing_when_input_missing(small):
    out = add_derived_properties(small)
    assert pd.isna(out.loc[out[COL_NAME] == "NoStrength", "specific_strength_kNm_kg"]).item()
    mid = out[out[COL_NAME] == "Mid"].iloc[0]
    assert mid["specific_stiffness_MJ_kg"] == pytest.approx(70 * 1000 / 3000)


# ---------------------------------------------------------------- search and sort
def test_search_is_case_insensitive(small):
    assert search_materials(small, "MID")[COL_NAME].tolist() == ["Mid"]


def test_empty_search_returns_everything(small):
    assert len(search_materials(small, "  ")) == len(small)


def test_sort_puts_missing_values_last(small):
    ordered = sort_materials(small, COL_STRENGTH, ascending=False)
    assert pd.isna(ordered[COL_STRENGTH].iloc[-1])


# ---------------------------------------------------------------- chart click helper
def test_selected_name_from_event():
    event = {"selection": {"points": [{"customdata": ["Aluminium 6061", "Metal", "310 MPa"]}]}}
    assert selected_name_from_event(event) == "Aluminium 6061"
    assert selected_name_from_event({"selection": {"points": []}}) is None
    assert selected_name_from_event(None) is None


# ------------------------------------------------------------- the real dataset
def test_real_dataset_loads_and_is_consistent():
    df = load_materials()
    assert len(df) >= 95
    assert check_dataset(df) == []
    assert df[[COL_NAME, COL_CATEGORY, COL_DENSITY, COL_MODULUS]].notna().all().all()
    # every material must say where its number comes from and how far to trust it
    assert df["source"].notna().all() and df["verify_with"].notna().all()
    assert df["verification_status"].notna().all()


def test_missing_file_gives_clear_error(tmp_path):
    with pytest.raises(DataError):
        load_materials(tmp_path / "nope.csv")


def test_missing_column_gives_clear_error(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("name,category\nA,Metal\n")
    with pytest.raises(DataError):
        load_materials(bad)
