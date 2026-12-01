# MATTERX 🔬
### Interactive Material Selection Explorer

**Explore. Compare. Select.**

MATTERX is a beginner-friendly, interactive engineering tool inspired by **Ashby materials selection charts**. It lets you explore 100 engineering materials, compare their mechanical and physical properties, and find suitable candidates by setting property limits.

---

## ✨ Features

- **Interactive Ashby-style bubble chart:** density (X, kg/m³), Young's modulus (Y, GPa), tensile strength (bubble size, MPa). Log axes by default, linear optional.
- **Custom property ranges:** minimum and maximum for both axes, with validation (numbers only, none negative, minimum ≤ maximum).
- **Selection rectangle:** a dashed window drawn on the chart. Matches are shown in colour by family; everything else is pale grey.
- **Live counts:** matching materials and total dataset size.
- **Zoom, pan, hover and click:** hover shows name, density, modulus and strength. Clicking a bubble opens a detailed property card (or pick a material from the dropdown, which also works on phones).
- **Search and sort** the matching materials, then **download them as CSV**.
- **Material Database page** with family filters, a data-quality report and a full CSV download.
- **Presets and reset:** three one-click starting windows and a *Reset filters* button.
- **Derived design indices**, calculated from the data: specific stiffness E/ρ (MJ/kg) and specific strength σ/ρ (kN·m/kg).

## 🧭 Pages

| Page | What it does |
|---|---|
| Material Explorer | Set ranges, see the chart, open material cards, export matches |
| Material Database | Browse, search and filter all materials; see data quality |
| About MATTERX | How it works, how to read the chart, data notes |

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Web interface |
| Plotly | Interactive chart |
| Pandas | Data handling |
| NumPy | Numerical operations (bubble sizes) |

## 📁 Project Structure

```text
MATTERX/
├── app.py                  # the Streamlit app: pages and layout
├── data/
│   └── materials.csv       # the dataset (edit this to add materials)
├── src/
│   ├── data_loader.py      # reads the CSV, cleans it, checks it
│   ├── filtering.py        # validation + the selection rule (no Streamlit inside)
│   ├── chart.py            # builds the Plotly bubble chart
│   └── styles.py           # CSS and small HTML helpers for the look
├── tests/
│   └── test_filtering.py   # range filtering, validation, missing data
├── .streamlit/config.toml  # light navy theme
├── requirements.txt
├── README.md
└── .gitignore
```

## 🚀 Getting Started

Requires Python 3.10 or newer.

```bash
git clone https://github.com/DiyaxCode/MATTERX.git
cd MATTERX

# optional but recommended: a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

Run the tests with:

```bash
pytest
```

## 🔍 How the Selection Works

A material is a **match** when it satisfies **both** ranges:

```text
density_min <= density <= density_max      AND
modulus_min <= modulus <= modulus_max
```

- Limits are **inclusive**: a material exactly on a boundary matches.
- A material with a **missing** density or modulus never matches, because we cannot tell whether it is inside the range.
- **Tensile strength is not a filter.** It only sets the bubble size. A match with no strength value still matches and is drawn as an open diamond.
- Invalid input (minimum above maximum, empty or negative values) shows an error and no filtering is applied.

## 🧩 How the Code Fits Together

1. `app.py` calls `load_materials()` (**data_loader.py**) to get a Pandas table.
2. The numbers in the input boxes are checked by `validate_ranges()` (**filtering.py**).
3. `flag_matches()` adds a True/False `matches` column using the rule above.
4. `build_ashby_chart()` (**chart.py**) draws grey "outside" bubbles, coloured "inside" bubbles and the dashed rectangle.
5. Clicking a bubble stores its name in `st.session_state`; `app.py` then shows that material's card.

Streamlit re-runs `app.py` from top to bottom whenever you change something, and `st.session_state` is how values survive between runs.

### Things to try modifying

| I want to… | Change this |
|---|---|
| Add a material | Add a row to `data/materials.csv` (leave a cell empty if a value is unknown) |
| Change starter ranges | `DEFAULTS` and `PRESETS` in `app.py` |
| Change colours | `CATEGORY_COLORS` in `src/data_loader.py`, `PALETTE` in `src/styles.py` |
| Change bubble size range | `MIN_BUBBLE`, `MAX_BUBBLE` in `src/chart.py` |
| Use another property on an axis | `COL_DENSITY` / `COL_MODULUS` in `src/data_loader.py` and the labels there |

## 🧪 Material Database

The dataset (`data/materials.csv`) holds 100 materials across metals, polymers, ceramics and glasses, composites and other materials (woods, bone, concrete, fibres).

| Column | Meaning |
|---|---|
| `name`, `category`, `condition` | Material, family, temper/state/direction |
| `density_kg_m3` | Density, kg/m³ |
| `youngs_modulus_GPa` | Young's modulus, GPa |
| `tensile_strength_MPa` | Ultimate tensile strength, MPa (blank = not available) |
| `source` | Where the number comes from |
| `verify_with` | The reference to check it against |
| `verification_status` | `unverified` until you check the row |
| `notes` | Caveats |

### ⚠️ Important: data status

- Values are **representative** and vary with grade, composition, processing, heat treatment, temperature, moisture and test method.
- **All rows are currently marked `unverified`.** They have not been checked against the datasheet named in `verify_with`. Check them (ASM Handbook, MatWeb datasheets, supplier datasheets, Ashby, Callister, Jones, the Wood Handbook) before publishing or relying on any number.
- When you verify a row, record the exact reference in `source` and change `verification_status` to `verified`.
- **Missing values are left blank on purpose.** 9 materials have no tensile strength, mostly brittle ceramics, where flexural or compressive strength is quoted instead.
- Composites and fibres are given along the fibre direction.

## 🎓 Engineering Background

MATTERX is inspired by the material selection methodology developed by **Professor Michael F. Ashby**. Ashby charts plot material properties against each other (usually on log scales) so that families of materials form visible clusters and candidates can be compared at a glance.

## 🌱 Future Improvements

- Verified references for every row
- Additional properties and customisable chart axes
- Material performance indices and guide lines (such as E/ρ)
- Cost and sustainability data
- Selection for specific applications; downloadable reports

## 👩‍💻 About the Project

MATTERX is an independent learning project developed as part of my exploration of Metallurgical and Materials Engineering, materials selection, engineering data visualisation and computational materials science. It is for educational and exploratory purposes and is **not** a substitute for detailed engineering validation or professional material qualification.

---

**MATTERX — Making Materials Selection Interactive.** 🔬

*Built with curiosity and a passion for materials engineering.*
