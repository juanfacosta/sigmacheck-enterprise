import tempfile
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
from fpdf import FPDF
import base64
from datetime import datetime, timedelta
import warnings
import os

warnings.filterwarnings('ignore')

# ============================================================
# SIGMACHECK ENTERPRISE — DEMO VERSION
# Author : Juan Felipe Acosta Álvarez
# Version: 1.0-demo
# Note   : This demo uses 100% synthetic data that simulates
#          a regulated orthopedic implant manufacturing env.
#          Production version connects to SQL Server via ODBC.
# ============================================================

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="SigmaCheck Enterprise | Demo",
    layout="wide",
    page_icon="🧬",
    initial_sidebar_state="expanded"
)

# --- CORPORATE CSS ---
st.markdown("""
    <style>
    html, body, [class*="css"] {
        font-family: 'Segoe UI', 'Helvetica Neue', sans-serif;
    }
    h1, h2, h3 {
        color: #003366 !important;
        font-weight: 600;
    }
    div[data-testid="stMetric"] {
        background-color: white;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #0056b3;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
    }
    .stButton>button {
        background-color: #003366;
        color: white;
        border-radius: 5px;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #004488;
        color: white;
    }
    .dataframe { font-size: 14px !important; }
    .demo-badge {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 6px;
        padding: 8px 14px;
        font-size: 13px;
        color: #856404;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================
# SYNTHETIC DATA ENGINE
# Simulates real measurement data from an orthopedic implant
# manufacturer. Includes normal and non-normal distributions
# to demonstrate the ISO 22514-2 non-parametric method.
# ============================================================

CATALOG = {
    "Cortical Screws": [
        {"ref": "CS-3.5x10", "criteria": [
            {"name": "Head Diameter",   "lsl": 5.80, "usl": 6.20, "mu": 6.01, "sigma": 0.035, "skew": 0.0},
            {"name": "Thread Pitch",    "lsl": 0.59, "usl": 0.61, "mu": 0.600,"sigma": 0.002, "skew": 0.0},
            {"name": "Shank Length",    "lsl": 9.85, "usl": 10.15,"mu": 9.92, "sigma": 0.06,  "skew": 1.8},
            {"name": "Surface Finish",  "lsl": 0.00, "usl": 1.00, "mu": 0.5,  "sigma": 0.0,   "skew": 0.0},
        ]},
        {"ref": "CS-3.5x14", "criteria": [
            {"name": "Head Diameter",   "lsl": 5.80, "usl": 6.20, "mu": 6.10, "sigma": 0.025, "skew": 0.0},
            {"name": "Thread Pitch",    "lsl": 0.59, "usl": 0.61, "mu": 0.598,"sigma": 0.003, "skew": 0.0},
            {"name": "Shank Length",    "lsl": 13.85,"usl": 14.15,"mu": 13.97,"sigma": 0.04,  "skew": 0.0},
        ]},
        {"ref": "CS-4.5x20", "criteria": [
            {"name": "Head Diameter",   "lsl": 7.80, "usl": 8.20, "mu": 8.05, "sigma": 0.055, "skew": 0.0},
            {"name": "Shank Length",    "lsl": 19.85,"usl": 20.15,"mu": 19.88,"sigma": 0.09,  "skew": 2.1},
        ]},
    ],
    "Locking Plates": [
        {"ref": "LP-DIST-FEM-L", "criteria": [
            {"name": "Plate Thickness", "lsl": 3.85, "usl": 4.15, "mu": 4.02, "sigma": 0.022, "skew": 0.0},
            {"name": "Hole Diameter",   "lsl": 4.95, "usl": 5.05, "mu": 4.985,"sigma": 0.008, "skew": 0.0},
            {"name": "Plate Length",    "lsl": 119.8,"usl": 120.2,"mu": 119.95,"sigma":0.06,  "skew": 0.0},
            {"name": "Slot Width",      "lsl": 2.90, "usl": 3.10, "mu": 2.96, "sigma": 0.03,  "skew": 1.5},
        ]},
        {"ref": "LP-PROX-TIB-R", "criteria": [
            {"name": "Plate Thickness", "lsl": 3.85, "usl": 4.15, "mu": 4.08, "sigma": 0.018, "skew": 0.0},
            {"name": "Hole Diameter",   "lsl": 4.95, "usl": 5.05, "mu": 5.01, "sigma": 0.012, "skew": 0.0},
            {"name": "Plate Length",    "lsl": 89.8, "usl": 90.2, "mu": 89.91,"sigma": 0.07,  "skew": 0.0},
        ]},
    ],
    "Calcaneal Implants": [
        {"ref": "CI-CALC-STD-L", "criteria": [
            {"name": "Body Height",     "lsl": 28.80,"usl": 29.20,"mu": 29.05,"sigma": 0.04,  "skew": 0.0},
            {"name": "Screw Hole Pos.", "lsl": 14.90,"usl": 15.10,"mu": 14.97,"sigma": 0.025, "skew": 0.0},
            {"name": "Taper Angle",     "lsl": 4.85, "usl": 5.15, "mu": 4.91, "sigma": 0.07,  "skew": 2.4},
            {"name": "Surface Ra",      "lsl": 0.00, "usl": 0.80, "mu": 0.4,  "sigma": 0.0,   "skew": 0.0},
        ]},
        {"ref": "CI-CALC-XL-R", "criteria": [
            {"name": "Body Height",     "lsl": 30.80,"usl": 31.20,"mu": 31.1, "sigma": 0.035, "skew": 0.0},
            {"name": "Screw Hole Pos.", "lsl": 15.90,"usl": 16.10,"mu": 15.96,"sigma": 0.022, "skew": 0.0},
        ]},
    ],
    "Intramedullary Nails": [
        {"ref": "IMN-FEMUR-11x380", "criteria": [
            {"name": "Nail Diameter",   "lsl": 10.85,"usl": 11.15,"mu": 10.98,"sigma": 0.035, "skew": 0.0},
            {"name": "Nail Length",     "lsl": 379.5,"usl": 380.5,"mu": 379.8,"sigma": 0.12,  "skew": 0.0},
            {"name": "Proximal Hole D.","lsl": 4.90, "usl": 5.10, "mu": 4.97, "sigma": 0.028, "skew": 1.2},
            {"name": "Bend Angle",      "lsl": 5.80, "usl": 6.20, "mu": 6.12, "sigma": 0.06,  "skew": 0.0},
        ]},
    ],
}


@st.cache_data(ttl=3600)
def generar_datos_sinteticos(fecha_inicio, fecha_fin):
    """
    Generates realistic synthetic measurement data.
    Skewed distributions (skew > 0) trigger ISO 22514-2 non-parametric
    Cpk calculation, demonstrating the system's adaptive statistical engine.
    """
    np.random.seed(42)
    rows = []
    delta_days = (fecha_fin - fecha_inicio).days
    n_measurements = max(30, delta_days * 2)

    for linea, referencias in CATALOG.items():
        for ref_data in referencias:
            ref = ref_data["ref"]
            for crit in ref_data["criteria"]:
                n = n_measurements + np.random.randint(-10, 10)
                fechas = [fecha_inicio + timedelta(
                    days=np.random.randint(0, max(1, delta_days)),
                    hours=np.random.randint(6, 18)
                ) for _ in range(n)]

                if crit["sigma"] == 0.0:
                    # Attribute / visual criterion — constant value
                    mediciones = [crit["mu"]] * n
                elif crit["skew"] > 0:
                    # Asymmetric process (ISO 22514-2 path)
                    raw = stats.skewnorm.rvs(
                        a=crit["skew"], loc=crit["mu"],
                        scale=crit["sigma"], size=n
                    )
                    mediciones = raw.tolist()
                else:
                    # Normal process (standard Gaussian path)
                    mediciones = np.random.normal(
                        crit["mu"], crit["sigma"], n
                    ).tolist()

                for fecha, med in zip(fechas, mediciones):
                    rows.append({
                        "Linea": linea,
                        "Referencia": ref,
                        "CRITERIO": crit["name"],
                        "Fecha": fecha,
                        "Medición": round(med, 4),
                        "LSL": crit["lsl"],
                        "USL": crit["usl"],
                    })

    df = pd.DataFrame(rows)
    df["Fecha"] = pd.to_datetime(df["Fecha"])
    return df.sort_values("Fecha").reset_index(drop=True)


# ============================================================
# STATISTICAL ENGINES
# ============================================================

def analizar_criterios(df):
    resumen = []
    for (ref, crit), grupo in df.groupby(['Referencia', 'CRITERIO']):
        n_datos = len(grupo)
        if n_datos < 5:
            continue
        datos = grupo['Medición'].values
        lsl, usl = grupo['LSL'].iloc[0], grupo['USL'].iloc[0]
        fuera_rango = len(grupo[(grupo['Medición'] < lsl) | (grupo['Medición'] > usl)])

        try:
            _, p_val = stats.shapiro(datos[:min(len(datos), 5000)])
        except Exception:
            p_val = 0

        es_normal = p_val > 0.05
        media = np.mean(datos)
        sigma = np.std(datos, ddof=1)

        if sigma == 0:
            metodo = "Attribute/Visual"
            cpk = np.nan
            status = "🔵 Not Applicable"
        elif es_normal:
            metodo = "Standard (Gaussian)"
            cpu = (usl - media) / (3 * sigma)
            cpl = (media - lsl) / (3 * sigma)
            cpk = min(cpu, cpl)
            status = "🟢 Capable" if cpk >= 1.33 else ("🟡 Monitor" if cpk >= 1.0 else "🔴 Critical")
        else:
            metodo = "ISO 22514-2 (Non-Param.)"
            p_00135, p_50, p_99865 = np.percentile(datos, [0.135, 50, 99.865])
            denom_u = p_99865 - p_50
            denom_l = p_50 - p_00135
            cpu_np = (usl - p_50) / denom_u if denom_u > 0 else 99.9
            cpl_np = (p_50 - lsl) / denom_l if denom_l > 0 else 99.9
            cpk = min(cpu_np, cpl_np)
            status = "🟢 Capable" if cpk >= 1.33 else ("🟡 Monitor" if cpk >= 1.0 else "🔴 Critical")

        resumen.append({
            "Reference": ref, "Criterion": crit, "N": n_datos,
            "NC_Out_of_Limits": fuera_rango,
            "Mean": round(media, 4), "StdDev": round(sigma, 4),
            "Cpk": round(cpk, 3) if not np.isnan(cpk) else np.nan,
            "Status": status, "Method": metodo,
            "LSL": lsl, "USL": usl,
            # Keep legacy keys for PDF generator
            "Referencia": ref, "Criterio": crit,
            "Media": round(media, 4), "Sigma": round(sigma, 4),
            "Status_Criterio": status, "Método": metodo,
        })
    return pd.DataFrame(resumen)


def resumir_por_referencia(df_criterios):
    resumen_ref = []
    for ref, grupo in df_criterios.groupby('Reference'):
        grupo_var = grupo[~grupo['Status'].str.contains("Not Applicable")]
        if not grupo_var.empty:
            min_cpk = grupo_var['Cpk'].min()
            criticos = len(grupo_var[grupo_var['Status'].str.contains("Critical")])
            status = ("🟢 Random Sampling (AQL)"
                      if min_cpk >= 1.33 else
                      ("🟡 Increased Surveillance"
                       if min_cpk >= 1.0 else
                       "🔴 100% Inspection Required"))
        else:
            min_cpk = np.nan
            criticos = 0
            status = "🔵 Attribute Only"

        resumen_ref.append({
            "Reference": ref,
            "Total Criteria": len(grupo),
            "Critical Criteria": criticos,
            "Worst Cpk": round(min_cpk, 3) if not np.isnan(min_cpk) else np.nan,
            "Sampling Decision": status,
            # Legacy
            "Referencia": ref, "Status_Global": status,
        })
    return pd.DataFrame(resumen_ref)


def calcular_tendencia_evolutiva(df, lsl, usl, ventana=15):
    df = df.sort_values('Fecha')
    if len(df) < ventana:
        return pd.DataFrame()
    datos, fechas, res = df['Medición'].values, df['Fecha'].values, []
    for i in range(len(df) - ventana + 1):
        seg = datos[i: i + ventana]
        mu, sig = np.mean(seg), np.std(seg, ddof=1)
        cpk = np.nan if sig == 0 else min((usl - mu) / (3 * sig), (mu - lsl) / (3 * sig))
        res.append({'Fecha': fechas[i + ventana - 1], 'Cpk_Movil': cpk})
    return pd.DataFrame(res)


# ============================================================
# PDF CERTIFICATE GENERATOR
# ============================================================

class PDF(FPDF):
    def header(self):
        if os.path.exists("logo_empresa.png"):
            self.image("logo_empresa.png", 10, 8, 30)
        self.set_font('Arial', 'B', 14)
        self.cell(0, 5, 'SigmaCheck Enterprise — Statistical Analysis Certificate', 0, 1, 'R')
        self.set_font('Arial', '', 10)
        self.cell(0, 5, 'Statistical Process Control (SPC) | Quality Intelligence', 0, 1, 'R')
        self.cell(0, 5, f'Issued: {datetime.now().strftime("%Y-%m-%d %H:%M")}', 0, 1, 'R')
        self.ln(10)
        self.set_draw_color(0, 51, 102)
        self.set_line_width(0.5)
        self.line(10, 30, 200, 30)
        self.ln(5)

    def footer(self):
        self.set_y(-20)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 4, 'Auto-generated by SigmaCheck Enterprise | Quality Intelligence Platform', 0, 1, 'C')
        self.cell(0, 4, f'Page {self.page_no()}', 0, 0, 'C')


def generar_pdf_auditoria(ref, crit, stats_dict, fig_control, fig_hist):
    pdf = PDF()
    pdf.add_page()

    fill_color = (230, 240, 255)
    pdf.set_fill_color(*fill_color)

    # Section 1
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, " 1. PART IDENTIFICATION", 0, 1, 'L', fill=True)
    pdf.ln(2)
    pdf.set_font("Arial", '', 10)
    pdf.cell(45, 6, "Reference:", 0, 0)
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(0, 6, str(ref).encode('latin-1', 'replace').decode('latin-1'), 0, 1)
    pdf.set_font("Arial", '', 10)
    pdf.cell(45, 6, "Evaluated Criterion:", 0, 0)
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(0, 6, str(crit).encode('latin-1', 'replace').decode('latin-1'), 0, 1)
    pdf.ln(5)

    # Section 2
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, " 2. PROCESS PARAMETERS & CAPABILITY", 0, 1, 'L', fill=True)
    pdf.ln(2)
    pdf.set_font("Arial", '', 10)
    pdf.cell(38, 6, "Lower Spec. (LSL):", border=1)
    pdf.cell(25, 6, f"{stats_dict['LSL']:.4f}", border=1, align='C')
    pdf.cell(30, 6, "Process Mean:", border=1)
    pdf.cell(25, 6, f"{stats_dict['Media']:.4f}", border=1, align='C')
    pdf.cell(32, 6, "Sample Size (N):", border=1)
    pdf.cell(25, 6, f"{stats_dict['N']}", border=1, align='C')
    pdf.ln()
    pdf.cell(38, 6, "Upper Spec. (USL):", border=1)
    pdf.cell(25, 6, f"{stats_dict['USL']:.4f}", border=1, align='C')
    pdf.cell(30, 6, "Std. Deviation:", border=1)
    pdf.cell(25, 6, f"{stats_dict['Sigma']:.4f}", border=1, align='C')
    pdf.cell(32, 6, "Calc. Method:", border=1)
    pdf.cell(25, 6, f"{str(stats_dict['Método'])[:15]}", border=1, align='C')
    pdf.ln(10)

    status_clean = (stats_dict['Status_Criterio']
                    .replace("🟢", "").replace("🔴", "").replace("🟡", "").replace("🔵", "").strip())
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(40, 10, "Cpk Index:", 0, 0)
    color_txt = (0, 128, 0) if "Capable" in status_clean else (200, 0, 0)
    pdf.set_text_color(*color_txt)
    cpk_val = stats_dict['Cpk']
    pdf.cell(30, 10, f"{cpk_val:.2f}" if not (isinstance(cpk_val, float) and np.isnan(cpk_val)) else "N/A", 0, 0)
    pdf.cell(40, 10, "FINAL VERDICT:", 0, 0)
    pdf.cell(0, 10, status_clean.upper(), 0, 1)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    # Section 3 — Charts
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, " 3. GRAPHICAL EVIDENCE (CONTROL CHART & DISTRIBUTION)", 0, 1, 'L', fill=True)
    pdf.ln(5)

    temp_dir = tempfile.gettempdir()
    ruta_line = os.path.join(temp_dir, "sc_temp_line.png")
    ruta_hist = os.path.join(temp_dir, "sc_temp_hist.png")
    try:
        fig_control.write_image(ruta_line, width=900, height=400, scale=2)
        fig_hist.write_image(ruta_hist, width=900, height=400, scale=2)
        pdf.image(ruta_line, x=10, w=190)
        pdf.ln(2)
        pdf.image(ruta_hist, x=10, w=190)
    except Exception as e:
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(0, 10, f"[Charts unavailable. Verify 'kaleido' install. Error: {e}]", 0, 1)
    finally:
        for p in [ruta_line, ruta_hist]:
            if os.path.exists(p):
                os.remove(p)

    # Signatures
    pdf.ln(15)
    pdf.set_font("Arial", '', 10)
    pdf.cell(95, 5, "___________________________________", 0, 0, 'C')
    pdf.cell(95, 5, "___________________________________", 0, 1, 'C')
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(95, 5, "Reviewed by (Quality Engineering)", 0, 0, 'C')
    pdf.cell(95, 5, "Approved by (Technical Director)", 0, 1, 'C')

    return pdf.output(dest="S").encode("latin-1")


# ============================================================
# UI — SIDEBAR
# ============================================================

st.sidebar.image("https://img.icons8.com/fluency/96/dna-helix.png", width=60)
st.sidebar.markdown("## SigmaCheck Enterprise")
st.sidebar.markdown(
    '<span class="demo-badge">⚠️ Demo Mode — Synthetic Data</span>',
    unsafe_allow_html=True
)
st.sidebar.markdown("---")
st.sidebar.title("🎛️ Control Panel")

col1, col2 = st.sidebar.columns(2)
f_ini = col1.date_input("Start", datetime.now() - timedelta(days=90))
f_fin = col2.date_input("End", datetime.now())

if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

# ============================================================
# UI — MAIN HEADER
# ============================================================

col_logo, col_titulo = st.columns([1, 5])
with col_logo:
    st.image("https://img.icons8.com/fluency/96/dna-helix.png", width=80)
with col_titulo:
    st.title("SigmaCheck | Quality Intelligence")
    st.markdown("**Statistical Process Validation & Dynamic Sampling System**")
    st.markdown(
        '<span class="demo-badge">🔬 Demo Mode — Simulated orthopedic implant manufacturing data</span>',
        unsafe_allow_html=True
    )

st.markdown("---")

# ============================================================
# DATA LOAD
# ============================================================

df_raw = generar_datos_sinteticos(f_ini, f_fin)

familias = sorted(df_raw['Linea'].unique().astype(str))
familia_sel = st.sidebar.selectbox("Product Line", familias)

df_familia = df_raw[df_raw['Linea'] == familia_sel]
df_criterios = analizar_criterios(df_familia)

if df_criterios.empty:
    st.info("Insufficient data for this product line.")
    st.stop()

df_refs = resumir_por_referencia(df_criterios)

# ============================================================
# KPI CARDS
# ============================================================

c1, c2, c3, c4 = st.columns(4)
total = len(df_refs)
aptas = len(df_refs[df_refs['Sampling Decision'].str.contains("AQL")])
vigilancia = len(df_refs[df_refs['Sampling Decision'].str.contains("Surveillance")])
criticas = len(df_refs[df_refs['Sampling Decision'].str.contains("100%")])

c1.metric("Total References", total)
c2.metric("✅ Random Sampling (AQL)", aptas)
c3.metric("⚠️ Increased Surveillance", vigilancia)
c4.metric("🚨 100% Inspection", criticas, delta_color="inverse")

# ============================================================
# REFERENCE STATUS MAP
# ============================================================

st.markdown("### 📋 Reference Status Map")


def color_row(row):
    s = row['Sampling Decision']
    if 'AQL' in s:
        bg = '#d1e7dd'
    elif 'Surveillance' in s:
        bg = '#fff3cd'
    elif '100%' in s:
        bg = '#f8d7da'
    else:
        bg = '#cce5ff'
    return [f'background-color: {bg}'] * len(row)


display_cols = ['Reference', 'Total Criteria', 'Critical Criteria', 'Worst Cpk', 'Sampling Decision']
st.dataframe(
    df_refs[display_cols].style
    .apply(color_row, axis=1)
    .format({"Worst Cpk": "{:.2f}"}, na_rep="N/A"),
    use_container_width=True
)

# ============================================================
# DRILL-DOWN — REFERENCE AUDIT
# ============================================================

st.markdown("---")
st.subheader("🔎 Reference Audit")

c_buscar, c_seleccionar = st.columns([1, 2])
with c_buscar:
    busqueda = st.text_input("🔍 Search Reference (type code/name):", "")

todas_las_refs = df_refs['Reference'].unique().tolist()
opciones_filtradas = (
    [r for r in todas_las_refs if busqueda.upper() in str(r).upper()]
    if busqueda else todas_las_refs
)

if busqueda and not opciones_filtradas:
    st.warning(f"No reference found containing: '{busqueda}'")

with c_seleccionar:
    ref_sel = st.selectbox("Select Reference to audit:", opciones_filtradas)

if ref_sel:
    df_crit_ref = df_criterios[df_criterios['Reference'] == ref_sel]

    def color_crit(row):
        s = row['Status']
        if 'Capable' in s:   return ['background-color: #d1e7dd'] * len(row)
        if 'Monitor' in s:   return ['background-color: #fff3cd'] * len(row)
        if 'Critical' in s:  return ['background-color: #f8d7da'] * len(row)
        return ['background-color: #cce5ff'] * len(row)

    display_crit = ['Criterion', 'N', 'NC_Out_of_Limits', 'Cpk', 'Method', 'Status']
    st.dataframe(
        df_crit_ref[display_crit].style
        .apply(color_crit, axis=1)
        .format({"Cpk": "{:.2f}"}, na_rep="N/A"),
        use_container_width=True
    )

    crit_sel = st.selectbox("Select Criterion to chart:", df_crit_ref['Criterion'].unique())

    if crit_sel:
        df_chart = df_familia[
            (df_familia['Referencia'] == ref_sel) &
            (df_familia['CRITERIO'] == crit_sel)
        ].sort_values('Fecha')

        stats_c = df_crit_ref[df_crit_ref['Criterion'] == crit_sel].iloc[0]

        tab1, tab2 = st.tabs(["📉 Control Chart & Cpk Trend", "📊 Distribution Histogram"])

        with tab1:
            c_izq, c_der = st.columns([2, 1])
            with c_izq:
                fig = px.line(df_chart, x='Fecha', y='Medición',
                              markers=True, title=f"X-Bar Control Chart — {crit_sel}")
                fig.add_hline(y=stats_c['USL'], line_color="red", line_dash="dash",
                              annotation_text="USL", annotation_position="top right")
                fig.add_hline(y=stats_c['LSL'], line_color="red", line_dash="dash",
                              annotation_text="LSL", annotation_position="bottom right")
                fig.add_hline(y=stats_c['Media'], line_color="green",
                              annotation_text=f"Mean={stats_c['Media']:.4f}",
                              annotation_position="top left")
                fig.update_layout(xaxis_title="Date", yaxis_title="Measurement")
                st.plotly_chart(fig, use_container_width=True)

            with c_der:
                df_tend = calcular_tendencia_evolutiva(
                    df_chart, stats_c['LSL'], stats_c['USL'], ventana=5
                )
                if not df_tend.empty:
                    fig_t = px.area(df_tend, x='Fecha', y='Cpk_Movil',
                                    title="Cpk Rolling Trend (n=5 batches)")
                    fig_t.add_hline(y=1.33, line_color="red", line_dash="dot",
                                    annotation_text="Cpk=1.33 threshold")
                    fig_t.add_hline(y=1.0, line_color="orange", line_dash="dot",
                                    annotation_text="Cpk=1.0")
                    fig_t.update_layout(yaxis_title="Cpk")
                    st.plotly_chart(fig_t, use_container_width=True)
                else:
                    st.info("Not enough data for trend analysis.")

            # Method indicator
            metodo = stats_c['Método']
            if "Non-Param" in str(metodo):
                st.info(
                    "📐 **ISO 22514-2 Non-Parametric method applied.** "
                    "Shapiro-Wilk test detected a non-normal distribution (asymmetric process). "
                    "Cpk calculated from actual data percentiles (P0.135 / P50 / P99.865) "
                    "instead of mean ± 3σ, preventing false rejections on intentionally biased processes."
                )
            else:
                st.success(
                    f"📊 **Standard Gaussian method applied.** "
                    f"Data confirmed normal (Shapiro-Wilk p > 0.05). Cpk = {stats_c['Cpk']:.3f}"
                )

        with tab2:
            fig_h = go.Figure()
            fig_h.add_trace(go.Histogram(
                x=df_chart['Medición'], nbinsx=30,
                marker_color='#0056b3', opacity=0.75, name='Measurements'
            ))
            fig_h.add_vline(x=stats_c['USL'], line_color="red", line_dash="dash",
                            annotation_text="USL")
            fig_h.add_vline(x=stats_c['LSL'], line_color="red", line_dash="dash",
                            annotation_text="LSL")
            fig_h.add_vline(x=stats_c['Media'], line_color="green", line_width=2,
                            annotation_text=f"Mean")
            fig_h.update_layout(
                title=f"Frequency Distribution — {crit_sel} ({stats_c['Método']})",
                xaxis_title="Measurement", yaxis_title="Count",
                bargap=0.05
            )
            st.plotly_chart(fig_h, use_container_width=True)

        # PDF Export
        st.markdown("<br>", unsafe_allow_html=True)
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            if st.button("📄 Generate Analysis Certificate (PDF)", use_container_width=True):
                with st.spinner("Compiling charts and generating official document..."):
                    try:
                        pdf_bytes = generar_pdf_auditoria(
                            ref_sel, crit_sel, stats_c, fig, fig_h
                        )
                        b64 = base64.b64encode(pdf_bytes).decode()
                        fecha_str = datetime.now().strftime("%Y%m%d")
                        nombre = f"CoA_{ref_sel}_{crit_sel}_{fecha_str}.pdf".replace(" ", "_")
                        href = (
                            f'<a href="data:application/octet-stream;base64,{b64}" '
                            f'download="{nombre}"><button style="width:100%;background-color:#0056b3;'
                            f'color:white;border:none;padding:12px;border-radius:5px;'
                            f'font-weight:bold;cursor:pointer;">📥 Download Certificate PDF</button></a>'
                        )
                        st.markdown(href, unsafe_allow_html=True)
                    except Exception as e:
                        st.error(f"PDF generation error: {e}. Verify 'kaleido' is installed.")

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align:center; color:#888; font-size:12px;'>
    SigmaCheck Enterprise v1.0-demo &nbsp;|&nbsp;
    Built with Python · Streamlit · Plotly · SciPy &nbsp;|&nbsp;
    Author: Juan Felipe Acosta Álvarez &nbsp;|&nbsp;
    Statistical engine: Gaussian + ISO 22514-2 Non-Parametric
    </div>
    """,
    unsafe_allow_html=True
)
