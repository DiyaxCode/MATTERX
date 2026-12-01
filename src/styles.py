"""
styles.py - the look of MATTERX (CSS) and small HTML helpers.

Streamlit lets us inject CSS with st.markdown(..., unsafe_allow_html=True).
All colours live in the PALETTE dict, so changing the theme is a one-place edit.
"""
import html

PALETTE = {
    "navy": "#0B1F3A",
    "navy_soft": "#1B3358",
    "ink_muted": "#5B6B82",
    "bg": "#F5F7FB",
    "card": "#FFFFFF",
    "line": "#E3E9F2",
    "sky": "#DCE8FF",
    "mint": "#D8F3EA",
    "rose": "#FBE1E8",
    "sand": "#FCEFD2",
    "lilac": "#E8E0FA",
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');

html, body, .stApp, [class*="css"] {{ font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; color: {PALETTE['navy']}; }}
.stApp {{ background: {PALETTE['bg']}; }}
.block-container {{ max-width: 1280px; padding: 2rem 2rem 4rem; }}
#MainMenu, footer {{ visibility: hidden; }}

/* Hero */
.mx-hero {{ background: linear-gradient(135deg, {PALETTE['navy']} 0%, {PALETTE['navy_soft']} 100%);
  border-radius: 22px; padding: 2.2rem 2.4rem; color: #fff; margin-bottom: 1.4rem;
  box-shadow: 0 10px 30px rgba(11,31,58,.18); }}
.mx-hero h1 {{ font-family: 'Fraunces', Georgia, serif; font-weight: 700; font-size: 2.6rem; letter-spacing: -0.01em;
  margin: 0 0 .35rem; color: #fff; padding: 0; }}
.mx-hero p {{ margin: 0; font-size: 1.05rem; color: #C9D6EC; max-width: 46rem; line-height: 1.55; }}
.mx-pills {{ margin-top: 1.1rem; display: flex; gap: .5rem; flex-wrap: wrap; }}
.mx-pill {{ border-radius: 999px; padding: .25rem .8rem; font-size: .82rem; font-weight: 600; color: {PALETTE['navy']}; }}

/* Section headings and cards */
.mx-h2 {{ font-family: 'Fraunces', Georgia, serif; font-size: 1.45rem; font-weight: 700; margin: 1.6rem 0 .2rem; }}
.mx-sub {{ color: {PALETTE['ink_muted']}; font-size: .95rem; margin-bottom: .8rem; line-height: 1.5; }}
.mx-card {{ background: {PALETTE['card']}; border: 1px solid {PALETTE['line']}; border-radius: 18px;
  padding: 1.3rem 1.4rem; box-shadow: 0 4px 18px rgba(11,31,58,.06); }}
.mx-card h3 {{ margin: 0 0 .15rem; font-size: 1.25rem; padding: 0; }}
.mx-muted {{ color: {PALETTE['ink_muted']}; font-size: .88rem; }}

/* Metric tiles */
.mx-metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: .9rem; margin: .4rem 0 1rem; }}
.mx-metric {{ border-radius: 16px; padding: 1rem 1.15rem; }}
.mx-metric .v {{ font-family: 'Fraunces', Georgia, serif; font-size: 1.9rem; font-weight: 700; line-height: 1.1; }}
.mx-metric .l {{ font-size: .86rem; color: {PALETTE['navy_soft']}; margin-top: .2rem; }}

/* Property card rows */
.mx-prop {{ display: flex; justify-content: space-between; gap: 1rem; padding: .55rem 0; border-bottom: 1px solid {PALETTE['line']}; font-size: .95rem; }}
.mx-prop:last-child {{ border-bottom: 0; }}
.mx-prop b {{ font-weight: 600; text-align: right; }}
.mx-tag {{ display: inline-block; border-radius: 999px; padding: .15rem .7rem; font-size: .8rem; font-weight: 600; margin: .35rem 0 .6rem; }}
.mx-note {{ background: {PALETTE['sand']}; border-radius: 12px; padding: .7rem .9rem; font-size: .85rem; line-height: 1.45; margin-top: .8rem; }}

/* Streamlit widgets */
div[data-testid="stPlotlyChart"] {{ background: #fff; border: 1px solid {PALETTE['line']}; border-radius: 18px;
  padding: .6rem; box-shadow: 0 4px 18px rgba(11,31,58,.06); }}
div[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; border: 1px solid {PALETTE['line']}; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 18px; }}
.stTabs [data-baseweb="tab-list"] {{ gap: .4rem; border-bottom: 1px solid {PALETTE['line']}; }}
.stTabs [data-baseweb="tab"] {{ border-radius: 12px 12px 0 0; padding: .6rem 1.1rem; font-weight: 600; color: {PALETTE['ink_muted']}; }}
.stTabs [aria-selected="true"] {{ color: {PALETTE['navy']}; background: {PALETTE['sky']}; }}
.stButton > button, .stDownloadButton > button {{ border-radius: 12px; border: 1px solid {PALETTE['line']};
  font-weight: 600; color: {PALETTE['navy']}; background: #fff; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ border-color: {PALETTE['navy']}; color: {PALETTE['navy']}; }}
.stDownloadButton > button {{ background: {PALETTE['navy']}; color: #fff; border-color: {PALETTE['navy']}; }}
.stDownloadButton > button:hover {{ background: {PALETTE['navy_soft']}; color: #fff; }}
:focus-visible {{ outline: 3px solid #5B8DEF !important; outline-offset: 2px; }}

/* Phones and small tablets */
@media (max-width: 800px) {{
  .block-container {{ padding: 1rem 1rem 3rem; }}
  .mx-hero {{ padding: 1.4rem 1.2rem; border-radius: 18px; }}
  .mx-hero h1 {{ font-size: 2rem; }}
  .mx-metrics {{ grid-template-columns: repeat(2, 1fr); }}
}}
</style>
"""


def esc(value) -> str:
    """HTML-escape text before putting it inside our HTML snippets."""
    return html.escape(str(value))


def hero(title: str, tagline: str, pills: list[tuple[str, str]]) -> str:
    chips = "".join(f'<span class="mx-pill" style="background:{color}">{esc(text)}</span>' for text, color in pills)
    return f'<div class="mx-hero"><h1>{esc(title)}</h1><p>{esc(tagline)}</p><div class="mx-pills">{chips}</div></div>'


def metric_tiles(tiles: list[tuple[str, str, str]]) -> str:
    """tiles = [(big value, label, background colour), ...]"""
    inner = "".join(
        f'<div class="mx-metric" style="background:{bg}"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div></div>'
        for v, l, bg in tiles
    )
    return f'<div class="mx-metrics">{inner}</div>'


def section_heading(title: str, subtitle: str = "") -> str:
    sub = f'<div class="mx-sub">{esc(subtitle)}</div>' if subtitle else ""
    return f'<div class="mx-h2">{esc(title)}</div>{sub}'
