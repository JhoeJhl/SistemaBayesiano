"""Pruebas del prototipo bayesiano de tres variables.

Los valores esperados se derivan de las CPD hipotéticas de ``cpt.py`` y no
representan datos reales.
"""

import pytest
from pgmpy.models import DiscreteBayesianNetwork

from src.bayesian.inference import (
    inferir_accidente,
    probabilidad_de_accidente,
    validar_evidencia,
)
from src.bayesian.model import construir_red_prototipo
from src.bayesian.variables import (
    ACCIDENTE,
    DEPENDENCIAS_PROTOTIPO,
    ESTADO_CARRETERA,
    ESTADOS_ACCIDENTE,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    LLUVIA,
)


@pytest.fixture
def modelo():
    """Red del prototipo recién construida."""
    return construir_red_prototipo()


# ---------------------------------------------------------------------------
# Estructura y validez del modelo
# ---------------------------------------------------------------------------


def test_red_es_instancia_de_discrete_bayesian_network(modelo):
    assert isinstance(modelo, DiscreteBayesianNetwork)


def test_red_tiene_los_tres_nodos_esperados(modelo):
    assert set(modelo.nodes()) == {LLUVIA, ESTADO_CARRETERA, ACCIDENTE}


def test_red_tiene_las_dependencias_aprobadas(modelo):
    assert set(modelo.edges()) == set(DEPENDENCIAS_PROTOTIPO)


def test_modelo_es_valido(modelo):
    assert modelo.check_model() is True


def test_todas_las_cpds_son_validas(modelo):
    for cpd in modelo.get_cpds():
        assert cpd.is_valid_cpd()


def test_cardinalidad_binaria_de_los_tres_nodos(modelo):
    cardinalidad = modelo.get_cardinality()
    assert cardinalidad[LLUVIA] == 2
    assert cardinalidad[ESTADO_CARRETERA] == 2
    assert cardinalidad[ACCIDENTE] == 2


def test_estados_declarados_en_las_cpds(modelo):
    assert modelo.get_cpds(LLUVIA).state_names[LLUVIA] == list(ESTADOS_LLUVIA)
    assert modelo.get_cpds(ESTADO_CARRETERA).state_names[ESTADO_CARRETERA] == list(
        ESTADOS_ESTADO_CARRETERA
    )
    assert modelo.get_cpds(ACCIDENTE).state_names[ACCIDENTE] == list(ESTADOS_ACCIDENTE)


# ---------------------------------------------------------------------------
# Inferencia
# ---------------------------------------------------------------------------


def test_distribucion_prior_suma_uno(modelo):
    resultado = inferir_accidente(modelo)
    assert set(resultado) == set(ESTADOS_ACCIDENTE)
    assert sum(resultado.values()) == pytest.approx(1.0)


def test_probabilidad_prior_de_accidente(modelo):
    # P(Accidente=Sí) =
    #   0.75 * (0.80*0.02 + 0.20*0.30) +
    #   0.25 * (0.80*0.12 + 0.20*0.70) = 0.116
    assert probabilidad_de_accidente(modelo) == pytest.approx(0.116)


def test_evidencia_adversa_aumenta_el_riesgo(modelo):
    # P(Accidente=Sí | Lluvia=Sí, Estado_carretera=Deficiente) = 0.70
    evidencia = {LLUVIA: "Sí", ESTADO_CARRETERA: "Deficiente"}
    assert probabilidad_de_accidente(modelo, evidencia) == pytest.approx(0.70)


def test_evidencia_favorable_reduce_el_riesgo(modelo):
    # P(Accidente=Sí | Lluvia=No, Estado_carretera=Adecuado) = 0.02
    evidencia = {LLUVIA: "No", ESTADO_CARRETERA: "Adecuado"}
    assert probabilidad_de_accidente(modelo, evidencia) == pytest.approx(0.02)


def test_evidencia_parcial(modelo):
    # P(Accidente=Sí | Lluvia=Sí) =
    #   0.80*0.12 + 0.20*0.70 = 0.236
    assert probabilidad_de_accidente(modelo, {LLUVIA: "Sí"}) == pytest.approx(0.236)


def test_posterior_entre_escenarios_extremos(modelo):
    favorable = probabilidad_de_accidente(
        modelo, {LLUVIA: "No", ESTADO_CARRETERA: "Adecuado"}
    )
    prior = probabilidad_de_accidente(modelo)
    adverso = probabilidad_de_accidente(
        modelo, {LLUVIA: "Sí", ESTADO_CARRETERA: "Deficiente"}
    )
    assert favorable < prior < adverso


def test_resultado_incluye_ambos_estados(modelo):
    resultado = inferir_accidente(modelo, {LLUVIA: "Sí"})
    assert resultado["No"] + resultado["Sí"] == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# Validación de evidencia
# ---------------------------------------------------------------------------


def test_validar_evidencia_correcta_no_lanza_error():
    validar_evidencia({LLUVIA: "Sí", ESTADO_CARRETERA: "Deficiente"})


def test_evidencia_con_variable_desconocida_lanza_error(modelo):
    with pytest.raises(ValueError, match="Variable desconocida"):
        inferir_accidente(modelo, {"Variable_inexistente": "Sí"})


def test_evidencia_con_estado_invalido_lanza_error(modelo):
    with pytest.raises(ValueError, match="Estado inválido"):
        inferir_accidente(modelo, {LLUVIA: "Tal_vez"})
