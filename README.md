# MATTERX 🔬
### Interactive Material Selection Explorer

**Explore. Compare. Select.**

MATTERX is a beginner-friendly, interactive engineering tool inspired by **Ashby Materials Selection Charts**. It allows users to explore engineering materials, compare their mechanical and physical properties, and identify suitable candidates using customizable property constraints.

Built to make material selection more visual, intuitive and accessible.

---

## ✨ Project Overview

Selecting the right engineering material involves balancing several properties, including density, stiffness, strength and cost.

MATTERX simplifies the initial exploration process through an interactive bubble-chart visualization.

Users can define acceptable minimum and maximum values for two selected material properties. The application then highlights materials that satisfy the specified requirements.

**The goal:** Turn material property data into an interactive material-selection experience.

## 🎯 Key Features

- **Interactive Ashby-Style Charts:** Visualize engineering materials through bubble charts.
- **Custom Property Constraints:** Define minimum and maximum acceptable values for both chart axes.
- **Dynamic Highlighting:** Instantly identify materials satisfying the selected constraints.
- **Material Exploration:** Zoom, pan, hover and interact with individual data points.
- **Material Information:** Explore individual material names, categories and properties.
- **Search & Filter:** Find materials through an organized database.
- **Visual Comparison:** Compare different material families and their properties.
- **Data Export:** Download filtered material selections for further analysis.

## 📊 Initial Material Properties

The first version focuses on three important engineering properties:

| Property | Visualization | Unit |
|---|---|---|
| Density | X-axis | kg/m³ |
| Young's Modulus | Y-axis | GPa |
| Tensile Strength | Bubble size | MPa |

Users can define acceptable ranges for density and Young's modulus to identify potential material candidates.

Additional material properties and chart configurations may be introduced in future versions.

## 🧪 Material Database

MATTERX aims to incorporate approximately 100 engineering materials across different material families.

- Metals and alloys
- Polymers
- Ceramics
- Composites
- Other engineering materials

Material properties are intended to be sourced from reliable engineering references and documented alongside the dataset.

*Note: Material properties are representative values and may vary depending on composition, grade, manufacturing processes, heat treatment and testing conditions.*

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web application |
| Plotly | Interactive bubble charts |
| Pandas | Material database management |
| NumPy | Numerical operations |

## 📁 Project Structure

```text
MATTERX/
│
├── app.py
│
├── data/
│   └── materials.csv
│
├── src/
│   ├── data_loader.py
│   ├── filtering.py
│   └── chart.py
│
├── tests/
│   └── test_filtering.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/DiyaxCode/MATTERX.git
```

### 2. Navigate to the project directory

```bash
cd MATTERX
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Launch the application

```bash
streamlit run app.py
```

The application will open in your local browser.

## 🔍 How It Works

1. The application loads the engineering material database.
2. Material properties are visualized through an interactive bubble chart.
3. Users specify acceptable minimum and maximum property values.
4. MATTERX evaluates the materials against the selected constraints.
5. Matching materials are highlighted on the chart.
6. Users can explore individual materials and compare their properties.

A material is considered a matching candidate when it satisfies all selected property constraints.

## 🎓 Engineering Background

MATTERX is inspired by the material selection methodology developed by **Professor Michael F. Ashby**.

Ashby charts are widely used in materials engineering to visualize relationships between material properties and support informed engineering decisions.

This project explores how interactive data visualization can make these concepts easier to understand and apply.

## 🌱 Future Improvements

- Additional material properties and customizable chart axes.
- Expanded material database with verified references.
- Material selection based on multiple engineering constraints.
- Material family comparison.
- Cost and sustainability considerations.
- Material selection for specific engineering applications.
- Improved visualization and downloadable reports.

## 👩‍💻 About the Project

MATTERX is an independent learning project developed as part of my exploration of:

- Metallurgical and Materials Engineering
- Materials Selection
- Engineering Data Visualization
- Computational Materials Science

The project is intended for educational and exploratory purposes. It is not a substitute for detailed engineering validation or professional material qualification.

---

**MATTERX — Making Materials Selection Interactive.** 🔬

*Built with curiosity and a passion for materials engineering.*
