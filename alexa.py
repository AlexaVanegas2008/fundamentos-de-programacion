
import streamlit as st
import pandas as pd
import plotly.express as px
import random

# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="Dashboard de Estudiantes",
    page_icon="🎓",
    layout="wide"
)

# Paleta institucional
COLORES = ["#774D78", "#AF8EB1", "#5BC0BE", "#FF6082"]

# Estilos visuales
st.markdown("""
<style>

.main {
    background-color: #F8F7FA;
}

h1 {
    color: #774D78;
    font-weight: 800;
}

h2, h3 {
    color: #774D78;
}

[data-testid="stSidebar"] {
    background-color: #F0EAF2;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E8DDEA;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 3px 10px rgba(119,77,120,0.08);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    background-color: #F0EAF2;
    border-radius: 8px;
    padding: 12px 22px;
    color: #774D78;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background-color: #774D78 !important;
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. ENCABEZADO
# ==========================================

st.title("🎓 Dashboard de Estudiantes Matriculados")

st.markdown(
    "### Institución Universitaria Colegio Mayor de Antioquia"
)

st.write(
    "Panel interactivo para el análisis de la población estudiantil."
)

st.divider()


# ==========================================
# 3. CARGAR BASE DE DATOS
# ==========================================

ruta = (
    "database/Estudiantes_Matriculados_en_Programas_Académicos_"
    "-_Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"
)

df = pd.read_csv(ruta)

df.columns = df.columns.str.strip()


# ==========================================
# 4. CATEGORÍAS DE ANÁLISIS
# ==========================================

filtros = [
    "TIPO INSCRIPCION",
    "PROGRAMA",
    "SEXO BIOLOGICO"
]

columnas_faltantes = [
    col for col in filtros if col not in df.columns
]

if columnas_faltantes:
    st.error(f"Faltan columnas: {columnas_faltantes}")
    st.stop()

# Limpiar los datos de las categorías
for columna in filtros:
    df[columna] = (
        df[columna]
        .fillna("Sin dato")
        .astype(str)
        .str.strip()
    )


# ==========================================
# 5. FILTROS INTERACTIVOS
# ==========================================

st.sidebar.title("🔎 PANEL DE FILTROS")

st.sidebar.caption(
    "Selecciona las categorías para personalizar el análisis."
)

for columna in filtros:

    datos_opciones = df.copy()

    # Aplicar los otros filtros para actualizar opciones
    for otro_filtro in filtros:

        if otro_filtro != columna:

            seleccion = st.session_state.get(
                f"filtro_{otro_filtro}", "Todas"
            )

            if seleccion != "Todas":
                datos_opciones = datos_opciones[
                    datos_opciones[otro_filtro] == seleccion
                ]

    opciones = [
        "Todas"
    ] + sorted(datos_opciones[columna].unique().tolist())

    clave = f"filtro_{columna}"

    if st.session_state.get(clave, "Todas") not in opciones:
        st.session_state[clave] = "Todas"

    st.sidebar.selectbox(
        columna,
        opciones,
        key=clave
    )


# ==========================================
# 6. APLICAR LOS FILTROS
# ==========================================

df_filtrado = df.copy()

for columna in filtros:

    seleccion = st.session_state.get(
        f"filtro_{columna}", "Todas"
    )

    if seleccion != "Todas":

        df_filtrado = df_filtrado[
            df_filtrado[columna] == seleccion
        ]


# ==========================================
# 7. INDICADORES GENERALES
# ==========================================

st.subheader("Resumen general")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total de estudiantes",
        f"{len(df_filtrado):,}"
    )

with col2:
    st.metric(
        "Programas académicos",
        df_filtrado["PROGRAMA"].nunique()
    )

with col3:
    st.metric(
        "Tipos de inscripción",
        df_filtrado["TIPO INSCRIPCION"].nunique()
    )

st.divider()


# ==========================================
# 8. TEXTOS ALEATORIOS POR CATEGORÍA
# ==========================================

textos = {

    "TIPO INSCRIPCION": [
        "Conoce cómo se distribuyen los estudiantes según su modalidad de ingreso.",
        "Analiza las diferentes modalidades de inscripción de la población estudiantil.",
        "Explora la composición de los estudiantes según su tipo de inscripción."
    ],

    "PROGRAMA": [
        "Descubre cómo se distribuye la matrícula entre los programas académicos.",
        "Identifica los programas con mayor participación estudiantil.",
        "Explora la distribución de estudiantes en la oferta académica institucional."
    ],

    "SEXO BIOLOGICO": [
        "Observa la distribución de la población estudiantil por sexo biológico.",
        "Conoce la composición de los estudiantes registrados en la institución.",
        "Analiza la participación de cada categoría en la población matriculada."
    ]
}


# ==========================================
# 9. CREAR PESTAÑAS
# ==========================================

st.subheader("Análisis estadístico por categorías")

tab1, tab2, tab3 = st.tabs([
    "📋 Tipo de inscripción",
    "🎓 Programa académico",
    "👥 Sexo biológico"
])


# ==========================================
# 10. FUNCIÓN PARA CREAR GRÁFICOS
# ==========================================

def crear_grafico(columna, tipo="barra"):

    conteo = (
        df_filtrado[columna]
        .value_counts()
        .head(15)
        .reset_index()
    )

    conteo.columns = [columna, "Estudiantes"]

    if tipo == "dona":

        fig = px.pie(
            conteo,
            names=columna,
            values="Estudiantes",
            hole=0.62,
            color_discrete_sequence=COLORES
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(
                line=dict(color="white", width=3)
            ),
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Estudiantes: %{value:,}<br>"
                "Participación: %{percent}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            showlegend=True,
            legend_title_text="Categorías",
            legend=dict(
                orientation="h",
                y=-0.15
            )
        )

    else:

        fig = px.bar(
            conteo.sort_values(
                "Estudiantes", ascending=True
            ),
            x="Estudiantes",
            y=columna,
            orientation="h",
            color=columna,
            color_discrete_sequence=COLORES,
            text="Estudiantes"
        )

        fig.update_traces(
            textposition="outside",
            marker_line_width=0,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Estudiantes: %{x:,}"
                "<extra></extra>"
            )
        )

        fig.update_layout(
            showlegend=False
        )

    fig.update_layout(
        height=480,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            size=12,
            color="#774D78"
        ),
        margin=dict(l=15, r=35, t=35, b=35),
        xaxis=dict(
            showgrid=True,
            gridcolor="#EEE8EF",
            zeroline=False,
            title=""
        ),
        yaxis=dict(
            showgrid=False,
            title=""
        ),
        hoverlabel=dict(
            bgcolor="#774D78",
            font_color="white"
        )
    )

    return fig


# ==========================================
# 11. PESTAÑA TIPO DE INSCRIPCIÓN
# ==========================================

with tab1:

    st.markdown("### Distribución por tipo de inscripción")

    st.write(random.choice(textos["TIPO INSCRIPCION"]))

    fig = crear_grafico("TIPO INSCRIPCION", "dona")

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ==========================================
# 12. PESTAÑA PROGRAMA
# ==========================================

with tab2:

    st.markdown("### Distribución por programa académico")

    st.write(random.choice(textos["PROGRAMA"]))

    fig = crear_grafico("PROGRAMA", "barra")

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ==========================================
# 13. PESTAÑA SEXO BIOLÓGICO
# ==========================================

with tab3:

    st.markdown("### Distribución por sexo biológico")

    st.write(random.choice(textos["SEXO BIOLOGICO"]))

    fig = crear_grafico("SEXO BIOLOGICO", "dona")

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# ==========================================
# 14. TABLA DE DATOS OCULTA
# ==========================================

st.divider()

with st.expander("📋 CONSULTAR TABLA DE ESTUDIANTES"):

    st.write(
        f"Total de registros encontrados: {len(df_filtrado):,}"
    )

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 15. PIE DE PÁGINA
# ==========================================

st.divider()

st.caption(
    "Dashboard de Estudiantes Matriculados | "
    "Análisis de información académica"
)
