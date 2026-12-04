"""Página de simulador y comparación de escenarios."""

import streamlit as st

from components.charts import (
    grafico_comparacion,
    grafico_probabilidad_accidente,
)
from components.forms import NO_ESPECIFICADO, formulario_comparacion_completo
from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from src.bayesian import ETIQUETAS_VARIABLES, NODOS_RAIZ
from src.services import comparar_escenarios_completo

_ETIQUETA_MAS_RIESGOSO = {
    "A": "Escenario A",
    "B": "Escenario B",
    "empate": "Empate",
}


def _estado_legible(estado: str | None) -> str:
    """Muestra como no especificado un estado ausente."""
    return estado if estado is not None else NO_ESPECIFICADO


def _filas_evidencia(
    evidencia_a: dict[str, str],
    evidencia_b: dict[str, str],
) -> list[dict]:
    """Devuelve las nueve variables con el estado de cada escenario."""
    return [
        {
            "Variable": ETIQUETAS_VARIABLES[variable],
            "Escenario A": _estado_legible(evidencia_a.get(variable)),
            "Escenario B": _estado_legible(evidencia_b.get(variable)),
        }
        for variable in NODOS_RAIZ
    ]


def _filas_modificadas(resultado: dict) -> list[dict]:
    """Devuelve únicamente las variables que cambiaron entre escenarios."""
    return [
        {
            "Variable": cambio["etiqueta"],
            "Escenario A": _estado_legible(cambio["escenario_a"]),
            "Escenario B": _estado_legible(cambio["escenario_b"]),
        }
        for cambio in resultado["variables_modificadas"]
    ]


def _mostrar_comparacion(
    evidencia_a: dict[str, str],
    evidencia_b: dict[str, str],
    resultado: dict,
) -> None:
    escenario_a = resultado["escenario_a"]
    escenario_b = resultado["escenario_b"]
    diferencia_pp = resultado["diferencia_absoluta"] * 100
    mas_riesgoso = _ETIQUETA_MAS_RIESGOSO[
        resultado["escenario_mas_riesgoso"]
    ]

    columna_a_acc, columna_a_no, columna_b_acc, columna_b_no = st.columns(4)
    columna_a_acc.metric(
        "Accidente A",
        f"{escenario_a['accidente']:.1%}",
    )
    columna_a_no.metric(
        "No accidente A",
        f"{escenario_a['no_accidente']:.1%}",
    )
    columna_b_acc.metric(
        "Accidente B",
        f"{escenario_b['accidente']:.1%}",
    )
    columna_b_no.metric(
        "No accidente B",
        f"{escenario_b['no_accidente']:.1%}",
    )

    columna_diferencia, columna_mas_riesgoso = st.columns(2)
    columna_diferencia.metric(
        "Diferencia absoluta",
        f"{diferencia_pp:.1f} pp",
        help="Diferencia absoluta entre P(accidente A) y P(accidente B).",
    )
    columna_mas_riesgoso.metric("Escenario más riesgoso", mas_riesgoso)

    columna_medidor_a, columna_medidor_b = st.columns(2, gap="large")
    with columna_medidor_a:
        st.subheader("Escenario A")
        st.plotly_chart(
            grafico_probabilidad_accidente(escenario_a["accidente"]),
            key="simulador_medidor_a",
        )
    with columna_medidor_b:
        st.subheader("Escenario B")
        st.plotly_chart(
            grafico_probabilidad_accidente(escenario_b["accidente"]),
            key="simulador_medidor_b",
        )

    st.subheader("Distribución comparada")
    st.plotly_chart(
        grafico_comparacion(resultado),
        key="simulador_comparacion",
    )
    st.caption(
        "La comparación describe asociaciones probabilísticas del modelo. "
        "No demuestra causalidad ni constituye una predicción oficial."
    )

    st.subheader("Variables que cambiaron")
    filas_modificadas = _filas_modificadas(resultado)
    if filas_modificadas:
        st.dataframe(filas_modificadas, hide_index=True, width="stretch")
    else:
        st.info("No hay variables con estados distintos entre A y B.")

    st.subheader("Detalle de los escenarios")
    st.dataframe(
        _filas_evidencia(evidencia_a, evidencia_b),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Las variables sin observación se muestran como "
        f"**{NO_ESPECIFICADO}** y se omiten de la inferencia."
    )


mostrar_encabezado(
    "Simulador y comparación",
    "Compara la probabilidad de accidente entre dos escenarios.",
)

resultado_formulario = formulario_comparacion_completo()

if resultado_formulario is not None:
    evidencia_a_actual, evidencia_b_actual = resultado_formulario
    try:
        resultado_actual = comparar_escenarios_completo(
            evidencia_a_actual,
            evidencia_b_actual,
        )
    except ValueError as error:
        st.session_state.pop("ultima_comparacion", None)
        st.error(str(error))
    else:
        st.session_state["ultima_comparacion"] = {
            "evidencia_a": evidencia_a_actual,
            "evidencia_b": evidencia_b_actual,
            "resultado": resultado_actual,
        }

ultima_comparacion = st.session_state.get("ultima_comparacion")

st.divider()

if ultima_comparacion is not None:
    _mostrar_comparacion(
        ultima_comparacion["evidencia_a"],
        ultima_comparacion["evidencia_b"],
        ultima_comparacion["resultado"],
    )
else:
    st.info(
        "Define los dos escenarios y pulsa **Comparar escenarios** "
        "para ver la diferencia de riesgo."
    )

nota_datos_hipoteticos()
