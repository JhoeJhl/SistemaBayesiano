"""Página de evaluación de escenarios."""

from datetime import datetime

import streamlit as st

from components.charts import (
    grafico_distribucion,
    grafico_probabilidad_accidente,
)
from components.forms import formulario_evidencia
from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from src.database import ErrorPersistencia, guardar_evaluacion
from src.services import evaluar_riesgo

_MAX_HISTORIAL = 50


def _registrar_evaluacion(evidencia: dict[str, str], resultado: dict) -> None:
    """Añade la evaluación al historial de la sesión."""
    historial = st.session_state.setdefault("historial_evaluaciones", [])
    historial.append(
        {
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "evidencia": dict(evidencia),
            "accidente": resultado["accidente"],
            "no_accidente": resultado["no_accidente"],
        }
    )
    if len(historial) > _MAX_HISTORIAL:
        del historial[0]


def _persistir_evaluacion(
    evidencia: dict[str, str],
    resultado: dict,
) -> None:
    """Guarda la evaluación en SQLite sin interrumpir la interfaz."""
    try:
        guardar_evaluacion(evidencia, resultado)
    except ErrorPersistencia as error:
        st.warning(
            "La evaluación se calculó correctamente, pero no se pudo "
            f"guardar en el historial: {error}"
        )


def _mostrar_resultado(evidencia: dict[str, str], resultado: dict) -> None:
    st.plotly_chart(
        grafico_probabilidad_accidente(resultado["accidente"]),
        key="evaluacion_medidor",
    )

    columna_accidente, columna_no_accidente = st.columns(2)
    columna_accidente.metric("Accidente", f"{resultado['accidente']:.1%}")
    columna_no_accidente.metric("No accidente", f"{resultado['no_accidente']:.1%}")

    detalle = " · ".join(
        f"{variable}: {estado}" for variable, estado in evidencia.items()
    )
    st.caption(f"Evidencia aplicada: {detalle}")

    with st.expander("Ver distribución completa"):
        st.plotly_chart(
            grafico_distribucion(resultado),
            key="evaluacion_distribucion",
        )


mostrar_encabezado(
    "Evaluación de escenarios",
    "Estima la probabilidad de accidente a partir de las condiciones observadas.",
)

columna_formulario, columna_resultado = st.columns([1, 1.3], gap="large")

with columna_formulario:
    with st.container(border=True):
        st.subheader("Evidencia")
        evidencia_actual = formulario_evidencia()

with columna_resultado:
    if evidencia_actual is not None:
        try:
            resultado_actual = evaluar_riesgo(evidencia_actual)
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
