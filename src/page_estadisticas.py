"""
page_estadisticas.py
Página 2: Estadísticas del Patrimonio Mundial UNESCO
· Inscripciones por año (barras apiladas)
· Top 20 países (barras horizontales)
· Distribución por categoría y región (sunburst)
· Sitios en Lista de Peligro (tabla detallada)
· Boxplot de año de inscripción por región
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


COLOR_MAP = {"Cultural": "#F4A72E", "Natural": "#3ECF73", "Mixed": "#7F8EF5"}

REGION_LABELS = {
    "Europe and North America": "Europa y Am. Norte",
    "Asia and the Pacific": "Asia y Pacífico",
    "Latin America and the Caribbean": "Am. Latina y Caribe",
    "Arab States": "Estados Árabes",
    "Africa": "África",
}


def render(df: pd.DataFrame):
    st.markdown(
        """
        <div class="page-header">
            <h1>Estadísticas del Patrimonio UNESCO</h1>
            <p class="page-subtitle">Análisis de tendencias, distribución geográfica y sitios en riesgo</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------------------------------------------------ #
    # SIDEBAR FILTERS
    # ------------------------------------------------------------------ #
    with st.sidebar:
        st.markdown(
            "<h4 style='font-size:0.85rem; color:#9CA3AF; margin-top:0.5rem; margin-bottom:0.6rem; text-transform:uppercase; letter-spacing:0.05em;'>Filtros de Estadísticas</h4>",
            unsafe_allow_html=True
        )

        year_range = st.slider(
            "Rango de Años",
            int(df["date_inscribed"].min()),
            int(df["date_inscribed"].max()),
            (1978, 2025),
            key="est_year",
        )

        categories = ["Todos"] + sorted(df["category"].dropna().unique().tolist())
        cat_sel = st.selectbox("Categoría del Sitio", categories, key="est_cat")

    # ── Filtrar ──────────────────────────────────────────────────────────
    mask = (
        (df["date_inscribed"] >= year_range[0])
        & (df["date_inscribed"] <= year_range[1])
    )
    if cat_sel != "Todos":
        mask &= df["category"] == cat_sel
    dff = df[mask].copy()
    # Filtrar por sitio único para contar declaraciones oficiales de la UNESCO, no componentes georreferenciados
    dff = dff.drop_duplicates(subset=["site"])

    # Etiquetas de región simplificadas
    dff["region_label"] = dff["region_simple"].map(REGION_LABELS).fillna(dff["region_simple"])

    # ------------------------------------------------------------------ #
    # KPI CARDS
    # ------------------------------------------------------------------ #
    col1, col2, col3, col4 = st.columns(4)
    sites_unique = dff["site"].nunique()
    years_span   = int(dff["date_inscribed"].max() - dff["date_inscribed"].min()) if sites_unique else 0
    per_year     = round(sites_unique / years_span, 1) if years_span else 0
    max_year     = int(dff.groupby("date_inscribed")["site"].nunique().idxmax()) if sites_unique else "—"

    col1.metric("Sitios (únicos)",   f"{sites_unique:,}")
    col2.metric("Período cubierto",   f"{int(dff['date_inscribed'].min())}–{int(dff['date_inscribed'].max())}")
    col3.metric("Media anual",         f"{per_year} sitios/año")
    col4.metric("Año más activo",      f"{max_year}")

    st.markdown("---")

    # ------------------------------------------------------------------ #
    # GRÁFICA 1: Inscripciones anuales por categoría (barras apiladas)
    # ------------------------------------------------------------------ #
    st.markdown("#### Inscripciones anuales al Patrimonio Mundial (por categoría)")
    annual = (
        dff.groupby(["date_inscribed", "category"])["site"]
        .nunique()
        .reset_index(name="sitios")
    )
    fig_annual = px.bar(
        annual,
        x="date_inscribed",
        y="sitios",
        color="category",
        color_discrete_map=COLOR_MAP,
        barmode="stack",
        labels={"date_inscribed": "Año", "sitios": "Sitios inscritos", "category": "Categoría"},
        height=350,
    )
    fig_annual.update_layout(
        paper_bgcolor="#0E1117", plot_bgcolor="#161B22",
        font=dict(family="Inter, sans-serif", color="#E0E0E0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(l=0, r=0, t=40, b=0),
        xaxis=dict(gridcolor="#2C3140"),
        yaxis=dict(gridcolor="#2C3140"),
    )
    st.plotly_chart(fig_annual, use_container_width=True)

    st.markdown("---")

    # ------------------------------------------------------------------ #
    # FILA: Top países + Sunburst región/categoría
    # ------------------------------------------------------------------ #
    col_bar, col_sun = st.columns([3, 2])

    # GRÁFICA 2: Top 20 países
    with col_bar:
        st.markdown("#### Top 20 países con más sitios inscritos")
        top_countries = (
            dff.groupby("primary_country")["site"]
            .nunique()
            .nlargest(20)
            .reset_index()
            .rename(columns={"site": "sitios"})
            .sort_values("sitios", ascending=True)
        )
        fig_bar = px.bar(
            top_countries,
            x="sitios",
            y="primary_country",
            orientation="h",
            color="sitios",
            color_continuous_scale="Viridis",
            text="sitios",
            labels={"primary_country": "País", "sitios": "Nº de sitios"},
            height=480,
        )
        fig_bar.update_traces(textposition="outside")
        fig_bar.update_layout(
            paper_bgcolor="#0E1117", plot_bgcolor="#161B22",
            font=dict(family="Inter, sans-serif", color="#E0E0E0"),
            coloraxis_showscale=False,
            margin=dict(l=220, r=60, t=20, b=0),
            xaxis=dict(gridcolor="#2C3140"),
            yaxis=dict(gridcolor="#2C3140"),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # GRÁFICA 3: Sunburst Región → Categoría
    with col_sun:
        st.markdown("#### Distribución por región y categoría")
        sun_data = (
            dff.groupby(["region_label", "category"])["site"]
            .nunique()
            .reset_index(name="sitios")
        )
        fig_sun = px.sunburst(
            sun_data,
            path=["region_label", "category"],
            values="sitios",
            color="category",
            color_discrete_map=COLOR_MAP,
            height=480,
        )
        fig_sun.update_traces(
            textinfo="label+percent entry",
            insidetextorientation="radial",
        )
        fig_sun.update_layout(
            paper_bgcolor="#0E1117",
            font=dict(family="Inter, sans-serif", color="#E0E0E0", size=11),
            margin=dict(l=0, r=0, t=20, b=0),
        )
        st.plotly_chart(fig_sun, use_container_width=True)

    st.markdown("---")

    # ------------------------------------------------------------------ #
    # GRÁFICA 4: Boxplot año de inscripción por región
    # ------------------------------------------------------------------ #
    st.markdown("#### Distribución temporal de inscripciones por región")
    fig_box = px.box(
        dff,
        x="region_label",
        y="date_inscribed",
        color="region_label",
        notched=True,
        points="outliers",
        labels={"region_label": "Región", "date_inscribed": "Año de inscripción"},
        height=380,
    )
    fig_box.update_layout(
        paper_bgcolor="#0E1117", plot_bgcolor="#161B22",
        font=dict(family="Inter, sans-serif", color="#E0E0E0"),
        showlegend=False,
        margin=dict(l=0, r=0, t=20, b=0),
        xaxis=dict(gridcolor="#2C3140", tickangle=15),
        yaxis=dict(gridcolor="#2C3140"),
    )
    st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("---")

    # ------------------------------------------------------------------ #
    # TABLA: Sitios en Lista de Peligro
    # ------------------------------------------------------------------ #
    st.markdown("#### Sitios actualmente en Lista de Peligro de la UNESCO")
    danger_df = (
        dff[dff["in_danger"]]
        [["site", "primary_country", "category", "date_inscribed", "region_label"]]
        .drop_duplicates(subset=["site"])
        .rename(columns={
            "site": "Sitio",
            "primary_country": "País",
            "category": "Categoría",
            "date_inscribed": "Año inscripción",
            "region_label": "Región",
        })
        .sort_values("País")
        .reset_index(drop=True)
    )

    if len(danger_df) == 0:
        st.info("No hay sitios en peligro con los filtros actuales.")
    else:
        st.markdown(
            f"<p style='color:#F87171;font-size:0.85rem;margin-bottom:0.5rem;'>"
            f"{len(danger_df)} sitios en riesgo con los filtros seleccionados</p>",
            unsafe_allow_html=True,
        )
        st.dataframe(
            danger_df.style.apply(
                lambda row: ["background-color:#2D1515" if row["Categoría"] == "Cultural"
                             else "background-color:#152D1F" if row["Categoría"] == "Natural"
                             else "background-color:#1A1A2D" for _ in row],
                axis=1,
            ),
            use_container_width=True,
            height=380,
        )
