"""
page_patrimonio.py
Página 1: Atlas del Patrimonio Mundial UNESCO (1978-2025)
· Mapa con tooltip compacto
· Click en punto → panel de detalle con imagen y descripción
"""
import streamlit as st
import plotly.express as px
import pandas as pd


COLOR_MAP = {"Cultural": "#F4A72E", "Natural": "#3ECF73", "Mixed": "#7F8EF5"}
import base64
import urllib.request
import ssl

@st.cache_data(show_spinner=False, ttl=3600)
def _get_image_base64(url: str) -> str:
    """Descarga la imagen en segundo plano y la convierte a Base64 para bypassear hotlinking y SSL errors."""
    if not isinstance(url, str) or not url.startswith("http"):
        return ""
    try:
        req = urllib.request.Request(
            url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with urllib.request.urlopen(req, context=ctx, timeout=4) as r:
            data = r.read()
            encoded = base64.b64encode(data).decode("utf-8")
            return f"data:image/jpeg;base64,{encoded}"
    except Exception:
        pass
    return url


def _detail_panel(site: pd.Series):
    """Renderiza el panel de detalle del sitio seleccionado en un layout horizontal de dos columnas."""
    cat = site.get("category", "")
    cat_color = COLOR_MAP.get(cat, "#9CA3AF")
    year = int(site.get("date_inscribed", 0))
    country = site.get("primary_country", "—")
    region = site.get("region_simple", "—")
    danger = "En Lista de Peligro" if site.get("in_danger") else "Fuera de Peligro"
    
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 16px;
            padding: 1.5rem;
            margin-top: 1rem;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
        ">
        """,
        unsafe_allow_html=True,
    )
    
    col_text, col_img = st.columns([5, 3], gap="large")
    
    with col_text:
        st.markdown(
            f"""
            <h3 style="
                font-family: 'Outfit', sans-serif;
                font-size: 1.35rem;
                font-weight: 700;
                color: #F8FAFC;
                margin: 0 0 0.8rem 0;
                line-height: 1.3;
            ">{site['site']}</h3>
            
            <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 0.8rem;">
                <span style="background: {cat_color}22; border: 1px solid {cat_color}55;
                    color: {cat_color}; border-radius: 6px; padding: 3px 12px; font-size: 0.82rem; font-weight: 600;">
                    {cat}
                </span>
                <span style="background: #334155; border: 1px solid #475569;
                    color: #E2E8F0; border-radius: 6px; padding: 3px 12px; font-size: 0.82rem;">
                    Inscripción: {year}
                </span>
                <span style="background: #334155; border: 1px solid #475569;
                    color: #E2E8F0; border-radius: 6px; padding: 3px 12px; font-size: 0.82rem;">
                    País: {country}
                </span>
            </div>
            <p style="color: #94A3B8; font-size: 0.85rem; margin: 0 0 0.8rem 0;">
                <b>Región:</b> {region} &nbsp;·&nbsp; <b>Estado:</b> {danger}
            </p>
            """,
            unsafe_allow_html=True,
        )
        
        # Descripción
        desc = str(site.get("short_description", "")).strip()
        if desc and desc != "nan":
            st.markdown(
                f"""
                <div style="
                    background: #0f172a;
                    border-left: 4px solid {cat_color};
                    border-radius: 0 10px 10px 0;
                    padding: 0.9rem 1.2rem;
                    margin-top: 0.5rem;
                    border-top: 1px solid #1e293b;
                    border-right: 1px solid #1e293b;
                    border-bottom: 1px solid #1e293b;
                ">
                    <p style="color: #E2E8F0; font-size: 0.88rem; line-height: 1.6; margin: 0; text-align: justify;">
                        {desc}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            
    with col_img:
        img_url = site.get("image_url", "")
        if isinstance(img_url, str) and img_url.startswith("http"):
            # Obtener imagen codificada en base64 de manera cacheada
            display_url = _get_image_base64(img_url)
            st.markdown(
                f"""
                <div style="
                    border-radius: 10px;
                    overflow: hidden;
                    border: 1px solid #475569;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.5);
                    margin-bottom: 0.8rem;
                    background: #0f172a;
                ">
                    <img src="{display_url}" referrerpolicy="no-referrer" style="width: 100%; height: auto; display: block;" />
                </div>
                """,
                unsafe_allow_html=True,
            )
                
        # Enlace UNESCO
        http_url = site.get("http_url", "")
        if isinstance(http_url, str) and http_url.startswith("http"):
            st.markdown(
                f"""
                <a href='{http_url}' target='_blank' style='
                    display: block;
                    text-align: center;
                    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
                    border: 1px solid #60a5fa;
                    color: #FFFFFF !important;
                    font-family: "Inter", sans-serif;
                    font-size: 0.88rem;
                    font-weight: 600;
                    text-decoration: none !important;
                    padding: 0.6rem 1rem;
                    border-radius: 8px;
                    transition: all 0.2s ease;
                    box-shadow: 0 4px 12px rgba(59,130,246,0.3);
                '>
                    Ver Ficha en Web UNESCO →
                </a>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("</div>", unsafe_allow_html=True)


def render(df: pd.DataFrame):
    st.markdown(
        """
        <div class="page-header">
            <h1>Atlas del Patrimonio Mundial UNESCO</h1>
            <p class="page-subtitle">
                Más de 1.200 sitios declarados Patrimonio de la Humanidad · 1978-2025<br>
                <span style="font-size:0.78rem;color:#6B7280;">
                    Haz clic en cualquier punto del mapa para ver la información del sitio
                </span>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------------------------------------------------ #
    # SIDEBAR FILTERS
    # ------------------------------------------------------------------ #
    with st.sidebar:
        st.markdown(
            "<h4 style='font-size:0.85rem; color:#9CA3AF; margin-top:0.5rem; margin-bottom:0.6rem; text-transform:uppercase; letter-spacing:0.05em;'>Filtros del Mapa</h4>",
            unsafe_allow_html=True
        )

        year_range = st.slider(
            "Rango de Años",
            int(df["date_inscribed"].min()),
            int(df["date_inscribed"].max()),
            (1978, 2025),
            key="pat_year",
        )

        categories = ["Todos"] + sorted(df["category"].dropna().unique().tolist())
        cat_sel = st.selectbox("Categoría del Sitio", categories, key="pat_cat")

        regions_all = sorted(df["region_simple"].dropna().unique().tolist())
        reg_sel = st.multiselect(
            "Región Geográfica",
            regions_all,
            default=regions_all,
            key="pat_reg",
        )

        st.markdown("<div style='margin-bottom: 0.6rem;'></div>", unsafe_allow_html=True)
        danger_sel = st.checkbox("Mostrar solo Sitios en Peligro", value=False, key="pat_danger")

    # ------------------------------------------------------------------ #
    # APPLY FILTERS
    # ------------------------------------------------------------------ #
    mask = (
        (df["date_inscribed"] >= year_range[0])
        & (df["date_inscribed"] <= year_range[1])
        & (df["region_simple"].isin(reg_sel))
    )
    if cat_sel != "Todos":
        mask &= df["category"] == cat_sel
    if danger_sel:
        mask &= df["in_danger"]

    dff = df[mask].reset_index(drop=True)
    dff["row_index"] = dff.index

    # ------------------------------------------------------------------ #
    # KPI CARDS
    # ------------------------------------------------------------------ #
    col1, col2, col3, col4 = st.columns(4)
    total     = dff["site"].nunique()
    countries = dff["primary_country"].nunique()
    in_danger = dff["in_danger"].sum()
    cat_counts = dff["category"].value_counts()

    col1.metric("Sitios únicos",       f"{total:,}")
    col2.metric("Países",              f"{countries}")
    col3.metric("En Lista de Peligro", f"{int(in_danger)}")
    col4.metric(
        "Cultural / Natural",
        f"{cat_counts.get('Cultural', 0)} / {cat_counts.get('Natural', 0)}",
    )

    st.markdown("---")

    # ------------------------------------------------------------------ #
    # LAYOUT: mapa + panel de detalle en columnas
    # ------------------------------------------------------------------ #
    # ------------------------------------------------------------------ #
    # LAYOUT: mapa ocupando todo el ancho de la página
    # ------------------------------------------------------------------ #
    # ── MAPA (tooltip COMPACTO: sin descripción) ──────────────────
    fig_map = px.scatter_map(
        dff,
        lat="latitude",
        lon="longitude",
        color="category",
        color_discrete_map=COLOR_MAP,
        hover_name="site",
        hover_data={
            "latitude":          False,
            "longitude":         False,
            "primary_country":   True,
            "date_inscribed":    True,
            "category":          False,
            "danger":            False,
            "region":            False,
            "states":            False,
            "iso_code":          False,
            "image_url":         False,
            "http_url":          False,
            "short_description": False,
            "poi_country_code":  False,
            "row_index":         False,
            "region_simple":     False,
        },
        custom_data=["row_index"],
        labels={
            "primary_country": "País",
            "date_inscribed":  "Inscripción",
            "category":        "Categoría",
        },
        zoom=1.2,
        height=600,
    )
    fig_map.update_traces(
        marker=dict(size=6, opacity=0.82),
    )
    fig_map.update_layout(
        map_style="carto-darkmatter",
        legend_title_text="Categoría",
        font=dict(family="Inter, sans-serif", color="#E0E0E0"),
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(
            bgcolor="rgba(14,17,23,0.85)",
            bordercolor="#374151",
            borderwidth=1,
            font=dict(size=12),
        ),
    )

    # ── EVENTO DE CLICK ───────────────────────────────────────────
    event = st.plotly_chart(
        fig_map,
        use_container_width=True,
        on_select="rerun",
        key="map_select",
        selection_mode="points",
    )

    # ── PANEL DE DETALLE (ABAJO DEL MAPA) ─────────────────────────
    selected_site = None

    if (
        event
        and hasattr(event, "selection")
        and event.selection
        and event.selection.points
    ):
        pt = event.selection.points[0]
        customdata = pt.get("customdata", None)
        if customdata and len(customdata) > 0:
            idx = customdata[0]
            if idx is not None and 0 <= idx < len(dff):
                selected_site = dff.iloc[idx]

    if selected_site is not None:
        _detail_panel(selected_site)
    else:
        st.markdown(
            """
            <div style="
                background: #111827;
                border: 1px dashed #374151;
                border-radius: 14px;
                padding: 2rem;
                text-align: center;
                margin-top: 1rem;
                box-shadow: inset 0 2px 10px rgba(0,0,0,0.5);
            ">
                <h5 style="color: #9CA3AF; margin: 0 0 0.3rem 0; font-family: 'Outfit', sans-serif; font-size: 1rem;">Ficha Detallada de Patrimonio</h5>
                <p style="color: #6B7280; font-size: 0.85rem; margin: 0;">
                    Haz clic en cualquier punto del mapa para desplegar su ficha técnica, imágenes y descripción detallada aquí abajo.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
