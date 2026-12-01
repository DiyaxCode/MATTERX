"""
MATTERX - Interactive Material Selection Explorer
=================================================
Run with:   streamlit run app.py

How this file is organised (read it top to bottom):
  1. Settings and starter values
  2. Small helper functions (callbacks, the detail card)
  3. One function per page: render_explorer, render_database, render_about
  4. main() - loads data, applies the look, builds the three tabs

Streamlit re-runs this whole script every time the user changes something.
Values the user types are remembered in st.session_state between those runs.
"""
import pandas as pd
import streamlit as st

from src.chart import build_ashby_chart, selected_name_from_event
from src.data_loader import (
    CATEGORY_COLORS, COL_CATEGORY, COL_DENSITY, COL_MODULUS, COL_NAME, COL_STRENGTH,
    DataError, LABELS, check_dataset, load_materials, missing_value_report,
)
from src.filtering import (
    add_derived_properties, flag_matches, search_materials, sort_materials, to_csv_bytes, validate_ranges,
)
from src.styles import CSS, PALETTE, esc, hero, metric_tiles, section_heading

st.set_page_config(page_title="MATTERX | Material Selection Explorer", page_icon="🔬", layout="wide")

# ----------------------------------------------------------------------------
# 1. SETTINGS AND STARTER VALUES
# ----------------------------------------------------------------------------
# Starter window: "light and stiff" materials (density 1000-5000 kg/m3, E 50-500 GPa).
DEFAULTS = {"dens_min": 1000.0, "dens_max": 5000.0, "e_min": 50.0, "e_max": 500.0}

# One-click starting points. Each is (density min, density max, modulus min, modulus max).
PRESETS = {
    "Light and stiff": (1000.0, 5000.0, 50.0, 500.0),
    "Flexible plastics": (800.0, 2200.0, 0.001, 5.0),
    "Heavy structural metals": (7000.0, 9000.0, 150.0, 250.0),
}

# Columns shown in tables, with friendly headers (units included).
TABLE_COLUMNS = {
    COL_NAME: "Material",
    COL_CATEGORY: "Family",
    "condition": "Condition",
    COL_DENSITY: "Density (kg/m³)",
    COL_MODULUS: "Young's modulus (GPa)",
    COL_STRENGTH: "Tensile strength (MPa)",
    "specific_stiffness_MJ_kg": "E/ρ (MJ/kg)",
    "specific_strength_kNm_kg": "σ/ρ (kN·m/kg)",
    "verification_status": "Data status",
}
SORT_CHOICES = {
    "Material name": COL_NAME,
    "Family": COL_CATEGORY,
    "Density": COL_DENSITY,
    "Young's modulus": COL_MODULUS,
    "Tensile strength": COL_STRENGTH,
    "Specific stiffness (E/ρ)": "specific_stiffness_MJ_kg",
    "Specific strength (σ/ρ)": "specific_strength_kNm_kg",
}
PASTEL = {"Metal": PALETTE["sky"], "Polymer": PALETTE["rose"], "Ceramic": PALETTE["sand"],
          "Composite": PALETTE["mint"], "Other": PALETTE["lilac"]}

COLUMN_CONFIG = {
    TABLE_COLUMNS[COL_DENSITY]: st.column_config.NumberColumn(format="%.0f"),
    TABLE_COLUMNS[COL_MODULUS]: st.column_config.NumberColumn(format="%.4g"),
    TABLE_COLUMNS[COL_STRENGTH]: st.column_config.NumberColumn(format="%.4g"),
    TABLE_COLUMNS["specific_stiffness_MJ_kg"]: st.column_config.NumberColumn(format="%.3g"),
    TABLE_COLUMNS["specific_strength_kNm_kg"]: st.column_config.NumberColumn(format="%.3g"),
}


# ----------------------------------------------------------------------------
# 2. HELPER FUNCTIONS
# ----------------------------------------------------------------------------
def init_state():
    """Give every input a starting value the first time the app opens."""
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)
    st.session_state.setdefault("inspect_name", None)
    st.session_state.setdefault("log_x", True)
    st.session_state.setdefault("log_y", True)


def apply_preset(name: str):
    """Button callback: copy a preset's numbers into the input boxes."""
    d_min, d_max, e_min, e_max = PRESETS[name]
    st.session_state.update(dens_min=d_min, dens_max=d_max, e_min=e_min, e_max=e_max)


