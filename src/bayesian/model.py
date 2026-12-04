"""Construcción de las redes bayesianas del proyecto.

La red se construye con ``DiscreteBayesianNetwork`` de pgmpy 1.1.x. La
estructura, los estados y las CPD se toman de ``variables.py`` y ``cpt.py``
para mantener una única fuente de verdad.

Se conserva ``construir_red_prototipo`` como referencia funcional y se añade
``construir_red_completa`` para el modelo de 13 nodos.
"""

from pgmpy.models import DiscreteBayesianNetwork

from .cpt import crear_cpds_completo, crear_cpds_prototipo
from .variables import DEPENDENCIAS_COMPLETO, DEPENDENCIAS_PROTOTIPO


def construir_red_prototipo() -> DiscreteBayesianNetwork:
    """Construye y valida la red bayesiana de tres variables.

    Estructura:
        Lluvia           -> Accidente
        Estado_carretera -> Accidente

    Returns
    -------
    DiscreteBayesianNetwork
        Red con sus CPD asociadas y validada con ``check_model``.

    Raises
    ------
    ValueError
        Si falta una CPD, sus padres no coinciden con el grafo o alguna
        fila de probabilidad no suma 1.
    """
    modelo = DiscreteBayesianNetwork(DEPENDENCIAS_PROTOTIPO)
    modelo.add_cpds(*crear_cpds_prototipo())
    modelo.check_model()
    return modelo


def construir_red_completa() -> DiscreteBayesianNetwork:
    """Construye y valida la red bayesiana completa de 13 nodos.

    Estructura:
        9 factores observables -> 3 riesgos latentes -> Accidente

    Returns
    -------
    DiscreteBayesianNetwork
        Red con las 13 CPD y validada con ``check_model``.

    Raises
    ------
    ValueError
        Si falta una CPD, los padres no coinciden con el DAG, el grafo tiene
        ciclos o alguna columna de probabilidad no suma 1.
    """
    modelo = DiscreteBayesianNetwork(DEPENDENCIAS_COMPLETO)
    modelo.add_cpds(*crear_cpds_completo())
    modelo.check_model()
    return modelo
