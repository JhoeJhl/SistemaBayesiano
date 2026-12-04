"""Supuestos numéricos ilustrativos del modelo completo.

ADVERTENCIA
-----------
Todos los valores de este módulo son **hipotéticos e ilustrativos**. No
provienen de estadísticas oficiales de Bolivia, de literatura revisada ni de
un proceso formal de elicitación con expertos. Su propósito es permitir la
construcción, validación y prueba del motor bayesiano de 13 nodos.

La procedencia de cada nodo se registra en ``PROCEDENCIA_PROBABILIDADES``.
Cuando existan datos oficiales o elicitación experta, solo deben sustituirse
los parámetros de este módulo; el resto del motor no necesita cambios.
"""

from .variables import (
    ACCIDENTE,
    ALCOHOL,
    DISTRACCION,
    ESTADO_CARRETERA,
    FATIGA,
    FRENOS,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    VELOCIDAD_EXCESIVA,
)

VERSION_PROBABILIDADES = "1.0-ilustrativa"

# Probabilidad del segundo estado de cada variable raíz:
#   Alcohol/Fatiga/Distraccion/Velocidad/Lluvia/Niebla: P(Sí)
#   Estado_carretera/Frenos/Neumaticos: P(Deficiente)
PRIORS = {
    ALCOHOL: 0.10,
    FATIGA: 0.20,
    DISTRACCION: 0.25,
    VELOCIDAD_EXCESIVA: 0.30,
    LLUVIA: 0.25,
    NIEBLA: 0.10,
    ESTADO_CARRETERA: 0.20,
    FRENOS: 0.15,
    NEUMATICOS: 0.18,
}

# Pesos de influencia para el modelo Noisy-OR. Cada peso representa la
# probabilidad de que el factor, por sí solo, active el estado de riesgo.
PESOS_NOISY_OR = {
    RIESGO_HUMANO: {
        ALCOHOL: 0.45,
        FATIGA: 0.25,
        DISTRACCION: 0.20,
        VELOCIDAD_EXCESIVA: 0.30,
    },
    RIESGO_AMBIENTAL: {
        LLUVIA: 0.20,
        NIEBLA: 0.30,
        ESTADO_CARRETERA: 0.25,
    },
    RIESGO_MECANICO: {
        FRENOS: 0.40,
        NEUMATICOS: 0.30,
    },
    ACCIDENTE: {
        RIESGO_HUMANO: 0.35,
        RIESGO_AMBIENTAL: 0.20,
        RIESGO_MECANICO: 0.25,
    },
}

# Término de fuga: probabilidad de que el estado de riesgo aparezca por
# causas no modeladas. Se usa como q0 en la fórmula Noisy-OR.
LEAKS = {
    RIESGO_HUMANO: 0.02,
    RIESGO_AMBIENTAL: 0.03,
    RIESGO_MECANICO: 0.02,
    ACCIDENTE: 0.01,
}

_PROCEDENCIA_BASE = {
    "tipo": "supuesto_ilustrativo",
    "fuente": (
        "No aplica: valor hipotético del equipo. No es una estadística "
        "oficial de Bolivia ni un valor validado por expertos."
    ),
    "version": VERSION_PROBABILIDADES,
}

PROCEDENCIA_PROBABILIDADES = {
    ALCOHOL: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Prevalencia ilustrativa de consumo de alcohol al conducir.",
    },
    FATIGA: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Prevalencia ilustrativa de fatiga o descanso insuficiente.",
    },
    DISTRACCION: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Prevalencia ilustrativa de distracciones al conducir.",
    },
    VELOCIDAD_EXCESIVA: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Prevalencia ilustrativa de velocidad inadecuada.",
    },
    LLUVIA: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Probabilidad ilustrativa de lluvia en el escenario evaluado.",
    },
    NIEBLA: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Probabilidad ilustrativa de niebla en el escenario evaluado.",
    },
    ESTADO_CARRETERA: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Probabilidad ilustrativa de calzada deficiente.",
    },
    FRENOS: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Probabilidad ilustrativa de frenos deficientes.",
    },
    NEUMATICOS: {
        **_PROCEDENCIA_BASE,
        "metodo": "prior hipotética",
        "justificacion": "Probabilidad ilustrativa de neumáticos deficientes.",
    },
    RIESGO_HUMANO: {
        **_PROCEDENCIA_BASE,
        "metodo": "Noisy-OR",
        "justificacion": (
            "Combinación ilustrativa de alcohol, fatiga, distracción y "
            "velocidad excesiva, con término de fuga."
        ),
    },
    RIESGO_AMBIENTAL: {
        **_PROCEDENCIA_BASE,
        "metodo": "Noisy-OR",
        "justificacion": (
            "Combinación ilustrativa de lluvia, niebla y estado de carretera, "
            "con término de fuga."
        ),
    },
    RIESGO_MECANICO: {
        **_PROCEDENCIA_BASE,
        "metodo": "Noisy-OR",
        "justificacion": (
            "Combinación ilustrativa de estado de frenos y neumáticos, con "
            "término de fuga."
        ),
    },
    ACCIDENTE: {
        **_PROCEDENCIA_BASE,
        "metodo": "Noisy-OR",
        "justificacion": (
            "Combinación ilustrativa de los tres riesgos agregados, con "
            "término de fuga."
        ),
    },
}

CRITERIOS_ASIGNACION = {
    "prior": (
        "Cada variable raíz recibe una probabilidad base hipotética para su "
        "segundo estado (Sí o Deficiente)."
    ),
    "noisy_or": (
        "Los nodos con padres usan P(riesgo=Alto|padres) = "
        "1 - (1 - leak) * producto(1 - peso_i) para los padres activos. "
        "El estado de riesgo de cada padre es su segundo estado."
    ),
    "normalizacion": (
        "La probabilidad del estado complementario se calcula como 1 - p, "
        "de modo que cada columna de la CPT suma 1."
    ),
    "trazabilidad": (
        "Todo valor se etiqueta como supuesto_ilustrativo y se documenta en "
        "docs/07_probabilidades_modelo_completo.md."
    ),
}
