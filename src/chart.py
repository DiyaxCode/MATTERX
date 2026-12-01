"""
chart.py - builds the Ashby-style bubble chart with Plotly.

  X axis       : density (kg/m^3)
  Y axis       : Young's modulus (GPa)
  Bubble size  : tensile strength (MPa)

Material properties span several orders of magnitude (rubber ~0.002 GPa,
diamond ~1000 GPa), so Ashby charts normally use LOG axes. That is the default.
"""
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.data_loader import (
    CATEGORY_COLORS, COL_CATEGORY, COL_DENSITY, COL_MODULUS, COL_NAME, COL_STRENGTH, LABELS,
)

NAVY = "#0B1F3A"
GRID = "#E3E9F2"
OUTSIDE_COLOR = "#B8C3D4"

MIN_BUBBLE = 10      # px, bubble for the weakest material
MAX_BUBBLE = 40      # px, bubble for the strongest material
NO_STRENGTH_SIZE = 11  # px, fixed size when tensile strength is missing


def bubble_sizes(strength: pd.Series) -> np.ndarray:
    """Convert tensile strength (MPa) to bubble diameters in pixels.

    We scale the square root of the strength so that bubble AREA grows roughly in
    step with strength. Missing strengths get a small fixed size (and are drawn as
    open diamonds, see below) - they are NOT given an invented value.
    """
    values = strength.to_numpy(dtype=float)
    sizes = np.full(values.shape, float(NO_STRENGTH_SIZE))
    known = ~np.isnan(values)
    if known.any():
        top = np.nanmax(values)
        sizes[known] = MIN_BUBBLE + (MAX_BUBBLE - MIN_BUBBLE) * np.sqrt(values[known] / top)
    return sizes


def axis_range(values: pd.Series, log: bool):
    """Pick a comfortable axis range from the data (in the units Plotly expects)."""
    lo, hi = float(values.min()), float(values.max())
    if log:
        return [math.log10(lo) - 0.15, math.log10(hi) + 0.15]
    pad = (hi - lo) * 0.06
    return [max(0.0, lo - pad), hi + pad]


def selection_rectangle(x_range, y_range, bounds_x, bounds_y, log_x, log_y):
    """Corner points (closed loop) of the selection rectangle, in data units.

    Limits are clipped to the visible axis range so the rectangle stays on screen
    and never needs a zero/negative value on a log axis.
    """
    def clip(lo, hi, bounds, log):
        b_lo, b_hi = (10 ** bounds[0], 10 ** bounds[1]) if log else bounds
        return max(lo, b_lo), min(hi, b_hi)

    x0, x1 = clip(x_range[0], x_range[1], bounds_x, log_x)
    y0, y1 = clip(y_range[0], y_range[1], bounds_y, log_y)
    return [x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0]


def _customdata(df: pd.DataFrame) -> np.ndarray:
    """Extra per-point info used by hover tooltips and by click handling."""
    strength_text = df[COL_STRENGTH].map(lambda v: "not available" if pd.isna(v) else f"{v:,.4g} MPa")
    return np.column_stack([df[COL_NAME].astype(str), df[COL_CATEGORY].astype(str), strength_text])


HOVER = (
    "<b>%{customdata[0]}</b><br>"
    "Density: %{x:,.0f} kg/m³<br>"
    "Young's modulus: %{y:,.4g} GPa<br>"
    "Tensile strength: %{customdata[2]}"
    "<extra>%{customdata[1]}</extra>"
)


