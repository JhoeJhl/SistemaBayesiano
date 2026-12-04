"""Página de historial persistente de evaluaciones."""

import csv
import io
from datetime import datetime

import streamlit as st

from components.layout import mostrar_encabezado, nota_datos_hipoteticos
from src.bayesian import ESTADO_CARRETERA, LLUVIA
from src.database import (
    ErrorPersistencia,
    limpiar_historial,
    listar_evaluaciones,
    resumen_historial,
)

_LIMITE_TABLA = 500


def _fecha_legible(fecha: str) -> str:
    try:
        return datetime.fromisoformat(fecha).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return fecha


def _filas_para_tabla(registros: list[dict]) -> list[dict]:
    return [
        {
            "Fecha": _fecha_legible(registro["fecha"]),
            "Lluvia": registro["evidencia"].get(LLUVIA, "—"),
            "Estado de carretera": registro["evidencia"].get(
                ESTADO_CARRETERA,
                "—",
            ),
            "P(accidente)": registro["probabilidad_accidente"] * 100,
            "P(no accidente)": (
                registro["probabilidad_no_accidente"] * 100
            ),
        }
        for registro in registros
    ]


def _csv_historial(registros: list[dict]) -> bytes:
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow(
        [
            "Fecha",
            "Lluvia",
            "Estado de carretera",
            "P(accidente) %",
            "P(no accidente) %",
        ]
    )
    for registro in registros:
        evidencia = registro["evidencia"]
        escritor.writerow(
            [
                _fecha_legible(registro["fecha"]),
                evidencia.get(LLUVIA, "—"),
                evidencia.get(ESTADO_CARRETERA, "—"),
                round(registro["probabilidad_accidente"] * 100, 2),
                round(registro["probabilidad_no_accidente"] * 100, 2),
            ]
        )
    return salida.getvalue().encode("utf-8")


mostrar_encabezado(
    "Historial de evaluaciones",
    "Registro persistente de escenarios evaluados y sus resultados.",
)

mensaje = st.session_state.pop("historial_mensaje", None)
if mensaje:
    st.success(mensaje)

try:
    resumen = resumen_historial()
    registros = listar_evaluaciones(limite=_LIMITE_TABLA)
except ErrorPersistencia as error:
    st.error(f"No se pudo leer el historial: {error}")
    st.stop()

columna_total, columna_promedio, columna_maximo = st.columns(3)
columna_total.metric("Evaluaciones registradas", resumen["total"])
columna_promedio.metric(
    "Riesgo promedio",
    f"{resumen['promedio']:.1%}" if resumen["total"] else "—",
)
columna_maximo.metric(
    "Riesgo máximo",
    f"{resumen['maximo']:.1%}" if resumen["total"] else "—",
)

st.divider()

if not registros:
    st.info(
        "Aún no hay evaluaciones guardadas. "
        "Realiza una desde la página de evaluación."
    )
    st.page_link(
        "pages/3_evaluacion.py",
        label="Ir a Evaluación de escenarios",
    )
    nota_datos_hipoteticos()
    st.stop()

if resumen["total"] > _LIMITE_TABLA:
    st.caption(
        f"Mostrando las {_LIMITE_TABLA} evaluaciones más recientes "
        f"de {resumen['total']} registradas."
    )

st.subheader("Registro de evaluaciones")
st.dataframe(
    _filas_para_tabla(registros),
    hide_index=True,
    width="stretch",
    column_config={
        "P(accidente)": st.column_config.ProgressColumn(
            "P(accidente) %",
            min_value=0,
            max_value=100,
            format="%.1f",
        ),
        "P(no accidente)": st.column_config.NumberColumn(
            "P(no accidente) %",
            format="%.1f",
        ),
    },
)

st.download_button(
    "Descargar CSV",
    data=_csv_historial(registros),
    file_name="historial_evaluaciones.csv",
    mime="text/csv",
    key="historial_descargar",
)

st.divider()

with st.expander("Mantenimiento"):
    st.caption(
        "Esta acción elimina de forma permanente todas las evaluaciones "
        "guardadas en la base de datos."
    )
    with st.form("form_limpiar_historial", clear_on_submit=True):
        confirmar = st.checkbox(
            "Confirmo que deseo eliminar todo el historial."
        )
        eliminar = st.form_submit_button("Eliminar historial")

    if eliminar and not confirmar:
        st.warning("Marca la casilla de confirmación antes de eliminar.")
    elif eliminar:
        try:
            eliminadas = limpiar_historial()
        except ErrorPersistencia as error:
            st.error(f"No se pudo limpiar el historial: {error}")
        else:
            if eliminadas == 1:
                st.session_state["historial_mensaje"] = (
                    "Se eliminó 1 evaluación del historial."
                )
            else:
                st.session_state["historial_mensaje"] = (
                    f"Se eliminaron {eliminadas} evaluaciones del historial."
                )
            st.rerun()

nota_datos_hipoteticos()
