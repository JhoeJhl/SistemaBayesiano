"""Servicio de evaluación de riesgo para un escenario.

Esta capa no implementa probabilidades: delega la validación de evidencias
y la inferencia en ``src.bayesian``. Su responsabilidad es exponer un
resultado de negocio estable (probabilidad de accidente y no accidente) que
la interfaz pueda consumir sin conocer pgmpy.
"""

from src.bayesian import (
    ESTADOS_ACCIDENTE,
    construir_red_prototipo,
    inferir_accidente,
    validar_evidencia,
)


def _normalizar_evidencia(evidencia: dict[str, str] | None) -> dict[str, str]:
    """Valida el tipo del contenedor de evidencias y devuelve un diccionario."""
    if evidencia is None:
        return {}
    if not isinstance(evidencia, dict):
        raise ValueError(
            "La evidencia debe ser un diccionario {variable: estado}."
        )
    return evidencia


def evaluar_riesgo(
    evidencia: dict[str, str] | None = None,
    modelo=None,
) -> dict:
    """Calcula el riesgo de accidente para un escenario.

    Parameters
    ----------
    evidencia : dict[str, str] | None
        Variables observadas y su estado, por ejemplo
        ``{"Lluvia": "Sí", "Estado_carretera": "Deficiente"}``. Si es
        ``None`` o ``{}`` se devuelve la distribución prior.
    modelo : DiscreteBayesianNetwork | None
        Red a consultar. Si es ``None`` se construye el prototipo. Permite
        reutilizar una misma red en varias evaluaciones.

    Returns
    -------
    dict
        ``{"accidente": float, "no_accidente": float, "distribucion": dict}``
        donde ``distribucion`` contiene la probabilidad de cada estado de
        ``Accidente``.

    Raises
    ------
    ValueError
        Si la evidencia no es un diccionario o contiene una variable o
        estado desconocido.
    """
    evidencia = _normalizar_evidencia(evidencia)
    validar_evidencia(evidencia)

    if modelo is None:
        modelo = construir_red_prototipo()

    distribucion = inferir_accidente(modelo, evidencia)

    return {
        "accidente": distribucion[ESTADOS_ACCIDENTE[1]],
        "no_accidente": distribucion[ESTADOS_ACCIDENTE[0]],
        "distribucion": distribucion,
    }
