"""Página de visualización de la red bayesiana."""

import streamlit as st

from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from components.network_view import grafico_red_bayesiana
from src.services import obtener_estructura_red

mostrar_encabezado(
    "Red bayesiana",
    "Estructura del grafo dirigido y tablas de probabilidad del prototipo.",
)

estructura = obtener_estructura_red()
nodos = estructura["nodos"]
aristas = estructura["aristas"]

columna_nodos, columna_aristas, columna_raices = st.columns(3)
columna_nodos.metric("Nodos", len(nodos))
columna_aristas.metric("Aristas", len(aristas))
columna_raices.metric(
    "Variables raíz",
    sum(1 for nodo in nodos if nodo["tipo"] == "Raíz"),
)

st.subheader("Grafo dirigido")
st.plotly_chart(
    grafico_red_bayesiana(estructura),
    key="red_grafo",
)

st.subheader("Tablas de probabilidad condicional")

variables = [nodo["id"] for nodo in nodos]
finales = [nodo["id"] for nodo in nodos if nodo["tipo"] == "Final"]
indice_inicial = variables.index(finales[0]) if finales else 0

variable_seleccionada = st.selectbox(
    "Variable",
    options=variables,
    index=indice_inicial,
    key="red_variable",
)

cpd = estructura["cpds"][variable_seleccionada]
padres = ", ".join(cpd["padres"]) if cpd["padres"] else "Ninguno (raíz)"
st.caption(f"Padres: {padres}")

filas_cpd = cpd["filas"]
columnas_probabilidad = [
    columna
    for columna in filas_cpd[0]
    if columna == "Probabilidad" or columna.startswith("P(")
]
configuracion_columnas = {
    columna: st.column_config.NumberColumn(columna, format="%.3f")
    for columna in columnas_probabilidad
}

st.dataframe(
    filas_cpd,
    hide_index=True,
    width="stretch",
    column_config=configuracion_columnas,
)

with st.expander("Detalles de los nodos"):
    filas_nodos = [
        {
            "Variable": nodo["id"],
            "Tipo": nodo["tipo"],
            "Estados": ", ".join(nodo["estados"]),
            "Padres": ", ".join(nodo["padres"]) if nodo["padres"] else "—",
        }
        for nodo in nodos
    ]
    st.dataframe(filas_nodos, hide_index=True, width="stretch")

nota_datos_hipoteticos()
