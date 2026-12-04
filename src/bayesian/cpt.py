"""Tablas de probabilidad condicional (CPD/CPT) del motor bayesiano.

El módulo contiene dos bloques independientes:

1. Las CPT del prototipo de tres variables, conservadas como referencia.
2. Las CPT del modelo completo de 13 nodos, generadas a partir de los
   supuestos ilustrativos de ``assumptions.py``.

ADVERTENCIA: todos los valores del modelo completo son hipotéticos. No
provienen de estadísticas oficiales ni de literatura revisada. Ver
``docs/07_probabilidades_modelo_completo.md``.
"""

from itertools import product

from pgmpy.factors.discrete import TabularCPD

from .assumptions import LEAKS, PESOS_NOISY_OR, PRIORS
from .variables import (
    ACCIDENTE,
    ALCOHOL,
    DISTRACCION,
    ESTADO_CARRETERA,
    ESTADOS_ACCIDENTE,
    ESTADOS_COMPLETO,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    FATIGA,
    FRENOS,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
    PADRES_COMPLETO,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    VELOCIDAD_EXCESIVA,
)

# ---------------------------------------------------------------------------
# Prototipo de tres variables
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Modelo completo de 13 nodos
# ---------------------------------------------------------------------------


def _validar_probabilidad(nombre: str, valor: float) -> float:
    """Valida que una probabilidad esté en [0, 1]."""
    valor = float(valor)
    if not 0.0 <= valor <= 1.0:
        raise ValueError(
            f"La probabilidad de {nombre!r} debe estar entre 0 y 1; "
            f"se recibió {valor}."
        )
    return valor


def crear_cpd_raiz(variable: str, probabilidad_segundo_estado: float) -> TabularCPD:
    """Crea la CPT de una variable raíz binaria.

    Parameters
    ----------
    variable : str
        Identificador de la variable raíz.
    probabilidad_segundo_estado : float
        Probabilidad del segundo estado de la variable. Para las variables
        ``No/Sí`` es ``P(Sí)``; para ``Adecuado/Deficiente`` es
        ``P(Deficiente)``.
    """
    if variable not in ESTADOS_COMPLETO:
        raise ValueError(f"Variable desconocida: {variable!r}.")
    if PADRES_COMPLETO.get(variable):
        raise ValueError(f"{variable!r} no es una variable raíz.")

    estados = ESTADOS_COMPLETO[variable]
    if len(estados) != 2:
        raise ValueError(
            f"La variable {variable!r} debe ser binaria para este constructor."
        )

    p = _validar_probabilidad(variable, probabilidad_segundo_estado)
    return TabularCPD(
        variable=variable,
        variable_card=2,
        values=[[1.0 - p], [p]],
        state_names={variable: list(estados)},
    )


def _crear_cpd_noisy_or(
    variable: str,
    padres: tuple[str, ...],
    pesos: dict[str, float],
    leak: float,
) -> TabularCPD:
    """Genera una CPT binaria completa mediante el modelo Noisy-OR.

    El segundo estado de cada padre se interpreta como estado de riesgo. Para
    cada configuración de padres se calcula:

        P(hijo=Alto|padres) = 1 - (1 - leak) * prod(1 - peso_i)

    donde el producto incluye solo los padres que están en su estado de
    riesgo. El estado complementario se obtiene como ``1 - p``.
    """
    if variable not in ESTADOS_COMPLETO:
        raise ValueError(f"Variable desconocida: {variable!r}.")
    if tuple(padres) != tuple(PADRES_COMPLETO.get(variable, ())):
        raise ValueError(
            f"Los padres de {variable!r} no coinciden con el DAG. "
            f"Esperados: {PADRES_COMPLETO.get(variable)}; recibidos: {padres}."
        )
    if set(pesos) != set(padres):
        raise ValueError(
            f"Los pesos de {variable!r} deben cubrir exactamente sus padres."
        )

    estados_hijo = ESTADOS_COMPLETO[variable]
    if len(estados_hijo) != 2:
        raise ValueError(
            f"La variable {variable!r} debe ser binaria para Noisy-OR."
        )

    leak = _validar_probabilidad(f"leak de {variable}", leak)
    pesos_validados = {
        padre: _validar_probabilidad(f"peso {padre}->{variable}", peso)
        for padre, peso in pesos.items()
    }

    estados_padres = [ESTADOS_COMPLETO[padre] for padre in padres]
    columnas: list[float] = []
    for combinacion in product(*estados_padres):
        producto = 1.0
        for estado, padre in zip(combinacion, padres):
            if estado == ESTADOS_COMPLETO[padre][-1]:
                producto *= 1.0 - pesos_validados[padre]
        columnas.append(1.0 - (1.0 - leak) * producto)

    state_names = {variable: list(estados_hijo)}
    state_names.update(
        {padre: list(ESTADOS_COMPLETO[padre]) for padre in padres}
    )

    return TabularCPD(
        variable=variable,
        variable_card=2,
        values=[
            [1.0 - probabilidad for probabilidad in columnas],
            columnas,
        ],
        evidence=list(padres),
        evidence_card=[len(estados) for estados in estados_padres],
        state_names=state_names,
    )


def crear_cpd_noisy_or(
    variable: str,
    padres: tuple[str, ...],
    pesos: dict[str, float],
    leak: float,
) -> TabularCPD:
    """Versión pública del constructor Noisy-OR para pruebas y reutilización."""
    return _crear_cpd_noisy_or(variable, padres, pesos, leak)


def crear_cpds_completo() -> list[TabularCPD]:
    """Devuelve las 13 CPD del modelo completo, en orden topológico."""
    return [
        crear_cpd_raiz(ALCOHOL, PRIORS[ALCOHOL]),
        crear_cpd_raiz(FATIGA, PRIORS[FATIGA]),
        crear_cpd_raiz(DISTRACCION, PRIORS[DISTRACCION]),
        crear_cpd_raiz(VELOCIDAD_EXCESIVA, PRIORS[VELOCIDAD_EXCESIVA]),
        crear_cpd_raiz(LLUVIA, PRIORS[LLUVIA]),
        crear_cpd_raiz(NIEBLA, PRIORS[NIEBLA]),
        crear_cpd_raiz(ESTADO_CARRETERA, PRIORS[ESTADO_CARRETERA]),
        crear_cpd_raiz(FRENOS, PRIORS[FRENOS]),
        crear_cpd_raiz(NEUMATICOS, PRIORS[NEUMATICOS]),
        _crear_cpd_noisy_or(
            RIESGO_HUMANO,
            PADRES_COMPLETO[RIESGO_HUMANO],
            PESOS_NOISY_OR[RIESGO_HUMANO],
            LEAKS[RIESGO_HUMANO],
        ),
        _crear_cpd_noisy_or(
            RIESGO_AMBIENTAL,
            PADRES_COMPLETO[RIESGO_AMBIENTAL],
            PESOS_NOISY_OR[RIESGO_AMBIENTAL],
            LEAKS[RIESGO_AMBIENTAL],
        ),
        _crear_cpd_noisy_or(
            RIESGO_MECANICO,
            PADRES_COMPLETO[RIESGO_MECANICO],
            PESOS_NOISY_OR[RIESGO_MECANICO],
            LEAKS[RIESGO_MECANICO],
        ),
        _crear_cpd_noisy_or(
            ACCIDENTE,
            PADRES_COMPLETO[ACCIDENTE],
            PESOS_NOISY_OR[ACCIDENTE],
            LEAKS[ACCIDENTE],
        ),
    ]
