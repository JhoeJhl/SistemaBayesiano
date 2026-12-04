"""Formularios reutilizables para capturar evidencias del escenario."""

import streamlit as st

from src.bayesian import (
    ESTADO_CARRETERA,
    ESTADOS_COMPLETO,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    ETIQUETAS_VARIABLES,
    GRUPOS_VARIABLES,
    LLUVIA,
)

NO_ESPECIFICADO = "No especificado"

_GRUPOS_FORMULARIO = (
    ("humano", "Factor humano"),
    ("ambiental", "Factor ambiental"),
    ("mecanico", "Factor mecánico"),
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


def clave_evidencia(prefijo: str, variable: str) -> str:
    """Devuelve la clave estable de un campo de evidencia."""
    return f"{prefijo}_{variable.lower()}"


def _campos_escenario_completo(prefijo: str) -> dict[str, str]:
    """Renderiza las nueve variables agrupadas por dimensión."""
    evidencia = {}
    for grupo, titulo in _GRUPOS_FORMULARIO:
        st.markdown(f"##### {titulo}")
        for variable in GRUPOS_VARIABLES[grupo]:
            opciones = [NO_ESPECIFICADO, *ESTADOS_COMPLETO[variable]]
            seleccion = st.selectbox(
                ETIQUETAS_VARIABLES[variable],
                options=opciones,
                index=0,
                key=clave_evidencia(prefijo, variable),
            )
            if seleccion != NO_ESPECIFICADO:
                evidencia[variable] = seleccion
    return evidencia


def formulario_evidencia_completo(
    clave: str = "eval",
    etiqueta_boton: str = "Evaluar riesgo",
) -> dict[str, str] | None:
    """Muestra el formulario completo de evidencias de un escenario.

    Returns
    -------
    dict[str, str] | None
        Diccionario ``{variable: estado}`` con las variables especificadas
        cuando el usuario pulsa el botón; ``None`` en caso contrario.
        Las variables en ``No especificado`` se omiten de la evidencia.
    """
    with st.form(f"form_{clave}"):
        st.markdown("##### Condiciones del escenario")
        st.caption(
            "Selecciona **No especificado** en las variables que desconozcas. "
            "La inferencia usará evidencia parcial."
        )
        evidencia = _campos_escenario_completo(clave)
        enviado = st.form_submit_button(
            etiqueta_boton,
            type="primary",
            width="stretch",
        )

    return evidencia if enviado else None


def formulario_comparacion_completo(
) -> tuple[dict[str, str], dict[str, str]] | None:
    """Muestra dos escenarios completos y un botón de comparación.

    Returns
    -------
    tuple[dict[str, str], dict[str, str]] | None
        Evidencias de los escenarios A y B cuando se pulsa el botón;
        ``None`` en caso contrario. Las variables en ``No especificado``
        se omiten de cada evidencia.
    """
    with st.form("form_comparacion_completo"):
        st.caption(
            "Selecciona **No especificado** en las variables que desconozcas. "
            "Cada escenario admite evidencia parcial."
        )
        columna_a, columna_b = st.columns(2, gap="large")

        with columna_a:
            st.markdown("##### Escenario A")
            evidencia_a = _campos_escenario_completo("sim_a")

        with columna_b:
            st.markdown("##### Escenario B")
            evidencia_b = _campos_escenario_completo("sim_b")

        enviado = st.form_submit_button(
            "Comparar escenarios",
            type="primary",
            width="stretch",
        )

    if enviado:
        return evidencia_a, evidencia_b
    return None
