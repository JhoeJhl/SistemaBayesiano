"""Definiciones centrales de variables, estados y estructura del modelo.

Este módulo no depende de pgmpy. Centraliza los identificadores y estados
para que el prototipo, el modelo completo, las CPT, la inferencia, los
servicios y las pruebas usen la misma fuente de verdad.

Prototipo de tres variables
---------------------------
El prototipo se conserva como referencia funcional:

    Lluvia           -> Accidente
    Estado_carretera -> Accidente

Modelo completo
---------------
El diseño aprobado en ``docs/03_diseno_modelo_bayesiano.md`` define 13
nodos binarios organizados en tres dimensiones:

    Factores humanos -> Riesgo_humano     -> Accidente
    Factores ambientales/viales -> Riesgo_ambiental -> Accidente
    Factores mecánicos -> Riesgo_mecanico -> Accidente

Los identificadores no llevan tildes para que sean estables en código, BD y
pruebas. Las etiquetas para mostrar en la interfaz se centralizan en
``ETIQUETAS_VARIABLES``.
"""

# ---------------------------------------------------------------------------
# Prototipo de tres variables (se conserva por compatibilidad)
# ---------------------------------------------------------------------------

LLUVIA = "Lluvia"
ESTADO_CARRETERA = "Estado_carretera"
ACCIDENTE = "Accidente"

# Estados binarios. El orden importa: define el orden de las filas y
# columnas de las CPT. El segundo estado es el estado de riesgo/presencia.
ESTADOS_LLUVIA = ("No", "Sí")
ESTADOS_ESTADO_CARRETERA = ("Adecuado", "Deficiente")
ESTADOS_ACCIDENTE = ("No", "Sí")

ESTADOS_PROTOTIPO = {
    LLUVIA: ESTADOS_LLUVIA,
    ESTADO_CARRETERA: ESTADOS_ESTADO_CARRETERA,
    ACCIDENTE: ESTADOS_ACCIDENTE,
}

DEPENDENCIAS_PROTOTIPO = (
    (LLUVIA, ACCIDENTE),
    (ESTADO_CARRETERA, ACCIDENTE),
)

# Alias conservado para no romper imports existentes del prototipo.
ESTADOS = ESTADOS_PROTOTIPO

# Versiones del modelo para identificar los registros persistidos.
VERSION_MODELO_PROTOTIPO = "prototipo"
VERSION_MODELO_COMPLETO = "completo-1.0"

# ---------------------------------------------------------------------------
# Modelo completo de 13 nodos
# ---------------------------------------------------------------------------

# Factores humanos
ALCOHOL = "Alcohol"
FATIGA = "Fatiga"
DISTRACCION = "Distraccion"
VELOCIDAD_EXCESIVA = "Velocidad_excesiva"

# Factores ambientales y viales
NIEBLA = "Niebla"
# LLUVIA y ESTADO_CARRETERA ya están definidos arriba y se reutilizan.

# Factores mecánicos
FRENOS = "Frenos"
NEUMATICOS = "Neumaticos"

# Nodos intermedios
RIESGO_HUMANO = "Riesgo_humano"
RIESGO_AMBIENTAL = "Riesgo_ambiental"
RIESGO_MECANICO = "Riesgo_mecanico"

# Nodo final
# ACCIDENTE ya está definido arriba y se reutiliza.

ESTADOS_NO_SI = ("No", "Sí")
ESTADOS_RIESGO = ("Bajo", "Alto")

ESTADOS_ALCOHOL = ESTADOS_NO_SI
ESTADOS_FATIGA = ESTADOS_NO_SI
ESTADOS_DISTRACCION = ESTADOS_NO_SI
ESTADOS_VELOCIDAD_EXCESIVA = ESTADOS_NO_SI
ESTADOS_NIEBLA = ESTADOS_NO_SI
ESTADOS_FRENOS = ("Adecuado", "Deficiente")
ESTADOS_NEUMATICOS = ("Adecuado", "Deficiente")
ESTADOS_RIESGO_HUMANO = ESTADOS_RIESGO
ESTADOS_RIESGO_AMBIENTAL = ESTADOS_RIESGO
ESTADOS_RIESGO_MECANICO = ESTADOS_RIESGO

