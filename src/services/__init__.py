"""Capa de servicios del sistema."""

from .risk_service import evaluar_riesgo
from .simulation_service import comparar_escenarios

__all__ = [
    "comparar_escenarios",
    "evaluar_riesgo",
]
