"""Punto de entrada de la interfaz Streamlit.

Define la configuración global, los estilos y la navegación entre páginas.
La lógica de negocio se consume únicamente a través de ``src.services``.
"""

import streamlit as st

from components.layout import aplicar_estilos, barra_lateral

st.set_page_config(
    page_title="Riesgo de accidentes de tránsito",
    layout="wide",
    initial_sidebar_state="expanded",
)

aplicar_estilos()

paginas = {
    "General": [
        st.Page(
            "pages/1_dashboard.py",
            title="Dashboard",
            url_path="dashboard",
            default=True,
        ),
    ],
    "Evaluación": [
        st.Page(
            "pages/3_evaluacion.py",
            title="Evaluación de escenarios",
            url_path="evaluacion",
        ),
        st.Page(
            "pages/4_simulador.py",
            title="Simulador y comparación",
            url_path="simulador",
        ),
    ],
    "Análisis": [
        st.Page(
            "pages/2_red_bayesiana.py",
            title="Red bayesiana",
            url_path="red-bayesiana",
        ),
        st.Page(
            "pages/5_historial.py",
            title="Historial de evaluaciones",
            url_path="historial",
        ),
    ],
}

pagina_actual = st.navigation(paginas)
barra_lateral()
pagina_actual.run()
