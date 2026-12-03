"""Motor bayesiano del proyecto (prototipo de tres variables)."""

from .inference import (
    inferir_accidente,
    probabilidad_de_accidente,
    validar_evidencia,
)
from .model import construir_red_prototipo
from .variables import (
    ACCIDENTE,
    DEPENDENCIAS_PROTOTIPO,
    ESTADO_CARRETERA,
    ESTADOS,
    ESTADOS_ACCIDENTE,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    LLUVIA,
)

__all__ = [
    "ACCIDENTE",
    "DEPENDENCIAS_PROTOTIPO",
    "ESTADO_CARRETERA",
    "ESTADOS",
    "ESTADOS_ACCIDENTE",
    "ESTADOS_ESTADO_CARRETERA",
    "ESTADOS_LLUVIA",
    "LLUVIA",
    "construir_red_prototipo",
    "inferir_accidente",
    "probabilidad_de_accidente",
    "validar_evidencia",
]
