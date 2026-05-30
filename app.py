"""
app.py — Trabajo Final: Visualización de Datos (MIARFID)
Atlas del Patrimonio Mundial UNESCO
Autor: Jordi Linares Carrasquer

Dataset:
  - UNESCO World Heritage Sites (unesco_world_heritage.csv)

Librerías:
  streamlit, pandas, numpy, plotly
"""
import streamlit as st

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN DE PÁGINA  (debe ser la primera llamada a Streamlit)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Atlas del Patrimonio Mundial UNESCO",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Trabajo Final · Visualización de Datos · MIARFID",
    },
)

# ─────────────────────────────────────────────────────────────────────────────
# ESTILOS CSS GLOBALES (Dark Mode Premium)
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Importar fuente premium ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@300;400;600;700&display=swap');

    /* ── Fondo global ── */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #0E1117 !important;
        font-family: 'Inter', sans-serif;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #0E1117 100%) !important;
        border-right: 1px solid #1F2937;
    }

    /* ── Header de página ── */
    .page-header {
        padding: 1.2rem 0 0.4rem 0;
        margin-bottom: 0.5rem;
    }
    .page-icon {
        font-size: 2.4rem;
        display: block;
        margin-bottom: 0.3rem;
    }
    .page-header h1 {
        font-family: 'Outfit', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 50%, #F472B6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 0.2rem 0;
        line-height: 1.2;
    }
    .page-subtitle {
        color: #9CA3AF;
        font-size: 0.95rem;
        margin: 0;
    }

    /* ── Tarjetas métricas ── */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1F2937 0%, #111827 100%);
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(96,165,250,0.15);
    }
    [data-testid="stMetricLabel"] {
        color: #9CA3AF !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    [data-testid="stMetricValue"] {
        color: #F9FAFB !important;
        font-size: 1.4rem !important;
        font-weight: 700 !important;
        font-family: 'Outfit', sans-serif;
    }
    [data-testid="stMetricDelta"] {
        color: #60A5FA !important;
        font-size: 0.78rem !important;
    }

    /* ── Selectbox / Slider ── */
    [data-testid="stSelectbox"] label,
    [data-testid="stSlider"] label,
    [data-testid="stMultiSelect"] label,
    [data-testid="stCheckbox"] label {
        color: #D1D5DB !important;
        font-size: 0.88rem;
        font-weight: 500;
    }

    /* ── Separadores ── */
    hr {
        border-color: #1F2937 !important;
    }

    /* ── Títulos de sección ── */
    h4 {
        color: #E5E7EB !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: 1.05rem;
        margin-top: 0.5rem;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #111827; }
    ::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #4B5563; }

    /* ── Info box ── */
    [data-testid="stInfo"] {
        background: #1E3A5F !important;
        border: 1px solid #2563EB !important;
        border-radius: 8px;
        color: #BFDBFE !important;
    }

    /* ── Logo sidebar ── */
    .sidebar-logo {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .sidebar-logo h2 {
        font-family: 'Outfit', sans-serif;
        font-size: 1.2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0.3rem 0 0 0;
    }
    .sidebar-logo p {
        color: #6B7280;
        font-size: 0.72rem;
        margin: 0;
    }

    /* ── Nav buttons ── */
    div[data-testid="stSidebar"] div[role="radiogroup"] {
        background: #111827 !important;
        border: 1px solid #1F2937 !important;
        border-radius: 10px;
        padding: 0.4rem !important;
        gap: 0.3rem;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] label {
        padding: 0.5rem 0.8rem !important;
        border-radius: 8px !important;
        cursor: pointer;
        transition: all 0.2s ease !important;
        color: #9CA3AF !important;
        font-size: 0.88rem !important;
        margin: 0 !important;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background: rgba(255,255,255,0.03) !important;
        color: #F3F4F6 !important;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] {
        background: rgba(96,165,250,0.12) !important;
        border: 1px solid rgba(96,165,250,0.3) !important;
        color: #60A5FA !important;
        font-weight: 600 !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] {
        border-radius: 8px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────────────────
# CARGA DE DATOS (cacheada)
# ─────────────────────────────────────────────────────────────────────────────
from src.data_loader import load_unesco

with st.spinner("Cargando datos UNESCO..."):
    df_unesco = load_unesco()

# ─────────────────────────────────────────────────────────────────────────────
# NAVEGACIÓN EN SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo">
            <h2>UNESCO Atlas</h2>
            <p>Visualización de Datos</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin: 0.8rem 0;' />", unsafe_allow_html=True)
    
    st.markdown("<h4 style='font-size:0.85rem; color:#9CA3AF; margin-bottom:0.5rem; text-transform:uppercase; letter-spacing:0.05em;'>Navegación</h4>", unsafe_allow_html=True)
    
    if "page" not in st.session_state:
        st.session_state["page"] = "patrimonio"
        
    pages_list = ["Mapa de Sitios", "Mapa de Coropletas", "Estadísticas Generales"]
    
    # Obtener el índice actual de forma robusta
    if st.session_state["page"] == "patrimonio":
        current_idx = 0
    elif st.session_state["page"] == "coropletas":
        current_idx = 1
    else:
        current_idx = 2
    
    selected_nav = st.radio(
        "Navegación",
        options=pages_list,
        index=current_idx,
        key="app_navigation",
        label_visibility="collapsed"
    )
    
    if selected_nav == "Mapa de Sitios":
        st.session_state["page"] = "patrimonio"
    elif selected_nav == "Mapa de Coropletas":
        st.session_state["page"] = "coropletas"
    else:
        st.session_state["page"] = "estadisticas"
        
    st.markdown("<hr style='margin: 0.8rem 0;' />", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# ROUTER DE PÁGINAS
# ─────────────────────────────────────────────────────────────────────────────
page = st.session_state.get("page", "patrimonio")

if page == "patrimonio":
    from src.page_patrimonio import render as render_patrimonio
    render_patrimonio(df_unesco)

elif page == "coropletas":
    from src.page_coropletas import render as render_coropletas
    render_coropletas(df_unesco)

elif page == "estadisticas":
    from src.page_estadisticas import render as render_estadisticas
    render_estadisticas(df_unesco)
