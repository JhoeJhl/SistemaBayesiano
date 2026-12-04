"""Página de evaluación de escenarios."""

from datetime import datetime

import streamlit as st

from components.charts import (
    grafico_distribucion,
    grafico_probabilidad_accidente,
    grafico_riesgos,
)
from components.forms import (
    NO_ESPECIFICADO,
    clave_evidencia,
    formulario_evidencia_completo,
)
from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from src.bayesian import (
    ETIQUETAS_VARIABLES,
    GRUPOS_VARIABLES,
    NODOS_RAIZ,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    VERSION_MODELO_COMPLETO,
)
from src.database import ErrorPersistencia, guardar_evaluacion
from src.services import evaluar_riesgo_completo

_MAX_HISTORIAL = 50
_NODOS_RIESGO = (RIESGO_HUMANO, RIESGO_AMBIENTAL, RIESGO_MECANICO)


def _limpiar_formulario() -> None:
    """Restablece los campos y elimina el resultado mostrado."""
    for variables in GRUPOS_VARIABLES.values():
        for variable in variables:
            st.session_state[clave_evidencia("eval", variable)] = (
                NO_ESPECIFICADO
            )
    st.session_state.pop("ultima_evaluacion", None)


def _registrar_evaluacion(evidencia: dict[str, str], resultado: dict) -> None:
    """Añade la evaluación al historial de la sesión."""
    historial = st.session_state.setdefault("historial_evaluaciones", [])
    historial.append(
        {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "evidencia": dict(evidencia),
            "accidente": resultado["accidente"],
            "no_accidente": resultado["no_accidente"],
            "riesgos": resultado["riesgos"],
            "modelo_version": VERSION_MODELO_COMPLETO,
        }
    )
    if len(historial) > _MAX_HISTORIAL:
        del historial[0]


def _persistir_evaluacion(
    evidencia: dict[str, str],
    resultado: dict,
) -> None:
    """Guarda la evaluación en SQLite sin interrumpir la interfaz."""
    if not evidencia:
        st.caption(
            "No se especificó ninguna variable; la evaluación no se guardó "
            "en el historial."
        )
        return

    try:
        guardar_evaluacion(
            evidencia,
            resultado,
            modelo_version=VERSION_MODELO_COMPLETO,
            riesgos=resultado["riesgos"],
        )
    except ErrorPersistencia as error:
        st.warning(
            "La evaluación se calculó correctamente, pero no se pudo "
            f"guardar en el historial: {error}"
        )


def _filas_evidencia(evidencia: dict[str, str]) -> list[dict]:
    """Devuelve una fila por variable, indicando si fue especificada."""
    return [
        {
            "Variable": ETIQUETAS_VARIABLES[variable],
            "Estado": evidencia.get(variable, NO_ESPECIFICADO),
        }
        for variable in NODOS_RAIZ
    ]


def _mostrar_resultado(evidencia: dict[str, str], resultado: dict) -> None:
    st.plotly_chart(
        grafico_probabilidad_accidente(resultado["accidente"]),
        key="evaluacion_medidor",
    )

    columna_accidente, columna_no_accidente = st.columns(2)
    columna_accidente.metric("Accidente", f"{resultado['accidente']:.1%}")
    columna_no_accidente.metric(
        "No accidente",
        f"{resultado['no_accidente']:.1%}",
    )

    st.subheader("Riesgos intermedios")
    columnas_riesgo = st.columns(3)
    for columna, nodo in zip(columnas_riesgo, _NODOS_RIESGO):
        distribucion = resultado["riesgos"][nodo]
        columna.metric(
            f"{ETIQUETAS_VARIABLES[nodo]} alto",
            f"{distribucion['Alto']:.1%}",
            help=f"Probabilidad de {ETIQUETAS_VARIABLES[nodo].lower()} alto.",
        )

    st.plotly_chart(
        grafico_riesgos(resultado["riesgos"]),
        key="evaluacion_riesgos",
    )

    st.subheader("Evidencia utilizada")
    st.dataframe(
        _filas_evidencia(evidencia),
        hide_index=True,
        width="stretch",
    )

    especificadas = len(evidencia)
    total = len(NODOS_RAIZ)
    st.caption(
        f"{especificadas} de {total} variables especificadas · "
        f"{total - especificadas} sin especificar."
    )

    with st.expander("Ver distribución completa de accidente"):
        st.plotly_chart(
            grafico_distribucion(resultado),
            key="evaluacion_distribucion",
        )


mostrar_encabezado(
    "Evaluación de escenarios",
    "Estima la probabilidad de accidente a partir de las condiciones observadas.",
)

st.info(
    "Prototipo académico: las probabilidades son ilustrativas y no "
    "constituyen un instrumento oficial de predicción de accidentes."
)

columna_formulario, columna_resultado = st.columns([1, 1.3], gap="large")

with columna_formulario:
    with st.container(border=True):
        st.subheader("Evidencia")
        evidencia_actual = formulario_evidencia_completo()

    st.button(
        "Limpiar formulario",
        key="evaluacion_limpiar",
        on_click=_limpiar_formulario,
        width="stretch",
    )

with columna_resultado:
    if evidencia_actual is not None:
        try:
            resultado_actual = evaluar_riesgo_completo(evidencia_actual)
        except ValueError as error:
            st.session_state.pop("ultima_evaluacion", None)
            st.error(str(error))
        else:
            st.session_state["ultima_evaluacion"] = {
                "evidencia": evidencia_actual,
                "resultado": resultado_actual,
            }
            _registrar_evaluacion(evidencia_actual, resultado_actual)
            _persistir_evaluacion(evidencia_actual, resultado_actual)
            _mostrar_resultado(evidencia_actual, resultado_actual)
    else:
        ultima_evaluacion = st.session_state.get("ultima_evaluacion")
        if ultima_evaluacion is not None:
            st.caption("Última evaluación aplicada")
            _mostrar_resultado(
                ultima_evaluacion["evidencia"],
                ultima_evaluacion["resultado"],
            )
        else:
            st.info(
                "Selecciona las condiciones y pulsa **Evaluar riesgo** "
                "para obtener la probabilidad."
            )

nota_datos_hipoteticos()
