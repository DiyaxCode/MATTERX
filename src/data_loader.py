"""
data_loader.py - load and check the materials dataset.

This file only deals with READING data. It never changes a value and it never
fills in a missing value. If a number is missing in the CSV, it stays missing
(pandas shows it as NaN, "not a number") so the rest of the app can handle it
openly.
"""
from pathlib import Path

import pandas as pd

# Folder layout: MATTERX/src/data_loader.py  ->  MATTERX/data/materials.csv
DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "materials.csv"

# Column names used everywhere in the app. Change a name here and in the CSV only.
COL_NAME = "name"
COL_CATEGORY = "category"
COL_DENSITY = "density_kg_m3"
COL_MODULUS = "youngs_modulus_GPa"
COL_STRENGTH = "tensile_strength_MPa"

REQUIRED_COLUMNS = [COL_NAME, COL_CATEGORY, COL_DENSITY, COL_MODULUS, COL_STRENGTH]
NUMERIC_COLUMNS = [COL_DENSITY, COL_MODULUS, COL_STRENGTH]

# Human-friendly labels (with units) used on chart axes, tables and cards.
LABELS = {
    COL_DENSITY: "Density (kg/m³)",
    COL_MODULUS: "Young's modulus (GPa)",
    COL_STRENGTH: "Tensile strength (MPa)",
}

# Display order and colours for the material families (pastel accents).
CATEGORY_COLORS = {
    "Metal": "#5B8DEF",
    "Polymer": "#F28DA6",
    "Ceramic": "#F2B84B",
    "Composite": "#4FC3A1",
    "Other": "#A58BE8",
}


class DataError(Exception):
    """Raised when the CSV file is missing, unreadable or has the wrong columns."""


def load_materials(path=DEFAULT_CSV) -> pd.DataFrame:
    """Read the materials CSV and return a clean DataFrame.

    Steps:
      1. Read the file (error if it does not exist).
      2. Check that all required columns are present.
      3. Convert numeric columns to numbers. Text such as "n/a" becomes NaN
         instead of crashing - it is treated as MISSING, never guessed.
      4. Remove extra spaces from text columns.
    """
    path = Path(path)
    if not path.exists():
        raise DataError(f"Materials file not found: {path}")

    df = pd.read_csv(path)

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise DataError(f"The CSV is missing required column(s): {', '.join(missing_cols)}")

    return clean_materials(df)


def clean_materials(df: pd.DataFrame) -> pd.DataFrame:
    """Tidy a raw DataFrame (separate from file reading so it is easy to test)."""
    df = df.copy()
    for col in NUMERIC_COLUMNS:
        # errors="coerce" turns anything that is not a number into NaN (missing).
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in df.columns:
        if col not in NUMERIC_COLUMNS and (pd.api.types.is_string_dtype(df[col]) or pd.api.types.is_object_dtype(df[col])):
            df[col] = df[col].astype("string").str.strip()
    # Treat empty text cells as missing too.
    df = df.replace({"": pd.NA})
    return df.reset_index(drop=True)


def missing_value_report(df: pd.DataFrame) -> pd.DataFrame:
    """Count missing values per property.

    Returns a small table: one row per property, with how many materials have
    no value for it. Used in the Database and About pages.
    """
    rows = []
    for col in NUMERIC_COLUMNS:
        rows.append({"Property": LABELS[col], "Missing": int(df[col].isna().sum()), "Total": len(df)})
    return pd.DataFrame(rows)


def check_dataset(df: pd.DataFrame) -> list[str]:
    """Return a list of human-readable problems found in the dataset (empty = fine).

    Checks: duplicate names, unknown categories, non-positive numbers and
    materials missing a name or category.
    """
    problems = []
    if df[COL_NAME].isna().any():
        problems.append("Some rows have no material name.")
    if df[COL_CATEGORY].isna().any():
        problems.append("Some rows have no category.")
    dupes = df[COL_NAME][df[COL_NAME].duplicated(keep=False)].dropna().unique()
    if len(dupes):
        problems.append("Duplicate material names: " + ", ".join(map(str, dupes)))
    unknown = set(df[COL_CATEGORY].dropna()) - set(CATEGORY_COLORS)
    if unknown:
        problems.append("Unknown categories: " + ", ".join(sorted(unknown)))
    for col in NUMERIC_COLUMNS:
        if (df[col].dropna() <= 0).any():
            problems.append(f"{LABELS[col]} contains values that are zero or negative.")
    return problems
