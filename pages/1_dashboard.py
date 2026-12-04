"""Página de dashboard: resumen del riesgo y de la sesión."""

import streamlit as st

from components.charts import (
    grafico_distribucion,
    grafico_evolucion,
    grafico_probabilidad_accidente,
)
from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from src.bayesian import ESTADO_CARRETERA, LLUVIA
from src.services import evaluar_riesgo

mostrar_encabezado(
    "Dashboard",
    "Riesgo base del modelo y evaluaciones realizadas en esta sesión.",
)

resultado_base = evaluar_riesgo()
historial = st.session_state.get("historial_evaluaciones", [])
ultima_evaluacion = historial[-1] if historial else None

columna_base, columna_ultima, columna_total = st.columns(3)

columna_base.metric(
    "Riesgo base",
    f"{resultado_base['accidente']:.1%}",
    help="P(Accidente = Sí) sin evidencia observada.",
)

if ultima_evaluacion is not None:
    diferencia = ultima_evaluacion["accidente"] - resultado_base["accidente"]
    columna_ultima.metric(
        "Última evaluación",
        f"{ultima_evaluacion['accidente']:.1%}",
        delta=f"{diferencia:+.1%} vs. base",
        delta_color="inverse",
    )
else:
    columna_ultima.metric(
        "Última evaluación",
        "—",
        help="Aún no hay evaluaciones en esta sesión.",
    )

columna_total.metric(
    "Evaluaciones en la sesión",
    len(historial),
)

st.divider()

escenario_mostrado = ultima_evaluacion or resultado_base
columna_medidor, columna_distribucion = st.columns([1, 1.2], gap="large")

with columna_medidor:
    st.subheader(
        "Última evaluación" if ultima_evaluacion else "Riesgo base"
    )
    st.plotly_chart(
        grafico_probabilidad_accidente(escenario_mostrado["accidente"]),
        key="dashboard_medidor",
    )

with columna_distribucion:
    st.subheader("Distribución de probabilidad")
    st.plotly_chart(
        grafico_distribucion(escenario_mostrado),
        key="dashboard_distribucion",
    )

if ultima_evaluacion is not None:
    detalle = " · ".join(
        f"{variable}: {estado}"
        for variable, estado in ultima_evaluacion["evidencia"].items()
    )
    st.caption(f"Evidencia aplicada en la última evaluación: {detalle}")

if len(historial) >= 2:
    st.subheader("Evolución de las evaluaciones")
    st.plotly_chart(
        grafico_evolucion(historial),
        key="dashboard_evolucion",
    )

st.subheader("Evaluaciones recientes")

if historial:
    filas = []
    for evaluacion in reversed(historial[-5:]):
        evidencia = evaluacion["evidencia"]
        filas.append(
            {
                "Fecha": evaluacion["fecha"],
                "Lluvia": evidencia.get(LLUVIA, "—"),
                "Estado de carretera": evidencia.get(ESTADO_CARRETERA, "—"),
                "P(accidente)": f"{evaluacion['accidente']:.1%}",
                "P(no accidente)": f"{evaluacion['no_accidente']:.1%}",
            }
        )
    st.dataframe(filas, hide_index=True, width="stretch")
else:
    st.info(
        "Aún no hay evaluaciones en esta sesión. "
        "Realiza una desde la página de evaluación."
    )
    st.page_link(
        "pages/3_evaluacion.py",
        label="Ir a Evaluación de escenarios",
    )

nota_datos_hipoteticos()
