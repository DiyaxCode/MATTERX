"""
filtering.py - the selection logic of MATTERX.

THE RULE (the heart of the app)
-------------------------------
A material is a MATCH when BOTH of these are true:

    density_min  <= density  <= density_max
    modulus_min  <= modulus  <= modulus_max

The limits are inclusive (a material exactly on the boundary counts).
A material with a MISSING density or modulus can never match, because we
cannot say whether it is inside the range. We do not guess.

Nothing here depends on Streamlit, so every function can be unit-tested.
"""
import pandas as pd

from src.data_loader import COL_DENSITY, COL_MODULUS, COL_NAME, COL_CATEGORY, COL_STRENGTH


# ---------------------------------------------------------------- validation
def validate_range(label: str, low, high) -> list[str]:
    """Check one min/max pair. Returns a list of error messages (empty = valid)."""
    errors = []
    for side, value in (("minimum", low), ("maximum", high)):
        if value is None or _is_nan(value):
            errors.append(f"{label}: enter a {side} value.")
        elif not _is_number(value):
            errors.append(f"{label}: the {side} must be a number.")
        elif value < 0:
            errors.append(f"{label}: the {side} cannot be negative.")
    if not errors and low > high:
        errors.append(f"{label}: the minimum ({low:g}) cannot be greater than the maximum ({high:g}).")
    return errors


def validate_ranges(x_range, y_range) -> list[str]:
    """Validate both property ranges. x = density, y = Young's modulus."""
    return (
        validate_range("Density", *x_range)
        + validate_range("Young's modulus", *y_range)
    )


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_nan(value) -> bool:
    return isinstance(value, float) and value != value  # NaN is the only value not equal to itself


# ------------------------------------------------------------------ matching
def in_range(series: pd.Series, low: float, high: float) -> pd.Series:
    """True where low <= value <= high. Missing values (NaN) give False."""
    return series.between(low, high, inclusive="both").fillna(False).astype(bool)


def flag_matches(df: pd.DataFrame, x_range, y_range) -> pd.DataFrame:
    """Return a copy of df with a new True/False column called 'matches'.

    A row matches only if it is inside BOTH ranges (logical AND).
    """
    out = df.copy()
    out["matches"] = in_range(out[COL_DENSITY], *x_range) & in_range(out[COL_MODULUS], *y_range)
    return out


def matching_materials(df: pd.DataFrame, x_range, y_range) -> pd.DataFrame:
    """Only the rows that satisfy both ranges."""
    flagged = flag_matches(df, x_range, y_range)
    return flagged[flagged["matches"]].drop(columns="matches").reset_index(drop=True)


# ------------------------------------------------------- search / sort / etc.
def search_materials(df: pd.DataFrame, text: str) -> pd.DataFrame:
    """Case-insensitive search in the name, category, condition and notes columns."""
    text = (text or "").strip()
    if not text:
        return df
    searchable = [c for c in (COL_NAME, COL_CATEGORY, "condition", "notes") if c in df.columns]
    mask = pd.Series(False, index=df.index)
    for col in searchable:
        mask |= df[col].astype("string").str.contains(text, case=False, regex=False, na=False)
    return df[mask]


def sort_materials(df: pd.DataFrame, column: str, ascending: bool = True) -> pd.DataFrame:
    """Sort by a column. Missing values always go to the bottom."""
    return df.sort_values(column, ascending=ascending, na_position="last", kind="stable")


def add_derived_properties(df: pd.DataFrame) -> pd.DataFrame:
    """Add two common design indices, calculated (never typed in) from the data:

      specific stiffness (MJ/kg)  = E / density  = E[GPa] * 1000 / density[kg/m3]
      specific strength (kN.m/kg) = strength / density = UTS[MPa] * 1000 / density[kg/m3]

    If an input is missing, the result stays missing.
    """
    out = df.copy()
    out["specific_stiffness_MJ_kg"] = out[COL_MODULUS] * 1000 / out[COL_DENSITY]
    out["specific_strength_kNm_kg"] = out[COL_STRENGTH] * 1000 / out[COL_DENSITY]
    return out


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Turn a DataFrame into CSV bytes for the download button."""
    return df.to_csv(index=False).encode("utf-8")
