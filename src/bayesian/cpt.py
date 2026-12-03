"""Tablas de probabilidad condicional (CPD) del prototipo.

ATENCIÓN: todos los valores de este módulo son **hipotéticos e ilustrativos**.
No provienen de estadísticas oficiales ni de literatura revisada. Su único
propósito es comprobar que el motor bayesiano construye y consulta la red
correctamente. Cualquier valor definitivo deberá pasar por la estrategia de
elicitación y trazabilidad definida en
``docs/03_diseno_modelo_bayesiano.md`` (sección 8).

Las CPD se declaran como ``TabularCPD`` de pgmpy. En una CPD con evidencia,
cada columna corresponde a una configuración de los padres y cada fila a un
estado de la variable hija; el orden de las columnas sigue el orden de
``evidence`` y el de los estados definido en ``variables.py``.
"""

from pgmpy.factors.discrete import TabularCPD

from .variables import (
    ACCIDENTE,
    ESTADO_CARRETERA,
    ESTADOS_ACCIDENTE,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    LLUVIA,
)

# P(Lluvia)
# Hipotético: 25 % de probabilidad de lluvia en el escenario evaluado.
_VALORES_LLUVIA = [
    [0.75],  # Lluvia = No
    [0.25],  # Lluvia = Sí
]

# P(Estado_carretera)
# Hipotético: 20 % de probabilidad de encontrar la vía deficiente.
_VALORES_ESTADO_CARRETERA = [
    [0.80],  # Estado_carretera = Adecuado
    [0.20],  # Estado_carretera = Deficiente
]

# P(Accidente | Lluvia, Estado_carretera)
# Hipotético. Orden de columnas:
#   (No, Adecuado), (No, Deficiente), (Sí, Adecuado), (Sí, Deficiente)
_VALORES_ACCIDENTE = [
    [0.98, 0.70, 0.88, 0.30],  # Accidente = No
    [0.02, 0.30, 0.12, 0.70],  # Accidente = Sí
]


def crear_cpd_lluvia() -> TabularCPD:
    """Crea la CPD raíz de ``Lluvia`` (valores hipotéticos)."""
    return TabularCPD(
        variable=LLUVIA,
        variable_card=len(ESTADOS_LLUVIA),
        values=_VALORES_LLUVIA,
        state_names={LLUVIA: list(ESTADOS_LLUVIA)},
    )


def crear_cpd_estado_carretera() -> TabularCPD:
    """Crea la CPD raíz de ``Estado_carretera`` (valores hipotéticos)."""
    return TabularCPD(
        variable=ESTADO_CARRETERA,
        variable_card=len(ESTADOS_ESTADO_CARRETERA),
        values=_VALORES_ESTADO_CARRETERA,
        state_names={
            ESTADO_CARRETERA: list(ESTADOS_ESTADO_CARRETERA),
        },
    )


def crear_cpd_accidente() -> TabularCPD:
    """Crea la CPD de ``Accidente`` dados ``Lluvia`` y ``Estado_carretera``."""
    return TabularCPD(
        variable=ACCIDENTE,
        variable_card=len(ESTADOS_ACCIDENTE),
        values=_VALORES_ACCIDENTE,
        evidence=[LLUVIA, ESTADO_CARRETERA],
        evidence_card=[
            len(ESTADOS_LLUVIA),
            len(ESTADOS_ESTADO_CARRETERA),
        ],
        state_names={
            LLUVIA: list(ESTADOS_LLUVIA),
            ESTADO_CARRETERA: list(ESTADOS_ESTADO_CARRETERA),
            ACCIDENTE: list(ESTADOS_ACCIDENTE),
        },
    )


def crear_cpds_prototipo() -> list[TabularCPD]:
    """Devuelve todas las CPD del prototipo."""
    return [
        crear_cpd_lluvia(),
        crear_cpd_estado_carretera(),
        crear_cpd_accidente(),
    ]
