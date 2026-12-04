"""Pruebas estructurales y de CPT del modelo bayesiano completo de 13 nodos."""

import networkx as nx
import numpy as np
import pytest

from src.bayesian import (
    ACCIDENTE,
    ALCOHOL,
    DEPENDENCIAS_COMPLETO,
    DISTRACCION,
    ESTADO_CARRETERA,
    ESTADOS_COMPLETO,
    FATIGA,
    FRENOS,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
    NODOS_COMPLETO,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    VELOCIDAD_EXCESIVA,
    construir_red_completa,
    construir_red_prototipo,
)
from src.bayesian.assumptions import PROCEDENCIA_PROBABILIDADES
from src.bayesian.cpt import crear_cpd_noisy_or, crear_cpd_raiz
from src.bayesian.variables import PADRES_COMPLETO


@pytest.fixture
def modelo():
    return construir_red_completa()


# ---------------------------------------------------------------------------
# Estructura
# ---------------------------------------------------------------------------


def test_red_completa_tiene_trece_nodos(modelo):
    assert set(modelo.nodes()) == set(NODOS_COMPLETO)
    assert len(modelo.nodes()) == 13


def test_red_completa_tiene_doce_aristas(modelo):
    assert set(modelo.edges()) == set(DEPENDENCIAS_COMPLETO)
    assert len(modelo.edges()) == 12


def test_grafo_no_tiene_ciclos(modelo):
    grafo = nx.DiGraph()
    grafo.add_nodes_from(modelo.nodes())
    grafo.add_edges_from(modelo.edges())
    assert nx.is_directed_acyclic_graph(grafo)


def test_modelo_completo_es_valido(modelo):
    assert modelo.check_model() is True


def test_todas_las_cpds_son_validas(modelo):
    for cpd in modelo.get_cpds():
        assert cpd.is_valid_cpd()


def test_cardinalidad_binaria_de_los_trece_nodos(modelo):
    cardinalidad = modelo.get_cardinality()
    for nodo in NODOS_COMPLETO:
        assert cardinalidad[nodo] == 2


def test_estados_declarados_en_las_cpds(modelo):
    for nodo in NODOS_COMPLETO:
        assert tuple(modelo.get_cpds(nodo).state_names[nodo]) == tuple(
            ESTADOS_COMPLETO[nodo]
        )


def test_padres_de_cada_cpd_coinciden_con_el_dag(modelo):
    for nodo in NODOS_COMPLETO:
        cpd = modelo.get_cpds(nodo)
        assert tuple(cpd.variables[1:]) == tuple(PADRES_COMPLETO[nodo])


# ---------------------------------------------------------------------------
# Dimensiones y normalización de las CPT
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("nodo", "filas", "columnas"),
    [
        (ALCOHOL, 2, 1),
        (FATIGA, 2, 1),
        (DISTRACCION, 2, 1),
        (VELOCIDAD_EXCESIVA, 2, 1),
        (LLUVIA, 2, 1),
        (NIEBLA, 2, 1),
        (ESTADO_CARRETERA, 2, 1),
        (FRENOS, 2, 1),
        (NEUMATICOS, 2, 1),
        (RIESGO_HUMANO, 2, 16),
        (RIESGO_AMBIENTAL, 2, 8),
        (RIESGO_MECANICO, 2, 4),
        (ACCIDENTE, 2, 8),
    ],
)
def test_dimensiones_de_cpt(modelo, nodo, filas, columnas):
    valores = modelo.get_cpds(nodo).get_values()
    assert valores.shape == (filas, columnas)


def test_todas_las_columnas_de_cada_cpt_suman_uno(modelo):
    for cpd in modelo.get_cpds():
        sumas = cpd.get_values().sum(axis=0)
        assert sumas == pytest.approx(np.ones_like(sumas))


def test_total_de_parametros_libres_es_45(modelo):
    total = 0
    for cpd in modelo.get_cpds():
        configuraciones_padres = int(np.prod(cpd.cardinality[1:]))
        total += (cpd.variable_card - 1) * configuraciones_padres
    assert total == 45


def test_total_de_filas_cpt_es_90(modelo):
    total = sum(cpd.get_values().size for cpd in modelo.get_cpds())
    assert total == 90


# ---------------------------------------------------------------------------
# Supuestos y Noisy-OR
# ---------------------------------------------------------------------------


def test_procedencia_cubre_los_trece_nodos():
    assert set(PROCEDENCIA_PROBABILIDADES) == set(NODOS_COMPLETO)


def test_todas_las_probabilidades_estan_marcadas_como_ilustrativas():
    for procedencia in PROCEDENCIA_PROBABILIDADES.values():
        assert procedencia["tipo"] == "supuesto_ilustrativo"
        assert procedencia["fuente"]
        assert procedencia["justificacion"]


@pytest.mark.parametrize(
    "nodo",
    [RIESGO_HUMANO, RIESGO_AMBIENTAL, RIESGO_MECANICO, ACCIDENTE],
)
def test_noisy_or_es_monotono(modelo, nodo):
    valores = modelo.get_cpds(nodo).get_values()
    # La primera columna corresponde a todos los padres en su estado no
    # riesgoso; la última, a todos los padres en su estado de riesgo.
    assert valores[1, 0] < valores[1, -1]


def test_noisy_or_rechaza_pesos_incompletos():
    with pytest.raises(ValueError, match="pesos"):
        crear_cpd_noisy_or(
            RIESGO_HUMANO,
            PADRES_COMPLETO[RIESGO_HUMANO],
            {ALCOHOL: 0.4},
            0.02,
        )


def test_cpd_raiz_rechaza_probabilidad_fuera_de_rango():
    with pytest.raises(ValueError, match="entre 0 y 1"):
        crear_cpd_raiz(ALCOHOL, 1.5)


def test_cpd_raiz_rechaza_variable_con_padres():
    with pytest.raises(ValueError, match="no es una variable raíz"):
        crear_cpd_raiz(RIESGO_HUMANO, 0.2)


# ---------------------------------------------------------------------------
# Compatibilidad con el prototipo
# ---------------------------------------------------------------------------


def test_prototipo_sigue_siendo_valido():
    prototipo = construir_red_prototipo()
    assert set(prototipo.nodes()) == {"Lluvia", "Estado_carretera", "Accidente"}
    assert prototipo.check_model() is True
