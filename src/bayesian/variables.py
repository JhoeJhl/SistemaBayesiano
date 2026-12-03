"""Definiciones de variables y estados del prototipo bayesiano.

Este módulo no depende de pgmpy. Centraliza los identificadores y estados
para que el modelo, las CPT, la inferencia y las pruebas usen la misma
fuente de verdad.

Prototipo de tres variables
---------------------------
El diseño completo del proyecto incluye el nodo intermedio
``Riesgo_ambiental`` (ver ``docs/03_diseno_modelo_bayesiano.md``). Para esta
prueba de concepto se omite ese nodo y se conectan directamente sus dos
causas observables con ``Accidente``:

    Lluvia           -> Accidente
    Estado_carretera -> Accidente

Se mantiene el supuesto de independencia marginal entre ``Lluvia`` y
``Estado_carretera``: en el modelo completo ambas son causas hermanas de
``Riesgo_ambiental`` y no existe una arista entre ellas.
"""

LLUVIA = "Lluvia"
ESTADO_CARRETERA = "Estado_carretera"
ACCIDENTE = "Accidente"

# Estados binarios del prototipo. El orden importa: define el orden de las
# filas y columnas de las CPT.
ESTADOS_LLUVIA = ("No", "Sí")
ESTADOS_ESTADO_CARRETERA = ("Adecuado", "Deficiente")
ESTADOS_ACCIDENTE = ("No", "Sí")

ESTADOS = {
    LLUVIA: ESTADOS_LLUVIA,
    ESTADO_CARRETERA: ESTADOS_ESTADO_CARRETERA,
    ACCIDENTE: ESTADOS_ACCIDENTE,
}

DEPENDENCIAS_PROTOTIPO = (
    (LLUVIA, ACCIDENTE),
    (ESTADO_CARRETERA, ACCIDENTE),
)
