"""Construcción de la red bayesiana del prototipo.

La red se construye con ``DiscreteBayesianNetwork`` de pgmpy 1.1.x. La
estructura, los estados y las CPD se toman de ``variables.py`` y ``cpt.py``
para mantener una única fuente de verdad.
"""

from pgmpy.models import DiscreteBayesianNetwork

from .cpt import crear_cpds_prototipo
from .variables import DEPENDENCIAS_PROTOTIPO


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
