"""Gráficos Plotly reutilizables por las páginas."""

import plotly.graph_objects as go

from src.bayesian import (
    ETIQUETAS_VARIABLES,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
)


def grafico_probabilidad_accidente(probabilidad: float) -> go.Figure:
    """Devuelve un medidor con la probabilidad de accidente en porcentaje.

    Parameters
    ----------
    probabilidad : float
        Valor entre 0 y 1.
    """
    figura = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=probabilidad * 100,
            number={"suffix": "%", "valueformat": ".1f"},
            title={"text": "Probabilidad de accidente"},
            gauge={
                "axis": {"range": [0, 100], "ticksuffix": "%"},
                "bar": {"color": "#2563eb"},
                "bgcolor": "#e2e8f0",
                "borderwidth": 0,
            },
        )
    )
    figura.update_layout(
        height=300,
        margin={"l": 30, "r": 30, "t": 60, "b": 10},
    )
    return figura


def grafico_comparacion(resultado: dict) -> go.Figure:
    """Devuelve barras agrupadas para comparar dos escenarios.

    Parameters
    ----------
    resultado : dict
        Salida de ``comparar_escenarios``, con las claves ``escenario_a``
        y ``escenario_b``.
    """
    escenarios = ["Escenario A", "Escenario B"]
    escenario_a = resultado["escenario_a"]
    escenario_b = resultado["escenario_b"]

    accidente = [
        escenario_a["accidente"] * 100,
        escenario_b["accidente"] * 100,
    ]
    no_accidente = [
        escenario_a["no_accidente"] * 100,
        escenario_b["no_accidente"] * 100,
    ]

    figura = go.Figure(
        data=[
            go.Bar(
                name="Accidente",
                x=escenarios,
                y=accidente,
                marker_color="#dc2626",
                text=[f"{valor:.1f}%" for valor in accidente],
                textposition="auto",
            ),
            go.Bar(
                name="No accidente",
                x=escenarios,
                y=no_accidente,
                marker_color="#16a34a",
                text=[f"{valor:.1f}%" for valor in no_accidente],
                textposition="auto",
            ),
        ]
    )
    figura.update_layout(
        barmode="group",
        height=340,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        yaxis_title="Probabilidad (%)",
        yaxis_range=[0, 100],
        legend_title_text="",
    )
    return figura


def grafico_evolucion(historial: list[dict]) -> go.Figure:
    """Devuelve la evolución de la probabilidad de accidente por evaluación.

    Parameters
    ----------
    historial : list[dict]
        Evaluaciones en orden cronológico. Cada elemento debe contener
        ``accidente`` (float) y ``fecha`` (str).
    """
    indices = list(range(1, len(historial) + 1))
    probabilidades = [item["accidente"] * 100 for item in historial]
    fechas = [item["fecha"] for item in historial]

    figura = go.Figure(
        go.Scatter(
            x=indices,
            y=probabilidades,
            mode="lines+markers",
            text=fechas,
            hovertemplate=(
                "Evaluación %{x}<br>%{text}<br>"
                "P(accidente) = %{y:.1f}%<extra></extra>"
            ),
            line={"color": "#2563eb", "width": 2},
            marker={"size": 8, "color": "#2563eb"},
        )
    )
    figura.update_layout(
        height=320,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        xaxis_title="Evaluación",
        yaxis_title="P(accidente) (%)",
        yaxis_range=[0, 100],
        showlegend=False,
    )
    return figura


def grafico_riesgos(riesgos: dict) -> go.Figure:
    """Devuelve barras agrupadas para los tres riesgos intermedios.

    Parameters
    ----------
    riesgos : dict
        Salida de ``evaluar_riesgo_completo`` en la clave ``riesgos``.
        Cada nodo contiene las probabilidades de ``Bajo`` y ``Alto``.
    """
    nodos = (RIESGO_HUMANO, RIESGO_AMBIENTAL, RIESGO_MECANICO)
    etiquetas = [ETIQUETAS_VARIABLES[nodo] for nodo in nodos]
    bajo = [riesgos[nodo]["Bajo"] * 100 for nodo in nodos]
    alto = [riesgos[nodo]["Alto"] * 100 for nodo in nodos]

    figura = go.Figure(
        data=[
            go.Bar(
                name="Bajo",
                x=etiquetas,
                y=bajo,
                marker_color="#16a34a",
                text=[f"{valor:.1f}%" for valor in bajo],
                textposition="auto",
            ),
            go.Bar(
                name="Alto",
                x=etiquetas,
                y=alto,
                marker_color="#dc2626",
                text=[f"{valor:.1f}%" for valor in alto],
                textposition="auto",
            ),
        ]
    )
    figura.update_layout(
        barmode="group",
        height=340,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        yaxis_title="Probabilidad (%)",
        yaxis_range=[0, 100],
        legend_title_text="",
    )
    return figura


def grafico_distribucion(resultado: dict) -> go.Figure:
    """Devuelve una barra comparativa de accidente y no accidente."""
    etiquetas = ["Accidente", "No accidente"]
    valores = [
        resultado["accidente"] * 100,
        resultado["no_accidente"] * 100,
    ]

    figura = go.Figure(
        go.Bar(
            x=etiquetas,
            y=valores,
            text=[f"{valor:.1f}%" for valor in valores],
            textposition="auto",
            marker_color=["#dc2626", "#16a34a"],
        )
    )
    figura.update_layout(
        height=300,
        margin={"l": 20, "r": 20, "t": 30, "b": 20},
        yaxis_title="Probabilidad (%)",
        yaxis_range=[0, 100],
        showlegend=False,
    )
    return figura