def reset_filters():
    """Button callback: back to the starter window and clear the selected material."""
    st.session_state.update(DEFAULTS)
    st.session_state["inspect_name"] = None
    st.session_state["table_search"] = ""
    st.session_state["log_x"] = True
    st.session_state["log_y"] = True


def on_chart_select():
    """Runs when the user clicks a bubble: remember which material was clicked."""
    name = selected_name_from_event(st.session_state.get("ashby_chart"))
    if name:
        st.session_state["inspect_name"] = name


def fmt(value, unit="", digits=4):
    """Format a number for display. Missing values are shown honestly, never as 0."""
    if pd.isna(value):
        return "Not available"
    return f"{value:,.{digits}g} {unit}".strip()


def property_card(row: pd.Series) -> str:
    """HTML for the detailed property card of one material."""
    family = str(row[COL_CATEGORY])
    tag_bg = PASTEL.get(family, PALETTE["sky"])
    lines = [
        ("Density", fmt(row[COL_DENSITY], "kg/m³", 5)),
        ("Young's modulus", fmt(row[COL_MODULUS], "GPa")),
        ("Tensile strength", fmt(row[COL_STRENGTH], "MPa")),
        ("Specific stiffness E/ρ", fmt(row["specific_stiffness_MJ_kg"], "MJ/kg", 3)),
        ("Specific strength σ/ρ", fmt(row["specific_strength_kNm_kg"], "kN·m/kg", 3)),
        ("Condition", "—" if pd.isna(row.get("condition")) else esc(row["condition"])),
    ]
    props = "".join(f'<div class="mx-prop"><span>{k}</span><b>{v}</b></div>' for k, v in lines)
    note = row.get("notes")
    note_html = "" if pd.isna(note) else f'<div class="mx-muted" style="margin-top:.7rem">{esc(note)}</div>'
    source = (f'<div class="mx-note"><b>Source:</b> {esc(row.get("source", "not recorded"))}.<br>'
              f'<b>Check against:</b> {esc(row.get("verify_with", "not recorded"))}.<br>'
              f'<b>Status:</b> {esc(row.get("verification_status", "unknown"))}.</div>')
    return (f'<div class="mx-card"><h3>{esc(row[COL_NAME])}</h3>'
            f'<span class="mx-tag" style="background:{tag_bg}">{esc(family)}</span>{props}{note_html}{source}</div>')


def prepare_table(df: pd.DataFrame) -> pd.DataFrame:
    """Pick and rename the columns shown in tables."""
    keep = [c for c in TABLE_COLUMNS if c in df.columns]
    return df[keep].rename(columns=TABLE_COLUMNS)


