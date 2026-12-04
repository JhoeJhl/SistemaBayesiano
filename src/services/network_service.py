"""Servicio de lectura de la estructura de la red bayesiana.

Este módulo no realiza inferencia ni modifica probabilidades: extrae del
modelo ya construido los nodos, las aristas y las tablas de probabilidad en
estructuras simples (diccionarios y listas) listas para la interfaz.
"""

from itertools import product

from src.bayesian import construir_red_completa, construir_red_prototipo


def _tipo_nodo(modelo, nodo: str) -> str:
    """Clasifica un nodo según su posición en el grafo."""
    padres = list(modelo.get_parents(nodo))
    hijos = list(modelo.get_children(nodo))

    if not padres:
        return "Raíz"
    if not hijos:
        return "Final"
    return "Intermedio"


def _tabla_cpd(cpd) -> list[dict]:
    """Convierte una ``TabularCPD`` en filas listas para mostrar."""
    variable = cpd.variable
    estados = list(cpd.state_names[variable])
    padres = list(cpd.variables[1:])
    valores = cpd.get_values()

    if not padres:
        return [
            {"Estado": estado, "Probabilidad": float(valores[i][0])}
            for i, estado in enumerate(estados)
        ]

    combinaciones = list(
        product(*[cpd.state_names[padre] for padre in padres])
    )
    filas = []
    for columna, combinacion in enumerate(combinaciones):
        fila = dict(zip(padres, combinacion))
        for i, estado in enumerate(estados):
            fila[f"P({variable}={estado})"] = float(valores[i][columna])
        filas.append(fila)
    return filas


def obtener_estructura_red(modelo=None) -> dict:
    """Devuelve nodos, aristas y CPT de la red en estructuras simples.

    Parameters
    ----------
    modelo : DiscreteBayesianNetwork | None
        Red a inspeccionar. Si es ``None`` se construye el prototipo.

    Returns
    -------
    dict
        ``nodos``: lista con ``id``, ``estados``, ``padres``, ``hijos`` y
        ``tipo``. ``aristas``: lista de ``{"origen", "destino"}``. ``cpds``:
        diccionario por variable con ``padres``, ``estados`` y ``filas``.
    """
    if modelo is None:
        modelo = construir_red_prototipo()

    nodos = []
    for nodo in modelo.nodes():
        cpd = modelo.get_cpds(nodo)
        nodos.append(
            {
                "id": nodo,
                "estados": list(cpd.state_names[nodo]),
                "padres": list(modelo.get_parents(nodo)),
                "hijos": list(modelo.get_children(nodo)),
                "tipo": _tipo_nodo(modelo, nodo),
            }
        )

    aristas = [
        {"origen": origen, "destino": destino}
        for origen, destino in modelo.edges()
    ]

    cpds = {}
    for cpd in modelo.get_cpds():
        cpds[cpd.variable] = {
            "padres": list(cpd.variables[1:]),
            "estados": list(cpd.state_names[cpd.variable]),
            "filas": _tabla_cpd(cpd),
        }

    return {
        "nodos": nodos,
        "aristas": aristas,
        "cpds": cpds,
    }


def obtener_estructura_red_completa() -> dict:
    """Devuelve nodos, aristas y CPT del modelo completo de 13 nodos."""
    return obtener_estructura_red(construir_red_completa())
