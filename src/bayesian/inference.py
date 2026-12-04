"""Inferencia probabilística sobre las redes bayesianas del proyecto.

Se usa eliminación de variables (``VariableElimination``) de pgmpy, que es
un algoritmo exacto adecuado para una red de 13 nodos binarios. La evidencia
se expresa con nombres de estado (cadenas), no con índices, para que la
interfaz y los servicios no dependan del orden interno de pgmpy.

La validación puede hacerse contra el modelo inyectado. Si no se inyecta un
modelo, se valida contra los estados del modelo completo.
"""

from pgmpy.inference import VariableElimination

from .variables import (
    ACCIDENTE,
    ESTADOS_ACCIDENTE,
    ESTADOS_COMPLETO,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
)

_NODOS_RIESGO = (RIESGO_HUMANO, RIESGO_AMBIENTAL, RIESGO_MECANICO)


def _estados_modelo(modelo) -> dict[str, tuple[str, ...]]:
    """Extrae los estados declarados en las CPD de un modelo pgmpy."""
    estados: dict[str, tuple[str, ...]] = {}
    for nodo in modelo.nodes():
        cpd = modelo.get_cpds(nodo)
        if cpd is None:
            raise ValueError(f"El modelo no tiene CPD para {nodo!r}.")
        estados[nodo] = tuple(cpd.state_names[nodo])
    return estados


def validar_evidencia(evidencia: dict[str, str], modelo=None) -> None:
    """Comprueba que la evidencia use variables y estados conocidos.

    Parameters
    ----------
    evidencia : dict[str, str]
        Variables observadas y su estado.
    modelo : DiscreteBayesianNetwork | None
        Si se indica, la validación usa los nodos y estados de ese modelo.
        Si es ``None``, usa el catálogo del modelo completo.

    Raises
    ------
    ValueError
        Si se indica una variable fuera del modelo o un estado inexistente
        para esa variable.
    """
    if not isinstance(evidencia, dict):
        raise ValueError(
            "La evidencia debe ser un diccionario {variable: estado}."
        )

    estados = (
        _estados_modelo(modelo)
        if modelo is not None
        else ESTADOS_COMPLETO
    )

    for variable, estado in evidencia.items():
        if variable not in estados:
            raise ValueError(
                f"Variable desconocida en la evidencia: {variable!r}. "
                f"Variables válidas: {sorted(estados)}"
            )
        if estado not in estados[variable]:
            raise ValueError(
                f"Estado inválido {estado!r} para {variable!r}. "
                f"Estados válidos: {list(estados[variable])}"
            )


def inferir_distribucion(
    modelo,
    variable: str,
    evidencia: dict[str, str] | None = None,
) -> dict[str, float]:
    """Calcula la distribución posterior de una variable del modelo.

    Parameters
    ----------
    modelo : DiscreteBayesianNetwork
        Red construida por ``construir_red_completa`` o
        ``construir_red_prototipo``.
    variable : str
        Variable cuya distribución se desea.
    evidencia : dict[str, str] | None
        Variables observadas y su estado.

    Returns
    -------
    dict[str, float]
        Probabilidad de cada estado de ``variable``.
    """
    evidencia = evidencia or {}
    validar_evidencia(evidencia, modelo=modelo)

    if variable not in modelo.nodes():
        raise ValueError(
            f"Variable desconocida en el modelo: {variable!r}. "
            f"Variables válidas: {sorted(modelo.nodes())}"
        )

    motor = VariableElimination(modelo)
    resultado = motor.query(
        [variable],
        evidence=evidencia,
        show_progress=False,
    )
    return {
        estado: float(probabilidad)
        for estado, probabilidad in zip(
            resultado.state_names[variable],
            resultado.values,
        )
    }


def inferir_accidente(
    modelo,
    evidencia: dict[str, str] | None = None,
) -> dict[str, float]:
    """Calcula la distribución posterior de ``Accidente``.

    Parameters
    ----------
    modelo : DiscreteBayesianNetwork
        Red construida por ``construir_red_completa`` o
        ``construir_red_prototipo``.
    evidencia : dict[str, str] | None
        Variables observadas y su estado.

    Returns
    -------
    dict[str, float]
        Probabilidad de cada estado de ``Accidente``.
    """
    return inferir_distribucion(modelo, ACCIDENTE, evidencia)


def probabilidad_de_accidente(
    modelo,
    evidencia: dict[str, str] | None = None,
) -> float:
    """Devuelve ``P(Accidente = Sí | evidencia)``."""
    return inferir_accidente(modelo, evidencia)[ESTADOS_ACCIDENTE[1]]


def inferir_riesgos(
    modelo,
    evidencia: dict[str, str] | None = None,
) -> dict[str, dict[str, float]]:
    """Calcula las distribuciones posteriores de los tres riesgos latentes.

    Returns
    -------
    dict[str, dict[str, float]]
        Diccionario con claves ``Riesgo_humano``, ``Riesgo_ambiental`` y
        ``Riesgo_mecanico``; cada valor es la distribución ``Bajo/Alto``.
    """
    evidencia = evidencia or {}
    validar_evidencia(evidencia, modelo=modelo)
    return {
        nodo: inferir_distribucion(modelo, nodo, evidencia)
        for nodo in _NODOS_RIESGO
    }


def efecto_marginal(
    modelo,
    variable: str,
    evidencia_base: dict[str, str] | None = None,
) -> dict[str, float]:
    """Calcula ``P(Accidente=Sí | variable=estado, evidencia_base)``.

    Recorre todos los estados de ``variable`` y devuelve una probabilidad de
    accidente para cada uno. Es la consulta Q4 del diseño.
    """
    evidencia_base = evidencia_base or {}
    validar_evidencia(evidencia_base, modelo=modelo)

    if variable == ACCIDENTE:
        raise ValueError(
            "El efecto marginal debe calcularse sobre una variable distinta "
            "de Accidente."
        )
    if variable not in modelo.nodes():
        raise ValueError(
            f"Variable desconocida en el modelo: {variable!r}. "
            f"Variables válidas: {sorted(modelo.nodes())}"
        )

    estados = _estados_modelo(modelo)[variable]
    resultado: dict[str, float] = {}
    for estado in estados:
        evidencia = dict(evidencia_base)
        evidencia[variable] = estado
        resultado[estado] = probabilidad_de_accidente(modelo, evidencia)
    return resultado
