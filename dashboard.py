import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os, json, base64
from pathlib import Path

st.set_page_config(page_title="Control de Consumos · ARCSAS", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

ROJO    = "#E57373"; VERDE   = "#3A9E6F"; AZUL    = "#2B6CB0"
NARANJA = "#E8A020"; ROJO_L  = "#FDECEA"; VERDE_L = "#E6F4EE"
AZUL_L  = "#EBF2FA"; FONDO   = "#F2F5F9"; CARD    = "#FFFFFF"
TEXTO   = "#1E2535"; GRIS    = "#7A8499"; BORDE   = "#DDE3ED"

RUTA_WA  = r"C:\Users\SISTEMAS\Documents\Consumos\consumos_whatsapp.xlsx"
RUTA_SMS = r"C:\Users\SISTEMAS\Documents\Consumos\consumos_sms.xlsx"
RUTA_TS  = Path(r"C:\Users\SISTEMAS\Documents\Automatizacion_Consumos\ultima_actualizacion.json")

# Mapeo usuario → cartera(s) que maneja, para filtro por persona
# Formato: usuario → lista de tuplas (Departamento, Sede)
USUARIOS_WA = {
    "Jhon David Ochoa Silva":           [("Banco W", "Bello")],
    "Sergio Danny Cuartas ":            [("Coopantex", "Bello"),("Cooperativa Financiera de Antioquia", "Bello"),("CFA (Jurídico)", "Bello"),("Cotrafa", "Bello"),("Crédito 365", "Bello"),("Doctor Peso", "Bello"),("Instacredit", "Bello")],
    "Katherine Gomez Velasquez":        [("Coopantex (Jurídico)", "Bello"),("Cotrafa (Jurídico)", "Bello"),("Flex Fintech (Jurídico)", "Bello"),("Garnet (Jurídico)", "Bello"),("Fondo Regional de Garantias del Tolima (Jurídico)", "Bello"),("Servireencauche (Jurídico)", "Bello")],
    "John Alexis Guarin Betancur":      [("Crédito 365", "Bello"),("Crédito 365 Propia 1", "Bello"),("Crédito 365 Propia 2", "Bello"),("Doctor Peso", "Bello")],
    "John Daniel Vasco Granados":       [("Dr.Peso Propia 1", "Bello"),("Dr.Peso Propia 2", "Bello"),("Dr.Peso Propia 3", "Bello"),("Dr.Peso Propia 8", "Bello"),("Dr.Peso Propia 9", "Bello"),("Garnet Propia 1", "Bello")],
    "John Alexander Martinez ":         [("Findorse", "Cali"),("Flex Fintech", "Cali"),("Rapicredit", "Cali")],
    "Leidy Johana Torres Osorio":       [("Findorse", "Bello")],
    "Ana Lucia Gomez Lopez":            [("Flex Fintech", "Bello"),("Garnet", "Bello")],
    "Maria Alejandra Sanchez Martinez": [("Grupo Tv Max", "Bello"),("Rapicredit", "Bello")],
    "German Antonio Robayo Cossio":     [("Rapicredit", "Bello")],
    "Omar Esneider Ospina Guzman":      [("Rapiflex Preventivo", "Bello")],
    "Giver Duban Cifuentes Fernandez":  [("Garnet Propia 1", "Bello")],
}
USUARIOS_SMS = {
    "Jhon David Ochoa Silva":      [("Banco W", "Bello")],
    "Sergio Danny Cuartas":        [("Coopantex", "Bello"),("Cooperativa Financiera de Antioquia", "Bello"),("CFA (Jurídico)", "Bello"),("Cotrafa", "Bello"),("Crédito 365", "Bello"),("Doctor Peso", "Bello"),("Instacredit", "Bello")],
    "Katherine Gomez Velasquez":   [("Coopantex (Jurídico)", "Bello"),("Cotrafa (Jurídico)", "Bello"),("Flex Fintech (Jurídico)", "Bello"),("Garnet (Jurídico)", "Bello"),("Fondo Regional de Garantias del Tolima (Jurídico)", "Bello"),("Servireencauche (Jurídico)", "Bello")],
    "John Alexis Guarin Betancur": [("Crédito 365", "Bello"),("Crédito 365 Propia 1", "Bello"),("Crédito 365 Propia 2", "Bello"),("Doctor Peso", "Bello")],
    "John Daniel Vasco Granados":  [("Dr.Peso Propia 1", "Bello"),("Dr.Peso Propia 2", "Bello"),("Dr.Peso Propia 3", "Bello"),("Dr.Peso Propia 8", "Bello"),("Dr.Peso Propia 9", "Bello")],
    "John Alexander Martinez":     [("Findorse", "Cali"),("Flex Fintech", "Cali"),("Rapicredit", "Cali")],
    "Leidy Torres":                [("Findorse", "Bello")],
    "Ana Lucia Gomez Lopez":       [("Flex Fintech", "Bello"),("Garnet", "Bello")],
    "Alejandra Sanchez":           [("Grupo Tv Max", "Bello"),("Rapicredit", "Bello")],
    "German Antonio Robayo":       [("Rapicredit", "Bello")],
    "Omar Esneider Ospina Guzman": [("Rapiflex Preventivo", "Bello")],
}

def logo_b64():
    ruta = Path(__file__).parent / "logo_corto.png"
    if ruta.exists():
        return base64.b64encode(ruta.read_bytes()).decode()
    return None

logo      = logo_b64()
logo_html = f'<img src="data:image/png;base64,{logo}" style="height:44px;margin-right:14px;vertical-align:middle;">'

def leer_ts():
    try:
        if RUTA_TS.exists():
            d = json.loads(RUTA_TS.read_text(encoding="utf-8"))
            return d.get("sms","Sin registro"), d.get("wa","Sin registro")
    except: pass
    return "Sin registro", "Sin registro"

ult_sms, ult_wa = leer_ts()

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
html,body,[class*="css"]{{font-family:'Plus Jakarta Sans',sans-serif;color:{TEXTO};}}
.stApp{{background:{FONDO};}}
[data-testid="stSidebar"]{{background:{CARD}!important;border-right:1px solid {BORDE};}}
[data-testid="stSidebar"] *{{color:{TEXTO}!important;}}
.block-container{{padding-top:1.5rem;padding-left:2rem;padding-right:2rem;}}
.app-header{{display:flex;align-items:center;background:white;border-radius:14px;padding:16px 24px;margin-bottom:20px;border:1px solid {BORDE};box-shadow:0 1px 4px rgba(0,0,0,0.06);}}
.header-title{{font-size:20px;font-weight:700;color:{TEXTO};}}
.header-sub{{font-size:12px;color:{GRIS};margin-top:2px;}}
.metric-card{{background:white;border-radius:12px;padding:16px 18px;border:1px solid {BORDE};box-shadow:0 1px 3px rgba(0,0,0,0.05);border-top:3px solid var(--c);}}
.metric-label{{font-size:11px;font-weight:600;letter-spacing:1px;text-transform:uppercase;color:{GRIS};margin-bottom:6px;}}
.metric-value{{font-family:'JetBrains Mono',monospace;font-size:22px;font-weight:500;color:{TEXTO};line-height:1;}}
.metric-sub{{font-size:11px;color:{GRIS};margin-top:4px;}}
.sec-title{{font-size:11px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{GRIS};margin:18px 0 8px 0;padding-bottom:6px;border-bottom:1px solid {BORDE};}}
.stTabs [data-baseweb="tab-list"]{{background:white;border-radius:10px;padding:4px 6px;border:1px solid {BORDE};gap:4px;}}
.stTabs [data-baseweb="tab"]{{background:transparent;color:{GRIS};border-radius:8px;font-weight:500;font-size:14px;padding:8px 18px;}}
.stTabs [aria-selected="true"]{{background:{AZUL_L}!important;color:{AZUL}!important;font-weight:600!important;}}
.stSelectbox>label{{color:{GRIS}!important;font-size:12px!important;font-weight:600!important;letter-spacing:0.8px;text-transform:uppercase;}}
.ts-box{{background:white;border:1px solid {BORDE};border-radius:10px;padding:12px 16px;font-size:12px;color:{GRIS};margin-top:16px;}}
.ts-box b{{color:{TEXTO};}}
</style>
""", unsafe_allow_html=True)

st.markdown(f'<div class="app-header">{logo_html}<div><div class="header-title">Control de Consumos</div><div class="header-sub">Dashboard de seguimiento · SMS & WhatsApp</div></div></div>', unsafe_allow_html=True)

# ── Sidebar con filtros ───────────────────────────────────────────────────────
with st.sidebar:
    if logo:
        st.markdown(
            f'<div style="text-align:center;padding:12px 0 16px 0;">'
            f'<img src="data:image/png;base64,{logo}" style="height:52px;">'
            f'</div>',
            unsafe_allow_html=True
        )
    
    st.markdown(f"""
    <div class="ts-box">
        <b>Ultima actualizacion</b><br><br>
        💬 SMS<br><b>{ult_sms}</b><br><br>
        📱 WhatsApp<br><b>{ult_wa}</b>
    </div>
    """, unsafe_allow_html=True)


def mostrar_dashboard(ruta_archivo, precio_unidad, color_acento, usuarios_map):
    if not os.path.exists(ruta_archivo):
        st.info(f"Archivo no encontrado: {ruta_archivo}")
        return
    try:
        df = pd.read_excel(ruta_archivo)
    except Exception as e:
        st.error(f"Error: {e}"); return

    for col in ["Presupuesto en Dinero","Presupuesto en unidades",
                "Consumo en Dinero","Consumo en Unidades",
                "Restante en Dinero","Restante en Unidades"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df = df[~df["Departamento"].astype(str).str.lower().str.contains("total", na=False)]

    # ── Filtros dinámicos dentro del tab ──────────────────────────────────────
    f1, f2, f3 = st.columns(3)

    with f1:
        sedes_tab = ["Todas"] + sorted(df["Sede"].dropna().unique().tolist())
        sel_sede  = st.selectbox("Sede", sedes_tab, key=f"sede_{precio_unidad}")

    with f2:
        df_sede = df if sel_sede == "Todas" else df[df["Sede"] == sel_sede]
        deptos  = ["Todos"] + sorted(df_sede["Departamento"].dropna().unique().tolist())
        sel_depto = st.selectbox("Departamento", deptos, key=f"depto_{precio_unidad}")

    with f3:
        personas = ["Todas"] + sorted(usuarios_map.keys())
        sel_persona = st.selectbox("Persona", personas, key=f"persona_{precio_unidad}")

    # Aplicar filtros
    df_f = df.copy()
    if sel_sede    != "Todas": df_f = df_f[df_f["Sede"] == sel_sede]
    if sel_depto   != "Todos": df_f = df_f[df_f["Departamento"] == sel_depto]
    if sel_persona != "Todas":
        carteras_tuplas = usuarios_map.get(sel_persona, [])
        # Filtrar por tuplas (Departamento, Sede)
        mask = pd.Series([False] * len(df_f), index=df_f.index)
        for depto, sede in carteras_tuplas:
            mask |= (df_f["Departamento"] == depto) & (df_f["Sede"] == sede)
        df_f = df_f[mask]

    if df_f.empty:
        st.warning("No hay datos para los filtros seleccionados."); return

    df_f = df_f.sort_values("Consumo en Unidades", ascending=False)
    
    # Detectar si hay filtros activos
    has_filters = sel_sede != "Todas" or sel_depto != "Todos" or sel_persona != "Todas"

    # ── KPIs ──────────────────────────────────────────────────────────────────
    def formato_colombiano(valor):
        return f"{valor:,.0f}".replace(",", ".")

    st.markdown('<div class="sec-title">Resumen</div>', unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)

    ppto_u  = df_f["Presupuesto en unidades"].sum()
    cons_u  = df_f["Consumo en Unidades"].sum()
    rest_u  = df_f["Restante en Unidades"].sum()
    pct     = (cons_u / ppto_u * 100) if ppto_u > 0 else 0
    ppto_d  = df_f["Presupuesto en Dinero"].sum()
    cons_d  = df_f["Consumo en Dinero"].sum()
    rest_d  = df_f["Restante en Dinero"].sum()
    cr      = VERDE if rest_u >= 0 else ROJO
    con_u = ppto_u - cons_u
    pc = VERDE if pct <=80 else (NARANJA if pct <= 100 else ROJO)

    with k1:
        cd = VERDE if rest_d >= 0 else ROJO
        st.markdown(f'<div class="metric-card" style="--c:{cd}"><div class="metric-label">Consumo en Dinero</div><div class="metric-value" style="color:{cd};font-size:18px">${formato_colombiano(cons_d)}</div><div class="metric-sub">Presupuesto: ${formato_colombiano(ppto_d)}</div></div>', unsafe_allow_html=True)
    with k2:
        cd = VERDE if rest_d >= 0 else ROJO
        st.markdown(f'<div class="metric-card" style="--c:{cd}"><div class="metric-label">Restante de consumo</div><div class="metric-value" style="color:{cd}">${formato_colombiano(rest_d)}</div><div class="metric-sub">Porcentaje consumido: {pct:.1f}%</div></div>', unsafe_allow_html=True)
    with k3:
        cd = VERDE if cons_u < ppto_u else ROJO
        st.markdown(f'<div class="metric-card" style="--c:{cd}"><div class="metric-label">Consumo en Unidades</div><div class="metric-value" style="color:{cd}">{formato_colombiano(cons_u)}</div><div class="metric-sub">Presupuesto: {formato_colombiano(ppto_u)}</div></div>', unsafe_allow_html=True)
    with k4:
        st.markdown(f'<div class="metric-card" style="--c:{cr}"><div class="metric-label">Restante unidades</div><div class="metric-value" style="color:{cr}">{formato_colombiano(rest_u)}</div><div class="metric-sub">{"Dentro del Presupuesto" if rest_u>=0 else "Excedido"}</div></div>', unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── Gráfica 1: Restante por cartera (horizontal) ──────────────────────────
    cg1, cg2 = st.columns(2)
    
    # ── Gráfica 2: % consumido ────────────────────────────────────────────────
    with cg1:
        df_p  = df_f.copy()
        def calcular_pct(row):
            if row["Presupuesto en unidades"] > 0:
                return round(row["Consumo en Unidades"] / row["Presupuesto en unidades"] * 100, 1)
            elif row["Consumo en Unidades"] > 0:
                return round(row["Consumo en Unidades"], 1)
            return 0.0
        df_p["pct"] = df_p.apply(calcular_pct, axis=1)
        df_p  = df_p.sort_values("pct", ascending=True)
        etiq2 = [f"{row['Departamento']} ({row['Sede']})" for _, row in df_p.iterrows()]
        cp    = [ROJO if v>=100 else NARANJA if v>=80 else VERDE for v in df_p["pct"]]
        altura_g1 = 250 if has_filters else max(200, len(df_p) * 35 + 100)

        fig2 = go.Figure(go.Bar(
            x=df_p["pct"], y=etiq2, orientation="h", marker_color=cp,
            text=[f"{v:.1f}%" for v in df_p["pct"]],
            textposition="outside", textfont=dict(color="#1E2535", size=12),
        ))
        fig2.add_vline(x=100, line_dash="dash", line_color=ROJO, line_width=1.5, opacity=0.5)
        fig2.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            font=dict(family="Plus Jakarta Sans", color=GRIS, size=11),
            margin=dict(l=10, r=70, t=40, b=10),
            title=dict(text="% Consumido por cartera", font=dict(color=TEXTO, size=13)),
            xaxis=dict(gridcolor=BORDE, linecolor=BORDE, ticksuffix="%"),
            yaxis=dict(gridcolor=BORDE, linecolor=BORDE, tickangle=0),
            height=altura_g1,
        )
        st.plotly_chart(fig2, use_container_width=True)
        
    with cg2:
        df_r   = df_f.sort_values("Restante en Unidades", ascending=True)
        max_p  = df_r["Presupuesto en unidades"].max() or 1
        colores= [ROJO if v<0 else NARANJA if v < max_p*0.1 else VERDE for v in df_r["Restante en Unidades"]]
        etiq   = [f"{row['Departamento']} ({row['Sede']})" for _, row in df_r.iterrows()]
        altura_g2 = 250 if has_filters else max(200, len(df_r) * 35 + 100)

        fig1 = go.Figure(go.Bar(
            x=df_r["Restante en Unidades"], y=etiq,
            orientation="h", marker_color=colores,
            text=[f"{v:,.0f}" for v in df_r["Restante en Unidades"]],
            textposition="outside", textfont=dict(color="#1E2535", size=12),
        ))
        fig1.add_vline(x=0, line_color=ROJO, line_width=1.5, opacity=0.5)
        fig1.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            font=dict(family="Plus Jakarta Sans", color=GRIS, size=11),
            margin=dict(l=10, r=80, t=40, b=10),
            title=dict(text="Unidades restantes por cartera", font=dict(color=TEXTO, size=13)),
            xaxis=dict(gridcolor=BORDE, linecolor=BORDE),
            yaxis=dict(gridcolor=BORDE, linecolor=BORDE, tickangle=0),
            height=altura_g2,
        )
        st.plotly_chart(fig1, use_container_width=True)

    # ── Tabla ────────────────────────────────────────────────────────────────
    
    st.markdown('<div class="sec-title">Detalle</div>', unsafe_allow_html=True)
    df_t = df_f[["Departamento","Sede","Presupuesto en unidades","Consumo en Unidades",
                 "Restante en Unidades","Presupuesto en Dinero","Consumo en Dinero","Restante en Dinero"]].copy()
    def calcular_pct_tabla(row):
        if row["Presupuesto en unidades"] > 0:
            return round(row["Consumo en Unidades"] / row["Presupuesto en unidades"] * 100, 1)
        elif row["Consumo en Unidades"] > 0:
            return round(row["Consumo en Unidades"], 1)
        return 0.0
    df_t["% Avance"] = df_t.apply(calcular_pct_tabla, axis=1)

    def ca(v): return f"color:{ROJO};font-weight:600" if v>100 else (f"color:{NARANJA};font-weight:600" if v>80 else f"color:{VERDE};font-weight:600")
    def cr2(v): return f"color:{ROJO};font-weight:600" if v<0 else f"color:{VERDE}"

    st.dataframe(
        df_t.style.format({
    "Presupuesto en unidades": lambda x: formato_colombiano(x),
    "Consumo en Unidades": lambda x: formato_colombiano(x),
    "Restante en Unidades": lambda x: formato_colombiano(x),
    "Presupuesto en Dinero": lambda x: "$" + formato_colombiano(x),
    "Consumo en Dinero": lambda x: "$" + formato_colombiano(x),
    "Restante en Dinero": lambda x: "$" + formato_colombiano(x),
    "% Avance": lambda x: f"{x:.1f}%"
}).applymap(ca, subset=["% Avance"]).applymap(cr2, subset=["Restante en Unidades","Restante en Dinero"]),
        use_container_width=True, hide_index=True,
    )


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_wa, tab_sms = st.tabs(["📱 WhatsApp", "💬 SMS"])

with tab_wa:
    mostrar_dashboard(RUTA_WA, 68, VERDE, USUARIOS_WA)

with tab_sms:
    mostrar_dashboard(RUTA_SMS, 6.3, AZUL, USUARIOS_SMS)