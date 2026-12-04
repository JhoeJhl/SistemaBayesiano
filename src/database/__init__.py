"""Capa de persistencia del sistema."""

from .history_repository import (
    ErrorPersistencia,
    contar_evaluaciones,
    guardar_evaluacion,
    limpiar_historial,
    listar_evaluaciones,
    resumen_historial,
    ruta_historial,
)

__all__ = [
    "ErrorPersistencia",
    "contar_evaluaciones",
    "guardar_evaluacion",
    "limpiar_historial",
    "listar_evaluaciones",
    "resumen_historial",
    "ruta_historial",
]
