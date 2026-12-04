"""Servicio de comparación de escenarios.

Reutiliza ``evaluar_riesgo`` para obtener las probabilidades y se limita a
calcular la diferencia entre dos escenarios e identificar las variables que
cambiaron. No reimplementa inferencia ni manipula CPD.

Por defecto usa el modelo completo de 13 nodos. Para conservar compatibilidad
con el prototipo se ofrece ``comparar_escenarios_prototipo``.
"""

import math

from src.bayesian import (
    ETIQUETAS_VARIABLES,
    NODOS_RAIZ,
    construir_red_completa,
    construir_red_prototipo,
)

from .risk_service import evaluar_riesgo, evaluar_riesgo_completo

_TOLERANCIA = 1e-12
_ORDEN_VARIABLES = {variable: indice for indice, variable in enumerate(NODOS_RAIZ)}


def _variables_modificadas(
    evidencia_a: dict[str, str],
    evidencia_b: dict[str, str],
) -> list[dict]:
    """Devuelve las variables cuyo estado difiere entre dos escenarios.

    Se comparan las variables presentes en cualquiera de los dos escenarios.
    Si una variable solo aparece en uno, se marca como modificada con ``None``
    en el escenario donde no está presente.
    """
    variables = list(dict.fromkeys([*evidencia_a, *evidencia_b]))
    variables.sort(
        key=lambda variable: _ORDEN_VARIABLES.get(
            variable, len(_ORDEN_VARIABLES)
        )
    )

    modificadas = []
    for variable in variables:
        estado_a = evidencia_a.get(variable)
        estado_b = evidencia_b.get(variable)
        if estado_a != estado_b:
            modificadas.append(
                {
                    "variable": variable,
                    "etiqueta": ETIQUETAS_VARIABLES.get(variable, variable),
                    "escenario_a": estado_a,
                    "escenario_b": estado_b,
                }
            )
    return modificadas


def _comparar_con_modelo(
    escenario_a: dict[str, str] | None,
    escenario_b: dict[str, str] | None,
    modelo,
    evaluador,
) -> dict:
    """Compara dos escenarios reutilizando un único modelo."""
    resultado_a = evaluador(escenario_a, modelo=modelo)
    resultado_b = evaluador(escenario_b, modelo=modelo)

    probabilidad_a = resultado_a["accidente"]
    probabilidad_b = resultado_b["accidente"]
    diferencia = probabilidad_a - probabilidad_b

    if math.isclose(probabilidad_a, probabilidad_b, abs_tol=_TOLERANCIA):
        mas_riesgoso = "empate"
    elif diferencia > 0:
        mas_riesgoso = "A"
    else:
        mas_riesgoso = "B"

    return {
        "escenario_a": resultado_a,
        "escenario_b": resultado_b,
        "diferencia": diferencia,
        "diferencia_absoluta": abs(diferencia),
        "escenario_mas_riesgoso": mas_riesgoso,
        "variables_modificadas": _variables_modificadas(
            resultado_a["evidencia"],
            resultado_b["evidencia"],
        ),
    }


def comparar_escenarios_completo(
    escenario_a: dict[str, str] | None,
    escenario_b: dict[str, str] | None,
    modelo=None,
) -> dict:
    """Compara el riesgo de accidente entre dos escenarios completos.

    Parameters
    ----------
    escenario_a, escenario_b : dict[str, str] | None
        Evidencias de cada escenario. Pueden ser completas o parciales.
        ``None`` o ``{}`` representan el escenario prior.
    modelo : DiscreteBayesianNetwork | None
        Red a consultar. Si es ``None`` se construye el modelo completo una
        sola vez y se reutiliza en ambos escenarios.

    Returns
    -------
    dict
        ``escenario_a`` y ``escenario_b``: resultados de
        ``evaluar_riesgo_completo``.
        ``diferencia``: ``P(A) - P(B)``.
        ``diferencia_absoluta``: ``abs(P(A) - P(B))``.
        ``escenario_mas_riesgoso``: ``"A"``, ``"B"`` o ``"empate"``.
        ``variables_modificadas``: lista de variables con distinto estado,
        incluyendo nombre canónico, etiqueta y valores de cada escenario.

    Raises
    ------
    ValueError
        Si alguno de los escenarios contiene evidencia inválida.
    """
    if modelo is None:
        modelo = construir_red_completa()
    return _comparar_con_modelo(
        escenario_a,
        escenario_b,
        modelo,
        evaluar_riesgo_completo,
    )


def comparar_escenarios(
    escenario_a: dict[str, str] | None,
    escenario_b: dict[str, str] | None,
    modelo=None,
) -> dict:
    """Compara dos escenarios con el prototipo de tres variables.

    Se conserva como interfaz de compatibilidad para las páginas y pruebas
    existentes. Para el modelo completo debe usarse
    ``comparar_escenarios_completo``.
    """
    if modelo is None:
        modelo = construir_red_prototipo()
    return _comparar_con_modelo(
        escenario_a,
        escenario_b,
        modelo,
        evaluar_riesgo,
    )


def comparar_escenarios_prototipo(
    escenario_a: dict[str, str] | None,
    escenario_b: dict[str, str] | None,
    modelo=None,
) -> dict:
    """Alias explícito de ``comparar_escenarios`` para el prototipo."""
    return comparar_escenarios(escenario_a, escenario_b, modelo=modelo)
