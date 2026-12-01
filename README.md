# MATTERX 🔬

### Interactive Material Selection Explorer

**Explore. Compare. Select.**

MATTERX is an interactive material selection tool inspired by **Ashby Charts**, designed to simplify the exploration and comparison of engineering materials.

Visualize material properties, define selection constraints and discover suitable material candidates through an interactive bubble chart.

"[https://matterx-ap5phpmmbzpn6lu3sixra7.streamlit.app/](https://matterx-ap5phpmmbzpn6lu3sixra7.streamlit.app/)"
[works best on web]

---

## ✨ Features

- **Interactive Bubble Chart** — Visualize engineering materials based on their physical and mechanical properties.
- **Custom Selection Ranges** — Define minimum and maximum property requirements.
- **Dynamic Highlighting** — Identify materials satisfying the selected constraints.
- **Material Exploration** — Zoom, hover and explore individual materials.
- **Property Comparison** — Examine material characteristics through visual data representation.
- **Material Database** — Explore an organized collection of engineering materials.

## 📸 Preview

<img width="1876" height="797" alt="Screenshot 2026-12-01 120817" src="https://github.com/user-attachments/assets/c375caeb-b587-4b45-a907-eb2d6881409f" />
<img width="1827" height="842" alt="Screenshot 2026-12-01 120855" src="https://github.com/user-attachments/assets/829d5d00-f353-4f82-a5ff-a7196ffc3b60" />
<img width="1661" height="821" alt="Screenshot 2026-12-01 120927" src="https://github.com/user-attachments/assets/7ea318aa-1ec0-40af-b003-852d9431c532" />


## ⚙️ Technology Stack

| Technology | Application                           |
| :--------- | :------------------------------------ |
| Python     | Core application logic                |
| Streamlit  | Interactive web interface             |
| Plotly     | Interactive data visualization        |
| Pandas     | Material dataset management           |
| NumPy      | Numerical operations and calculations |

## 🔬 How It Works

1. Engineering material properties are loaded into the application.
2. Materials are visualized through a bubble chart.
3. Users specify acceptable minimum and maximum values for two selected properties.
4. MATTERX filters the dataset and highlights matching materials.
5. Users explore the results through interactive visualization.

Inspired by the material selection methodology of **Ashby Charts**, the application demonstrates how data visualization can support engineering material exploration.

## 🚀 Run Locally

```bash
git clone https://github.com/DiyaxCode/MATTERX.git

cd MATTERX

pip install -r requirements.txt

streamlit run app.py
```
## 🧩 Technical Brief

MATTERX is built around a **data-driven material selection workflow**.

The material property dataset is processed using **Pandas and NumPy**, with individual material records organized for numerical analysis and comparison.

**Plotly** generates the interactive bubble chart, mapping two selected material properties onto the Cartesian axes and representing an additional property through bubble size.

User-defined minimum and maximum thresholds are translated into numerical range conditions. These conditions are applied to the dataset to identify materials satisfying the selected constraints. The resulting matches are dynamically highlighted in the visualization.

**Streamlit** connects the data-processing logic, user inputs and interactive visualizations into a browser-based application, enabling real-time material exploration without requiring a separate backend.

The application follows a simple computational pipeline:

`Material Dataset → Data Processing → Constraint Filtering → Interactive Visualization → Material Exploration`


## 🎯 Project Motivation

Developed as an independent learning project exploring the intersection of **Metallurgical & Materials Engineering, material selection and interactive data visualization**.

MATTERX aims to make engineering material exploration more intuitive and accessible.

*Material properties are representative and may vary with composition, processing and testing conditions. MATTERX is intended for educational exploration, not professional material qualification.*

---

