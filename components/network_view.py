"""Visualización de la red bayesiana con NetworkX y Plotly."""

import networkx as nx
import plotly.graph_objects as go

from src.bayesian import ETIQUETAS_VARIABLES, NODOS_COMPLETO

ETIQUETAS_TIPO = {
    "Raíz": "Entrada",
    "Intermedio": "Intermedio",
    "Final": "Resultado",
}

_COLORES = {
    "Raíz": "#2563eb",
    "Intermedio": "#d97706",
    "Final": "#dc2626",
}

_ORDEN_NODOS = {
    nodo: indice for indice, nodo in enumerate(NODOS_COMPLETO)
}


def _etiqueta(variable: str) -> str:
    """Devuelve la etiqueta legible de una variable."""
    return ETIQUETAS_VARIABLES.get(variable, variable)


def construir_grafo(estructura: dict) -> nx.DiGraph:
    """Convierte la estructura del servicio en un ``DiGraph`` de NetworkX."""
    grafo = nx.DiGraph()
    for nodo in estructura["nodos"]:
        grafo.add_node(nodo["id"], **nodo)
    for arista in estructura["aristas"]:
        grafo.add_edge(arista["origen"], arista["destino"])
    return grafo


def _posiciones(grafo: nx.DiGraph) -> dict:
    """Asigna posiciones por generación topológica (izquierda a derecha)."""
    posiciones = {}
    for nivel, generacion in enumerate(nx.topological_generations(grafo)):
        nodos_ordenados = sorted(
            generacion,
            key=lambda nodo: _ORDEN_NODOS.get(nodo, len(_ORDEN_NODOS)),
        )
        cantidad = len(nodos_ordenados)
        for indice, nodo in enumerate(nodos_ordenados):
            posiciones[nodo] = (nivel, (cantidad - 1) / 2 - indice)
    return posiciones


def _texto_hover(nodo: str, datos: dict) -> str:
    padres = ", ".join(_etiqueta(padre) for padre in datos["padres"])
    padres = padres if padres else "—"
    estados = ", ".join(datos["estados"])
    tipo = ETIQUETAS_TIPO.get(datos["tipo"], datos["tipo"])
    return (
        f"<b>{_etiqueta(nodo)}</b><br>"
        f"Identificador: {nodo}<br>"
        f"Clasificación: {tipo}<br>"
        f"Estados: {estados}<br>"
        f"Padres: {padres}"
    )


def grafico_red_bayesiana(estructura: dict) -> go.Figure:
    """Devuelve el grafo dirigido renderizado con Plotly.

    NetworkX se usa para el grafo y el layout; Plotly para la interacción.
    """
    grafo = construir_grafo(estructura)
    posiciones = _posiciones(grafo)

    figura = go.Figure()

    aristas_x, aristas_y = [], []
    for origen, destino in grafo.edges():
        x_origen, y_origen = posiciones[origen]
        x_destino, y_destino = posiciones[destino]
        aristas_x.extend([x_origen, x_destino, None])
        aristas_y.extend([y_origen, y_destino, None])

    figura.add_trace(
        go.Scatter(
            x=aristas_x,
            y=aristas_y,
            mode="lines",
            line={"color": "#94a3b8", "width": 1.5},
            hoverinfo="none",
            showlegend=False,
        )
    )

    for origen, destino in grafo.edges():
        x_origen, y_origen = posiciones[origen]
        x_destino, y_destino = posiciones[destino]
        figura.add_annotation(
            x=x_destino,
            y=y_destino,
            ax=x_origen,
            ay=y_origen,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=1.5,
            arrowcolor="#64748b",
            text="",
        )

    for tipo, color in _COLORES.items():
        nodos_tipo = [
            nodo
            for nodo in grafo.nodes
            if grafo.nodes[nodo]["tipo"] == tipo
        ]
        if not nodos_tipo:
            continue

        figura.add_trace(
            go.Scatter(
                x=[posiciones[nodo][0] for nodo in nodos_tipo],
                y=[posiciones[nodo][1] for nodo in nodos_tipo],
                mode="markers+text",
                marker={
                    "size": 46,
                    "color": color,
                    "line": {"color": "white", "width": 2},
                },
                text=[_etiqueta(nodo) for nodo in nodos_tipo],
                textposition="bottom center",
                textfont={"size": 11, "color": "#0f172a"},
                hovertext=[
                    _texto_hover(nodo, grafo.nodes[nodo])
                    for nodo in nodos_tipo
                ],
                hoverinfo="text",
                name=ETIQUETAS_TIPO[tipo],
            )
        )

    figura.update_layout(
        height=720,
        margin={"l": 20, "r": 20, "t": 40, "b": 20},
        showlegend=True,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "x": 0,
        },
        xaxis={"visible": False},
        yaxis={"visible": False},
        plot_bgcolor="white",
        hovermode="closest",
    )
    return figura
