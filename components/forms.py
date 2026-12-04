"""Formularios reutilizables para capturar evidencias del escenario."""

import streamlit as st

from src.bayesian import (
    ESTADO_CARRETERA,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    LLUVIA,
)


def _campos_escenario(prefijo: str) -> dict[str, str]:
    """Renderiza los campos de un escenario y devuelve su evidencia."""
    lluvia = st.radio(
        "Lluvia",
        options=list(ESTADOS_LLUVIA),
        horizontal=True,
        key=f"{prefijo}_lluvia",
        help="Presencia de precipitación durante el recorrido.",
    )
    estado_carretera = st.radio(
        "Estado de la carretera",
        options=list(ESTADOS_ESTADO_CARRETERA),
        horizontal=True,
        key=f"{prefijo}_estado_carretera",
        help="Condición superficial y estructural de la vía.",
    )
    return {
        LLUVIA: lluvia,
        ESTADO_CARRETERA: estado_carretera,
    }


def formulario_evidencia(
    clave: str = "eval",
    etiqueta_boton: str = "Evaluar riesgo",
) -> dict[str, str] | None:
    """Muestra el formulario de evidencias de un escenario.

    Parameters
    ----------
    clave : str
        Prefijo para las claves de los widgets. Permite mostrar varios
        formularios en una misma página sin colisiones.
    etiqueta_boton : str
        Texto del botón de envío.

    Returns
    -------
    dict[str, str] | None
        Diccionario ``{variable: estado}`` cuando el usuario pulsa el botón
        de evaluación; ``None`` en caso contrario.
    """
    with st.form(f"form_{clave}"):
        st.markdown("##### Condiciones del escenario")
        evidencia = _campos_escenario(clave)
        enviado = st.form_submit_button(
            etiqueta_boton,
            type="primary",
            width="stretch",
        )

    return evidencia if enviado else None


def formulario_comparacion() -> tuple[dict[str, str], dict[str, str]] | None:
    """Muestra un formulario con dos escenarios y un botón de comparación.

    Returns
    -------
    tuple[dict[str, str], dict[str, str]] | None
        Evidencias de los escenarios A y B cuando se pulsa el botón;
        ``None`` en caso contrario.
    """
    with st.form("form_comparacion"):
        columna_a, columna_b = st.columns(2, gap="large")

        with columna_a:
            st.markdown("##### Escenario A")
            evidencia_a = _campos_escenario("sim_a")

        with columna_b:
            st.markdown("##### Escenario B")
            evidencia_b = _campos_escenario("sim_b")

        enviado = st.form_submit_button(
            "Comparar escenarios",
            type="primary",
            width="stretch",
        )

    if enviado:
        return evidencia_a, evidencia_b
    return None
