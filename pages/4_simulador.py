"""Página de simulador y comparación de escenarios."""

import streamlit as st

from components.charts import (
    grafico_comparacion,
    grafico_probabilidad_accidente,
)
from components.forms import formulario_comparacion
from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from src.bayesian import ESTADO_CARRETERA, LLUVIA
from src.services import comparar_escenarios

_ETIQUETA_MAS_RIESGOSO = {
    "A": "Escenario A",
    "B": "Escenario B",
    "empate": "Empate",
}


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

    columna_a, columna_b, columna_diferencia, columna_mas_riesgoso = (
        st.columns(4)
    )
    columna_a.metric("Escenario A", f"{escenario_a['accidente']:.1%}")
    columna_b.metric("Escenario B", f"{escenario_b['accidente']:.1%}")
    columna_diferencia.metric(
        "Diferencia",
        f"{diferencia_pp:.1f} pp",
        help="Diferencia absoluta en puntos porcentuales.",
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

    st.subheader("Detalle de los escenarios")
    filas = [
        {
            "Variable": "Lluvia",
            "Escenario A": evidencia_a[LLUVIA],
            "Escenario B": evidencia_b[LLUVIA],
        },
        {
            "Variable": "Estado de carretera",
            "Escenario A": evidencia_a[ESTADO_CARRETERA],
            "Escenario B": evidencia_b[ESTADO_CARRETERA],
        },
        {
            "Variable": "P(accidente)",
            "Escenario A": f"{escenario_a['accidente']:.1%}",
            "Escenario B": f"{escenario_b['accidente']:.1%}",
        },
        {
            "Variable": "P(no accidente)",
            "Escenario A": f"{escenario_a['no_accidente']:.1%}",
            "Escenario B": f"{escenario_b['no_accidente']:.1%}",
        },
    ]
    st.dataframe(filas, hide_index=True, width="stretch")


mostrar_encabezado(
    "Simulador y comparación",
    "Compara la probabilidad de accidente entre dos escenarios.",
)

resultado_formulario = formulario_comparacion()

if resultado_formulario is not None:
    evidencia_a_actual, evidencia_b_actual = resultado_formulario
    resultado_actual = comparar_escenarios(
        evidencia_a_actual,
        evidencia_b_actual,
    )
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
