"""Capa de servicios del sistema."""

from .network_service import (
    obtener_estructura_red,
    obtener_estructura_red_completa,
)
from .risk_service import evaluar_riesgo, evaluar_riesgo_completo
from .simulation_service import (
    comparar_escenarios,
    comparar_escenarios_completo,
)

__all__ = [
    "comparar_escenarios",
    "comparar_escenarios_completo",
    "evaluar_riesgo",
    "evaluar_riesgo_completo",
    "obtener_estructura_red",
    "obtener_estructura_red_completa",
]
