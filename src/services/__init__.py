"""Capa de servicios del sistema."""

from .network_service import obtener_estructura_red
from .risk_service import evaluar_riesgo
from .simulation_service import comparar_escenarios

__all__ = [
    "comparar_escenarios",
    "evaluar_riesgo",
    "obtener_estructura_red",
]
