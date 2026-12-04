"""Servicio de evaluación de riesgo para un escenario.

La capa de servicios no implementa probabilidades: delega la validación y la
inferencia en ``src.bayesian``. Por defecto utiliza el modelo completo de 13
nodos y devuelve, además de la distribución de ``Accidente``, las
distribuciones de los tres riesgos intermedios y la evidencia aplicada.

Para conservar compatibilidad con el prototipo se ofrece
``evaluar_riesgo_prototipo``.
"""

from src.bayesian import (
    ESTADOS_ACCIDENTE,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    construir_red_completa,
    construir_red_prototipo,
    inferir_accidente,
    inferir_riesgos,
    validar_evidencia,
)

_NODOS_RIESGO = (RIESGO_HUMANO, RIESGO_AMBIENTAL, RIESGO_MECANICO)


def _normalizar_evidencia(evidencia: dict[str, str] | None) -> dict[str, str]:
    """Valida el tipo del contenedor de evidencias y devuelve un diccionario."""
    if evidencia is None:
        return {}
    if not isinstance(evidencia, dict):
        raise ValueError(
            "La evidencia debe ser un diccionario {variable: estado}."
        )
    return evidencia


def _tiene_nodos_de_riesgo(modelo) -> bool:
    """Indica si el modelo contiene los tres nodos intermedios."""
    return all(nodo in modelo.nodes() for nodo in _NODOS_RIESGO)


def _evaluar_con_modelo(
    evidencia: dict[str, str] | None,
    modelo,
) -> dict:
    """Evalúa un escenario con un modelo ya construido."""
    evidencia_normalizada = _normalizar_evidencia(evidencia)
    validar_evidencia(evidencia_normalizada, modelo=modelo)

    distribucion = inferir_accidente(modelo, evidencia_normalizada)
    riesgos = (
        inferir_riesgos(modelo, evidencia_normalizada)
        if _tiene_nodos_de_riesgo(modelo)
        else {}
    )

    return {
        "accidente": distribucion[ESTADOS_ACCIDENTE[1]],
        "no_accidente": distribucion[ESTADOS_ACCIDENTE[0]],
        "distribucion": distribucion,
        "riesgos": riesgos,
        "evidencia": dict(evidencia_normalizada),
    }


def evaluar_riesgo_completo(
    evidencia: dict[str, str] | None = None,
    modelo=None,
) -> dict:
    """Calcula el riesgo de accidente con el modelo completo de 13 nodos.

    Parameters
    ----------
    evidencia : dict[str, str] | None
        Variables observadas y su estado. Puede ser evidencia parcial o
        completa de las nueve variables de entrada. Si es ``None`` o ``{}``
        se devuelve la distribución prior.
    modelo : DiscreteBayesianNetwork | None
        Red a consultar. Si es ``None`` se construye el modelo completo.
        Permite reutilizar una red ya construida.

    Returns
    -------
    dict
        ``accidente``: ``P(Accidente = Sí | evidencia)``.
        ``no_accidente``: ``P(Accidente = No | evidencia)``.
        ``distribucion``: distribución completa de ``Accidente``.
        ``riesgos``: distribuciones de ``Riesgo_humano``,
        ``Riesgo_ambiental`` y ``Riesgo_mecanico``. Si el modelo inyectado
        no contiene esos nodos, el diccionario queda vacío.
        ``evidencia``: copia de la evidencia validada.

    Raises
    ------
    ValueError
        Si la evidencia no es un diccionario o contiene una variable o
        estado desconocido para el modelo.
    """
    if modelo is None:
        modelo = construir_red_completa()
    return _evaluar_con_modelo(evidencia, modelo)


def evaluar_riesgo(
    evidencia: dict[str, str] | None = None,
    modelo=None,
) -> dict:
    """Evalúa un escenario con el prototipo de tres variables.

    Se conserva como interfaz de compatibilidad para las páginas y pruebas
    existentes. Para el modelo completo debe usarse
    ``evaluar_riesgo_completo``.
    """
    if modelo is None:
        modelo = construir_red_prototipo()
    return _evaluar_con_modelo(evidencia, modelo)


def evaluar_riesgo_prototipo(
    evidencia: dict[str, str] | None = None,
    modelo=None,
) -> dict:
    """Alias explícito de ``evaluar_riesgo`` para el prototipo."""
    return evaluar_riesgo(evidencia, modelo=modelo)
