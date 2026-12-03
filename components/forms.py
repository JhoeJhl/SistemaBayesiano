"""Formularios reutilizables para capturar evidencias del escenario."""

import streamlit as st

from src.bayesian import (
    ESTADO_CARRETERA,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    LLUVIA,
)


def formulario_evidencia() -> dict[str, str] | None:
    """Muestra el formulario de evidencias del prototipo.

    Returns
    -------
    dict[str, str] | None
        Diccionario ``{variable: estado}`` cuando el usuario pulsa el botón
        de evaluación; ``None`` en caso contrario.
    """
    with st.form("form_evaluacion"):
        st.markdown("##### Condiciones del escenario")

        lluvia = st.radio(
            "Lluvia",
            options=list(ESTADOS_LLUVIA),
            horizontal=True,
            key="eval_lluvia",
            help="Presencia de precipitación durante el recorrido.",
        )
        estado_carretera = st.radio(
            "Estado de la carretera",
            options=list(ESTADOS_ESTADO_CARRETERA),
            horizontal=True,
            key="eval_estado_carretera",
            help="Condición superficial y estructural de la vía.",
        )

        enviado = st.form_submit_button(
            "Evaluar riesgo",
            type="primary",
            width="stretch",
        )

    if enviado:
        return {
            LLUVIA: lluvia,
            ESTADO_CARRETERA: estado_carretera,
        }
    return None