# ----------------------------------------------------------------------------
# 3. PAGES
# ----------------------------------------------------------------------------
def render_explorer(df: pd.DataFrame):
    st.markdown(hero(
        "MATTERX",
        "Choose a density and stiffness window, and see which engineering materials fit inside it.",
        [("Explore", PALETTE["sky"]), ("Compare", PALETTE["mint"]), ("Select", PALETTE["rose"])],
    ), unsafe_allow_html=True)

    # ---- Inputs -------------------------------------------------------------
    with st.container(border=True):
        st.markdown(section_heading("Set your requirements",
                    "A material matches when it sits inside both ranges. Limits are inclusive."),
                    unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        c1.number_input("Density min (kg/m³)", min_value=0.0, step=50.0, format="%g", key="dens_min")
        c2.number_input("Density max (kg/m³)", min_value=0.0, step=50.0, format="%g", key="dens_max")
        c3.number_input("Young's modulus min (GPa)", min_value=0.0, step=1.0, format="%g", key="e_min")
        c4.number_input("Young's modulus max (GPa)", min_value=0.0, step=1.0, format="%g", key="e_max")

        b1, b2, b3, b4 = st.columns(4)
        for col, name in zip((b1, b2, b3), PRESETS):
            col.button(name, on_click=apply_preset, args=(name,), key=f"preset_{name}")
        b4.button("Reset filters", on_click=reset_filters, key="reset")

        with st.expander("Chart options"):
            st.checkbox("Logarithmic density axis", key="log_x")
            st.checkbox("Logarithmic modulus axis", key="log_y")
            st.caption("Ashby charts use log axes because properties span many orders of magnitude. "
                       "Turn them off to see the raw linear scale.")

    x_range = (st.session_state["dens_min"], st.session_state["dens_max"])
    y_range = (st.session_state["e_min"], st.session_state["e_max"])

    # ---- Validate, then filter ---------------------------------------------
    errors = validate_ranges(x_range, y_range)
    if errors:
        for message in errors:
            st.error(message)
        flagged = df.assign(matches=False)
        x_range = y_range = None            # no rectangle is drawn for invalid input
        matches = flagged.iloc[0:0]
    else:
        flagged = flag_matches(df, x_range, y_range)
        matches = flagged[flagged["matches"]]

    plottable = flagged.dropna(subset=[COL_DENSITY, COL_MODULUS])
    no_strength = int(matches[COL_STRENGTH].isna().sum())
    st.markdown(metric_tiles([
        (f"{len(matches)}" if not errors else "–", "Matching materials", PALETTE["mint"]),
        (f"{len(df)}", "Materials in dataset", PALETTE["sky"]),
        (f"{matches[COL_CATEGORY].nunique()}", "Families in selection", PALETTE["lilac"]),
        (f"{no_strength}", "Matches without strength data", PALETTE["sand"]),
    ]), unsafe_allow_html=True)

    # ---- Chart and detail card ---------------------------------------------
    chart_col, card_col = st.columns([2.3, 1], gap="large")
    with chart_col:
        fig = build_ashby_chart(
            plottable, x_range, y_range,
            log_x=st.session_state["log_x"], log_y=st.session_state["log_y"],
            highlight=st.session_state.get("inspect_name"),
        )
        st.plotly_chart(fig, key="ashby_chart", on_select=on_chart_select, selection_mode="points",
                        width="stretch", config={"displaylogo": False, "scrollZoom": True})
        st.caption("Bubble size = tensile strength. Open diamonds = no tensile strength on record. "
                   "Scroll to zoom, drag to pan, click a bubble for its card.")

    with card_col:
        names = sorted(plottable[COL_NAME].dropna())
        st.selectbox("Inspect a material", names, index=None, key="inspect_name",
                     placeholder="Click a bubble or pick one here")
        chosen = st.session_state.get("inspect_name")
        if chosen:
            row = add_derived_properties(df[df[COL_NAME] == chosen]).iloc[0]
            st.markdown(property_card(row), unsafe_allow_html=True)
        else:
            st.markdown('<div class="mx-card"><h3>Material card</h3><div class="mx-muted">'
                        'Click any bubble on the chart, or choose a material above, to see its full '
                        'properties, its data source and its data status.</div></div>', unsafe_allow_html=True)

    # ---- Matching table -----------------------------------------------------
    st.markdown(section_heading("Matching materials",
                f"{len(matches)} of {len(df)} materials satisfy both ranges." if not errors
                else "Fix the range errors above to see matches."), unsafe_allow_html=True)
    if errors:
        return
    if matches.empty:
        st.info("No materials fall inside this window. Widen one of the ranges or try a preset.")
        return

    s1, s2, s3 = st.columns([2, 1.4, 1])
    query = s1.text_input("Search matches", key="table_search", placeholder="e.g. steel, 6061, polymer")
    sort_label = s2.selectbox("Sort by", list(SORT_CHOICES), index=3)
    ascending = s3.radio("Order", ["Ascending", "Descending"], horizontal=True) == "Ascending"

    table = add_derived_properties(matches)
    table = sort_materials(search_materials(table, query), SORT_CHOICES[sort_label], ascending)
    st.dataframe(prepare_table(table), hide_index=True, width="stretch", column_config=COLUMN_CONFIG)
    st.caption("Blank cells mean the value is not available in the dataset. "
               "E/ρ and σ/ρ are calculated from the table values.")
    st.download_button("Download matches as CSV", data=to_csv_bytes(table),
                       file_name="matterx_matching_materials.csv", mime="text/csv")


def render_database(df: pd.DataFrame):
    st.markdown(section_heading("Material database",
                "Every material in MATTERX with its properties, source and data status."),
                unsafe_allow_html=True)
    f1, f2 = st.columns([2, 2])
    query = f1.text_input("Search database", placeholder="Search by name, family, condition or note",
                          key="db_search")
    families = f2.multiselect("Family", list(CATEGORY_COLORS), default=list(CATEGORY_COLORS), key="db_family")
    complete_only = st.checkbox("Only materials with all three properties", key="db_complete")

    view = add_derived_properties(df)
    view = view[view[COL_CATEGORY].isin(families)]
    if complete_only:
        view = view.dropna(subset=[COL_DENSITY, COL_MODULUS, COL_STRENGTH])
    view = search_materials(view, query)

    st.caption(f"Showing {len(view)} of {len(df)} materials. Click a column header to sort.")
    full = prepare_table(view)
    extra = view[["source", "verify_with", "notes"]].rename(
        columns={"source": "Source", "verify_with": "Check against", "notes": "Notes"}) if "source" in view else None
    if extra is not None:
        full = pd.concat([full, extra], axis=1)
    st.dataframe(full, hide_index=True, width="stretch", column_config=COLUMN_CONFIG)
    st.download_button("Download this view as CSV", data=to_csv_bytes(view),
                       file_name="matterx_database_view.csv", mime="text/csv")

    st.markdown(section_heading("Data quality"), unsafe_allow_html=True)
    problems = check_dataset(df)
    if problems:
        for p in problems:
            st.warning(p)
    else:
        st.success("Dataset checks passed: unique names, valid families, all numbers positive.")
    left, right = st.columns(2)
    left.dataframe(missing_value_report(df), hide_index=True, width="stretch")
    counts = df[COL_CATEGORY].value_counts().rename_axis("Family").reset_index(name="Materials")
    right.dataframe(counts, hide_index=True, width="stretch")
    st.markdown('<div class="mx-note"><b>Please read:</b> values are <b>representative</b> and vary with '
                'grade, composition, processing, heat treatment, temperature, moisture and test method. '
                'Rows marked "unverified" have not been checked against the datasheet named in the '
                '"Check against" column. Verify before relying on any number.</div>', unsafe_allow_html=True)


def render_about():
    st.markdown(section_heading("About MATTERX",
                "A learning project that turns material property data into something you can explore."),
                unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown(f"""
<div class="mx-card"><h3>How it works</h3>
<ol style="line-height:1.7; padding-left:1.2rem">
<li>The app loads <code>data/materials.csv</code>.</li>
<li>You enter a minimum and maximum for density and for Young's modulus.</li>
<li>The inputs are validated: numbers only, none negative, minimum not above maximum.</li>
<li>A material is a <b>match</b> when it is inside <b>both</b> ranges (limits included).</li>
<li>Matches are drawn in colour by family; everything else is pale grey. A dashed rectangle shows your window.</li>
<li>Click a bubble to open the material card, or use the table and CSV download.</li>
</ol></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
<div class="mx-card"><h3>Reading the chart</h3>
<div class="mx-prop"><span>X axis</span><b>Density (kg/m³)</b></div>
<div class="mx-prop"><span>Y axis</span><b>Young's modulus (GPa)</b></div>
<div class="mx-prop"><span>Bubble size</span><b>Tensile strength (MPa)</b></div>
<div class="mx-prop"><span>Open diamond</span><b>No tensile strength on record</b></div>
<div class="mx-prop"><span>Axes</span><b>Logarithmic by default</b></div>
<div class="mx-muted" style="margin-top:.7rem">Materials near the top-left are stiff for their weight.
The derived values E/ρ and σ/ρ in the tables are calculated from the data, not typed in.</div></div>""",
                    unsafe_allow_html=True)

    st.markdown(section_heading("About the data"), unsafe_allow_html=True)
    st.markdown("""
- **Representative values.** Each number is a typical value for the stated condition. Real properties change with grade, processing, heat treatment, temperature, moisture and testing method.
- **Missing values stay missing.** Brittle ceramics are usually specified by flexural or compressive strength, so their tensile strength is left blank rather than guessed. Missing strength is drawn as an open diamond and shown as "Not available".
- **Sources.** Each row has a `source`, a `verify_with` pointer to the right reference, and a `verification_status`. Rows marked *unverified* still need checking against that reference.
- **Composites and fibres** are quoted along the fibre direction unless the row says otherwise. They are strongly direction-dependent.
- **Not for design.** MATTERX is for education and early exploration. It is not a substitute for detailed engineering validation or material qualification.
""")
    st.markdown(section_heading("Background"), unsafe_allow_html=True)
    st.markdown("MATTERX is inspired by the material selection charts of **Professor Michael F. Ashby**. "
                "It is an independent learning project built while exploring Metallurgical and Materials "
                "Engineering, engineering data visualisation and computational materials science.")


# ----------------------------------------------------------------------------
# 4. MAIN
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_data() -> pd.DataFrame:
    """Load the CSV once and reuse it (Streamlit caches the result)."""
    return load_materials()


def main():
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()
    try:
        df = get_data()
    except DataError as err:
        st.error(str(err))
        st.stop()

    explorer, database, about = st.tabs(["Material Explorer", "Material Database", "About MATTERX"])
    with explorer:
        render_explorer(df)
    with database:
        render_database(df)
    with about:
        render_about()


main()
