# 🧬 SigmaCheck Enterprise

> **Statistical Process Control (SPC) & Dynamic Sampling Intelligence for Regulated Manufacturing**

[![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?logo=streamlit)](https://streamlit.io)
[![ISO 22514-2](https://img.shields.io/badge/Standard-ISO%2022514--2-green)](https://www.iso.org)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit)](https://juanfacosta-sigmacheck-enterprise-app-3olitl.streamlit.app/)

**[▶ Live Demo — Click to open the app](https://juanfacosta-sigmacheck-enterprise-app-3olitl.streamlit.app/)**
---

## 🎯 What problem does this solve?

In regulated manufacturing environments (orthopedic implants, medical devices, aerospace), quality engineers face a recurring challenge: **deciding which parts require 100% inspection and which are stable enough for statistical sampling (AQL).**

The traditional approach involves manually querying databases, exporting to Excel, running formulas, and building charts — a process that could take **2–4 hours per product line**. SigmaCheck Enterprise reduces this to **under 5 minutes**, with a single click.

---

## ✨ Key Features

### 🔬 Adaptive Statistical Engine
- **Automatic normality detection** via Shapiro-Wilk test on every measurement group
- **Dual calculation path:**
  - `Standard Gaussian` → Cpk = min(Cpu, Cpl) using mean ± 3σ
  - `ISO 22514-2 Non-Parametric` → Cpk from actual percentiles (P0.135 / P50 / P99.865) for asymmetric processes
- This prevents **false rejections** on intentionally skewed processes (e.g., tool-wear compensation strategies)

### 📊 Interactive Dashboard
- **KPI cards**: Total references / Ready for AQL / Under surveillance / 100% inspection required
- **Color-coded status map** with one-click drill-down per reference
- **Real-time search** across all references

### 📉 Deep Audit View
- **X-Bar Control Chart** with USL/LSL/Mean lines
- **Rolling Cpk Trend** (moving window) to detect process degradation over time
- **Frequency Distribution Histogram** with spec limit overlays
- Method explanation card (explains *why* ISO 22514-2 was triggered, if applicable)

### 📄 Automated PDF Certificate
- Professional Certificate of Analysis (CoA) with embedded charts
- Includes: reference metadata, statistical parameters, Cpk verdict, graphical evidence, signature blocks
- Ready for quality audits and regulatory submissions

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend / App | Streamlit |
| Statistical Engine | SciPy (Shapiro-Wilk), NumPy |
| Data Processing | Pandas |
| Visualization | Plotly (interactive) + Kaleido (PDF export) |
| PDF Generation | FPDF |
| DB Connectivity (prod.) | PyODBC → SQL Server |

---

## 🚀 Quick Start (Demo Mode)

This repository runs with **100% synthetic data** — no database required.

```bash
# 1. Clone
git clone https://github.com/juanfacosta/sigmacheck-enterprise.git
cd sigmacheck-enterprise

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 📦 Requirements

```
streamlit>=1.28
pandas>=2.0
numpy>=1.24
plotly>=5.18
scipy>=1.11
fpdf>=1.7
kaleido>=0.2
```

---

## 🏭 Production Architecture

In production, the `generar_datos_sinteticos()` function is replaced by `cargar_datos_sql()`, which connects to two SQL Server databases via PyODBC (ODBC DSN):

```
[SQL Server: Production DB]  →  Product lines & order references
[SQL Server: Quality DB]     →  Dimensional measurements per criterion
                                 (Measurement, LSL, USL, Date, Reference, Criterion)
```

The application runs locally on a controlled server (`localhost:8501`) with access restricted to the Quality department.

---

## 📐 Statistical Method: Why ISO 22514-2?

Standard Cpk assumes normality. In precision machining, processes are often **intentionally biased** — for example, cutting slightly above nominal to compensate for tool wear, or staying near one spec limit to avoid scrap.

Applying Gaussian Cpk to these distributions yields artificially low capability indices and triggers unnecessary 100% inspection.

**ISO 22514-2 Non-Parametric method** measures actual process spread using percentiles:
- `P0.135` and `P99.865` as the process "natural boundaries"
- `P50` (median) as center reference

This reflects true capability regardless of distribution shape.

---

## 👤 Author

**Juan Felipe Acosta Álvarez**  
Quality Control & Metrology Leader | Electromechanical Engineer  
Specialization in Project Formulation & Evaluation  
Medellín, Colombia

> *This tool is part of a broader quality intelligence platform developed for regulated medical device manufacturing, combining Python, AI-assisted development, and industrial process knowledge.*

---

## 📄 License

MIT License — free to use, adapt, and distribute with attribution.
