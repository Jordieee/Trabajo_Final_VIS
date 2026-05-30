"""
page_coropletas.py
Página 2: Mapa de Coropletas de la Distribución del Patrimonio UNESCO
Visualización global de la densidad de sitios por país con filtros interactivos.
"""
import streamlit as st
import plotly.express as px
import pandas as pd

COLOR_SCALES = ["Viridis", "Plasma", "Cividis", "Reds", "Blues", "YlGnBu"]

def render(df: pd.DataFrame):
    st.markdown(
        """
        <div class="page-header">
            <h1>Distribución Global del Patrimonio UNESCO</h1>
            <p class="page-subtitle">
                Mapa de coropletas que representa la densidad y concentración de sitios protegidos por país.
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
            "Rango de Años de Inscripción",
            int(df["date_inscribed"].min()),
            int(df["date_inscribed"].max()),
            (1978, 2025),
            key="cor_year",
        )

        # Parámetro a visualizar en el mapa de coropletas
        param_options = {
            "Total de Sitios": "Total",
            "Sitios Culturales": "Cultural",
            "Sitios Naturales": "Natural",
            "Sitios Mixtos": "Mixed",
            "Sitios en Peligro": "Danger"
        }
        selected_param = st.selectbox(
            "Parámetro a Visualizar",
            list(param_options.keys()),
            key="cor_param"
        )
        param_key = param_options[selected_param]

        selected_scale = st.selectbox(
            "Escala de Colores",
            COLOR_SCALES,
            index=0,
            key="cor_scale"
        )

    # ------------------------------------------------------------------ #
    # PREPROCESAR Y AGRUPAR POR PAÍS
    # ------------------------------------------------------------------ #
    # Filtrar por año
    mask = (df["date_inscribed"] >= year_range[0]) & (df["date_inscribed"] <= year_range[1])
    dff = df[mask].copy()

    # Filtrar por sitio único para contar declaraciones oficiales de la UNESCO, no componentes georreferenciados
    dff_unique = dff.drop_duplicates(subset=["site"])

    # Agrupar por país (usando primary_country en español y country_en en inglés para Plotly)
    country_stats = dff_unique.groupby(["primary_country", "country_en"]).agg(
        Total=("site", "count"),
        Cultural=("category", lambda x: (x == "Cultural").sum()),
        Natural=("category", lambda x: (x == "Natural").sum()),
        Mixed=("category", lambda x: (x == "Mixed").sum()),
        Danger=("in_danger", "sum")
    ).reset_index()

    # ------------------------------------------------------------------ #
    # METRIC CARDS
    # ------------------------------------------------------------------ #
    col1, col2, col3, col4 = st.columns(4)
    total_sites = country_stats[param_key].sum()
    active_countries = country_stats[country_stats[param_key] > 0]["primary_country"].nunique()
    max_row = country_stats.loc[country_stats[param_key].idxmax()] if not country_stats.empty and country_stats[param_key].max() > 0 else None
    
    col1.metric(f"{selected_param} Filtrados", f"{int(total_sites)}")
    col2.metric("Países con Sitios", f"{active_countries}")
    if max_row is not None:
        col3.metric("Máximo por País", f"{int(max_row[param_key])}")
        col4.metric("País Líder", str(max_row["primary_country"]))
    else:
        col3.metric("Máximo por País", "0")
        col4.metric("País Líder", "Ninguno")

    st.markdown("---")

    # ------------------------------------------------------------------ #
    # MAPA DE COROPLETAS
    # ------------------------------------------------------------------ #
    if total_sites == 0:
        st.info("No hay sitios que coincidan con los filtros seleccionados.")
    else:
        fig_choropleth = px.choropleth(
            country_stats,
            locations="country_en",
            locationmode="country names",
            color=param_key,
            hover_name="primary_country",
            hover_data={
                "country_en": False,
                "Total": True,
                "Cultural": True,
                "Natural": True,
                "Danger": True
            },
            labels={
                "primary_country": "País",
                "Total": "Total de Sitios",
                "Cultural": "Culturales",
                "Natural": "Naturales",
                "Danger": "En Peligro"
            },
            color_continuous_scale=selected_scale,
            height=600,
        )

        fig_choropleth.update_layout(
            geo=dict(
                showframe=False,
                showcoastlines=True,
                projection_type="natural earth",
                bgcolor="#0E1117",
                lakecolor="#0E1117",
                landcolor="#1F2937",
                subunitcolor="#374151",
                coastlinecolor="#4B5563",
            ),
            paper_bgcolor="#0E1117",
            plot_bgcolor="#0E1117",
            font=dict(family="Inter, sans-serif", color="#E0E0E0"),
            margin=dict(l=0, r=0, t=20, b=0),
            coloraxis_colorbar=dict(
                title=selected_param,
                thickness=15,
                len=0.7,
                bgcolor="rgba(14,17,23,0.85)",
                bordercolor="#374151",
                borderwidth=1,
                tickfont=dict(color="#E0E0E0")
            )
        )

        st.plotly_chart(fig_choropleth, use_container_width=True)
