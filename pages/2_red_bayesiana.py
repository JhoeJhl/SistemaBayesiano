"""Página de visualización de la red bayesiana."""

import streamlit as st

from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from components.network_view import ETIQUETAS_TIPO, grafico_red_bayesiana
from src.bayesian import (
    ACCIDENTE,
    DEPENDENCIAS_COMPLETO,
    ETIQUETAS_VARIABLES,
    GRUPOS_VARIABLES,
    NODOS_COMPLETO,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
)
from src.services import obtener_estructura_red_completa

_ORDEN_NODOS = {
    nodo: indice for indice, nodo in enumerate(NODOS_COMPLETO)
}


def _etiqueta(variable: str) -> str:
    """Devuelve la etiqueta legible de una variable."""
    return ETIQUETAS_VARIABLES.get(variable, variable)


def _etiquetas_grupo(grupo: str) -> str:
    """Devuelve las etiquetas de un grupo separadas por comas."""
    return ", ".join(
        _etiqueta(variable) for variable in GRUPOS_VARIABLES[grupo]
    )


def _filas_nodos(nodos: list[dict]) -> list[dict]:
    """Prepara la tabla de estados, clasificación y padres."""
    return [
        {
            "Variable": _etiqueta(nodo["id"]),
            "Identificador": nodo["id"],
            "Clasificación": ETIQUETAS_TIPO.get(
                nodo["tipo"],
                nodo["tipo"],
            ),
            "Estados": ", ".join(nodo["estados"]),
            "Padres": (
                ", ".join(_etiqueta(padre) for padre in nodo["padres"])
                if nodo["padres"]
                else "Ninguno"
            ),
        }
        for nodo in nodos
    ]


mostrar_encabezado(
    "Red bayesiana",
    "Estructura del grafo dirigido del modelo completo de 13 nodos.",
)

estructura = obtener_estructura_red_completa()
nodos = sorted(
    estructura["nodos"],
    key=lambda nodo: _ORDEN_NODOS.get(
        nodo["id"],
        len(_ORDEN_NODOS),
    ),
)
aristas = estructura["aristas"]

columna_nodos, columna_aristas, columna_entrada, columna_intermedio, (
    columna_resultado
) = st.columns(5)

columna_nodos.metric("Nodos", len(nodos))
columna_aristas.metric("Aristas", len(aristas))
columna_entrada.metric(
    "Entrada",
    sum(1 for nodo in nodos if nodo["tipo"] == "Raíz"),
)
columna_intermedio.metric(
    "Intermedios",
    sum(1 for nodo in nodos if nodo["tipo"] == "Intermedio"),
)
columna_resultado.metric(
    "Resultado",
    sum(1 for nodo in nodos if nodo["tipo"] == "Final"),
)

st.subheader("Grafo dirigido")
st.plotly_chart(
    grafico_red_bayesiana(estructura),
    key="red_grafo",
)
st.caption(
    "Leyenda: azul = entrada, naranja = intermedio, rojo = resultado. "
    "Las flechas indican dependencia condicional."
)

st.subheader("Dependencias del modelo")
st.markdown(
    f"- **Factores humanos** ({_etiquetas_grupo('humano')}) → "
    f"**{_etiqueta(RIESGO_HUMANO)}** → **{_etiqueta(ACCIDENTE)}**.\n"
    f"- **Factores ambientales y viales** "
    f"({_etiquetas_grupo('ambiental')}) → "
    f"**{_etiqueta(RIESGO_AMBIENTAL)}** → **{_etiqueta(ACCIDENTE)}**.\n"
    f"- **Factores mecánicos** ({_etiquetas_grupo('mecanico')}) → "
    f"**{_etiqueta(RIESGO_MECANICO)}** → **{_etiqueta(ACCIDENTE)}**."
)
st.caption(
    "Cada riesgo intermedio resume su grupo de factores. Los tres riesgos "
    "intermedios son los padres directos del nodo resultado."
)

aristas_modelo = {
    (arista["origen"], arista["destino"]) for arista in aristas
}
if aristas_modelo == set(DEPENDENCIAS_COMPLETO):
    st.success(
        "Las 12 conexiones coinciden con las dependencias aprobadas en "
        "`src/bayesian/variables.py`."
    )
else:
    st.warning(
        "Las conexiones del modelo no coinciden con las dependencias "
        "aprobadas en `src/bayesian/variables.py`."
    )

st.subheader("Estados y padres por variable")
st.dataframe(
    _filas_nodos(nodos),
    hide_index=True,
    width="stretch",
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
    format_func=_etiqueta,
)

cpd = estructura["cpds"][variable_seleccionada]
padres = (
    ", ".join(_etiqueta(padre) for padre in cpd["padres"])
    if cpd["padres"]
    else "Ninguno (raíz)"
)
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

nota_datos_hipoteticos()
