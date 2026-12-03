"""Elementos de diseño compartidos por todas las páginas."""

import streamlit as st

_CSS = """
<style>
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2.5rem;
    }
    h1 {
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    [data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 0.75rem;
        padding: 0.9rem 1rem;
    }
    [data-testid="stMetricLabel"] {
        color: #475569;
    }
    div[data-testid="stForm"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 0.9rem;
        padding: 1.2rem 1.2rem 0.4rem 1.2rem;
    }
    [data-testid="stSidebarNav"] {
        padding-top: 0.5rem;
    }
</style>
"""


def aplicar_estilos() -> None:
    """Inyecta el estilo visual común de la aplicación."""
    st.markdown(_CSS, unsafe_allow_html=True)


def mostrar_encabezado(titulo: str, subtitulo: str | None = None) -> None:
    """Muestra el título y el subtítulo de una página."""
    st.title(titulo)
    if subtitulo:
        st.caption(subtitulo)


def barra_lateral() -> None:
    """Añade información del sistema en la barra lateral."""
    with st.sidebar:
        st.divider()
        st.markdown("**Riesgo de accidentes de tránsito**")
        st.caption("Evaluación probabilística · Bolivia")
        st.caption("Prototipo con 3 variables y valores hipotéticos")


def nota_datos_hipoteticos() -> None:
    """Advierte que las probabilidades del prototipo son ilustrativas."""
    st.info(
        "Los valores de las tablas de probabilidad son hipotéticos e "
        "ilustrativos. No provienen de estadísticas oficiales."
    )
