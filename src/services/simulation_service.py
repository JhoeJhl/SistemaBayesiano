"""Servicio de comparación de escenarios.

Reutiliza ``evaluar_riesgo`` para obtener las probabilidades y se limita a
calcular la diferencia entre dos escenarios. No reimplementa inferencia ni
manipula CPD.
"""

import math

from src.bayesian import construir_red_prototipo

from .risk_service import evaluar_riesgo

_TOLERANCIA = 1e-12


def comparar_escenarios(
    escenario_a: dict[str, str] | None,
    escenario_b: dict[str, str] | None,
    modelo=None,
) -> dict:
    """Compara el riesgo de accidente entre dos escenarios.

    Parameters
    ----------
    escenario_a, escenario_b : dict[str, str] | None
        Evidencias de cada escenario. ``None`` o ``{}`` representan el
        escenario prior (sin evidencia).
    modelo : DiscreteBayesianNetwork | None
        Red a consultar. Si es ``None`` se construye una sola vez y se
        reutiliza en ambos escenarios.

    Returns
    -------
    dict
        ``escenario_a`` y ``escenario_b``: resultados de ``evaluar_riesgo``.
        ``diferencia``: ``P(A) - P(B)`` (A menos B).
        ``diferencia_absoluta``: ``abs(P(A) - P(B))``.
        ``escenario_mas_riesgoso``: ``"A"``, ``"B"`` o ``"empate"``.

    Raises
    ------
    ValueError
        Si alguno de los escenarios contiene evidencia inválida.
    """
    if modelo is None:
        modelo = construir_red_prototipo()

    resultado_a = evaluar_riesgo(escenario_a, modelo=modelo)
    resultado_b = evaluar_riesgo(escenario_b, modelo=modelo)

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
    }