def build_ashby_chart(df, x_range=None, y_range=None, log_x=True, log_y=True, highlight=None):
    """Create the Plotly figure.

    df         : DataFrame that includes a boolean 'matches' column
                 (see filtering.flag_matches). If x_range/y_range are None
                 (e.g. invalid inputs) every material is drawn as 'outside'.
    highlight  : name of a material to ring (the one shown in the detail card).
    """
    data = df.dropna(subset=[COL_DENSITY, COL_MODULUS]).copy()
    if "matches" not in data:
        data["matches"] = False
    sizes = pd.Series(bubble_sizes(data[COL_STRENGTH]), index=data.index)

    fig = go.Figure()
    bx = axis_range(data[COL_DENSITY], log_x)
    by = axis_range(data[COL_MODULUS], log_y)

    # 1) Selection rectangle (drawn first so bubbles sit on top of it).
    if x_range is not None and y_range is not None:
        rx, ry = selection_rectangle(x_range, y_range, bx, by, log_x, log_y)
        fig.add_trace(go.Scatter(
            x=rx, y=ry, mode="lines", name="Selection window",
            line=dict(color=NAVY, width=2, dash="dash"),
            fill="toself", fillcolor="rgba(91,141,239,0.10)",
            hoverinfo="skip", showlegend=True,
        ))

    def marker_for(part: pd.DataFrame, color: str, opacity: float, outline: str):
        missing = part[COL_STRENGTH].isna()
        return dict(
            size=sizes.loc[part.index],
            color=color,
            opacity=opacity,
            symbol=np.where(missing, "diamond-open", "circle"),
            line=dict(color=np.where(missing, color, outline), width=np.where(missing, 2.5, 1.5)),
        )

    # 2) Materials OUTSIDE the selection: pale grey, see-through, no legend per family.
    outside = data[~data["matches"]]
    if len(outside):
        fig.add_trace(go.Scatter(
            x=outside[COL_DENSITY], y=outside[COL_MODULUS], mode="markers",
            name="Outside selection", customdata=_customdata(outside), hovertemplate=HOVER,
            marker=marker_for(outside, OUTSIDE_COLOR, 0.45, "#FFFFFF"),
        ))

    # 3) Materials INSIDE the selection: full colour, one trace per family (gives a legend).
    inside = data[data["matches"]]
    for family, color in CATEGORY_COLORS.items():
        part = inside[inside[COL_CATEGORY] == family]
        if part.empty:
            continue
        fig.add_trace(go.Scatter(
            x=part[COL_DENSITY], y=part[COL_MODULUS], mode="markers",
            name=family, customdata=_customdata(part), hovertemplate=HOVER,
            marker=marker_for(part, color, 0.92, "#FFFFFF"),
        ))

    # 4) Ring around the material whose card is open.
    if highlight and highlight in set(data[COL_NAME]):
        row = data[data[COL_NAME] == highlight].iloc[0]
        fig.add_trace(go.Scatter(
            x=[row[COL_DENSITY]], y=[row[COL_MODULUS]], mode="markers",
            marker=dict(size=float(sizes.loc[row.name]) + 14, color="rgba(0,0,0,0)",
                        line=dict(color=NAVY, width=3)),
            hoverinfo="skip", showlegend=False,
        ))

    fig.update_layout(
        template="plotly_white",
        height=620,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(family="Inter, Segoe UI, system-ui, sans-serif", color=NAVY, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, itemsizing="constant"),
        hoverlabel=dict(bgcolor=NAVY, font=dict(color="#FFFFFF", size=13), bordercolor=NAVY),
        dragmode="zoom",
        clickmode="event+select",
        uirevision="matterx",   # keeps the user's zoom/pan when they change a filter
    )
    axis_style = dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, ticks="outside", tickcolor=GRID)
    fig.update_xaxes(title=dict(text=LABELS[COL_DENSITY]), type="log" if log_x else "linear", range=bx, **axis_style)
    fig.update_yaxes(title=dict(text=LABELS[COL_MODULUS]), type="log" if log_y else "linear", range=by, **axis_style)
    return fig


def selected_name_from_event(event):
    """Pull the clicked material's name out of Streamlit's chart selection event.

    Each plotted point carries customdata = [name, family, strength text], so the
    first item of customdata is the material name. Returns None if nothing usable.
    """
    try:
        points = event["selection"]["points"]
    except (KeyError, TypeError):
        return None
    for point in points or []:
        custom = point.get("customdata")
        if custom:
            return str(custom[0])
    return None