ESTADOS_COMPLETO = {
    ALCOHOL: ESTADOS_ALCOHOL,
    FATIGA: ESTADOS_FATIGA,
    DISTRACCION: ESTADOS_DISTRACCION,
    VELOCIDAD_EXCESIVA: ESTADOS_VELOCIDAD_EXCESIVA,
    LLUVIA: ESTADOS_LLUVIA,
    NIEBLA: ESTADOS_NIEBLA,
    ESTADO_CARRETERA: ESTADOS_ESTADO_CARRETERA,
    FRENOS: ESTADOS_FRENOS,
    NEUMATICOS: ESTADOS_NEUMATICOS,
    RIESGO_HUMANO: ESTADOS_RIESGO_HUMANO,
    RIESGO_AMBIENTAL: ESTADOS_RIESGO_AMBIENTAL,
    RIESGO_MECANICO: ESTADOS_RIESGO_MECANICO,
    ACCIDENTE: ESTADOS_ACCIDENTE,
}

DEPENDENCIAS_COMPLETO = (
    (ALCOHOL, RIESGO_HUMANO),
    (FATIGA, RIESGO_HUMANO),
    (DISTRACCION, RIESGO_HUMANO),
    (VELOCIDAD_EXCESIVA, RIESGO_HUMANO),
    (LLUVIA, RIESGO_AMBIENTAL),
    (NIEBLA, RIESGO_AMBIENTAL),
    (ESTADO_CARRETERA, RIESGO_AMBIENTAL),
    (FRENOS, RIESGO_MECANICO),
    (NEUMATICOS, RIESGO_MECANICO),
    (RIESGO_HUMANO, ACCIDENTE),
    (RIESGO_AMBIENTAL, ACCIDENTE),
    (RIESGO_MECANICO, ACCIDENTE),
)

NODOS_RAIZ = (
    ALCOHOL,
    FATIGA,
    DISTRACCION,
    VELOCIDAD_EXCESIVA,
    LLUVIA,
    NIEBLA,
    ESTADO_CARRETERA,
    FRENOS,
    NEUMATICOS,
)

NODOS_INTERMEDIOS = (
    RIESGO_HUMANO,
    RIESGO_AMBIENTAL,
    RIESGO_MECANICO,
)

NODO_FINAL = ACCIDENTE

NODOS_COMPLETO = NODOS_RAIZ + NODOS_INTERMEDIOS + (NODO_FINAL,)

# Padres canónicos del modelo completo. Se deriva del DAG para evitar
# duplicar la estructura en las CPT y en las pruebas.
PADRES_COMPLETO = {nodo: [] for nodo in NODOS_COMPLETO}
for _origen, _destino in DEPENDENCIAS_COMPLETO:
    PADRES_COMPLETO[_destino].append(_origen)
PADRES_COMPLETO = {
    nodo: tuple(padres) for nodo, padres in PADRES_COMPLETO.items()
}

GRUPOS_VARIABLES = {
    "humano": (
        ALCOHOL,
        FATIGA,
        DISTRACCION,
        VELOCIDAD_EXCESIVA,
    ),
    "ambiental": (
        LLUVIA,
        NIEBLA,
        ESTADO_CARRETERA,
    ),
    "mecanico": (
        FRENOS,
        NEUMATICOS,
    ),
}

ETIQUETAS_VARIABLES = {
    ALCOHOL: "Alcohol",
    FATIGA: "Fatiga",
    DISTRACCION: "Distracción",
    VELOCIDAD_EXCESIVA: "Velocidad excesiva",
    LLUVIA: "Lluvia",
    NIEBLA: "Niebla",
    ESTADO_CARRETERA: "Estado de carretera",
    FRENOS: "Estado de frenos",
    NEUMATICOS: "Estado de neumáticos",
    RIESGO_HUMANO: "Riesgo humano",
    RIESGO_AMBIENTAL: "Riesgo ambiental",
    RIESGO_MECANICO: "Riesgo mecánico",
    ACCIDENTE: "Accidente",
}
