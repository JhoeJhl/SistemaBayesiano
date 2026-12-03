"""Pruebas del servicio de evaluación de riesgo."""

import pytest

from src.bayesian import (
    ACCIDENTE,
    ESTADO_CARRETERA,
    ESTADOS_ACCIDENTE,
    LLUVIA,
    construir_red_prototipo,
)
from src.services.risk_service import evaluar_riesgo


@pytest.fixture
def modelo():
    return construir_red_prototipo()


def test_prior_devuelve_accidente_y_no_accidente():
    resultado = evaluar_riesgo()
    assert resultado["accidente"] == pytest.approx(0.116)
    assert resultado["no_accidente"] == pytest.approx(0.884)
    assert resultado["accidente"] + resultado["no_accidente"] == pytest.approx(1.0)


def test_escenario_adverso():
    resultado = evaluar_riesgo(
        {LLUVIA: "Sí", ESTADO_CARRETERA: "Deficiente"}
    )
    assert resultado["accidente"] == pytest.approx(0.70)
    assert resultado["no_accidente"] == pytest.approx(0.30)


def test_escenario_favorable():
    resultado = evaluar_riesgo(
        {LLUVIA: "No", ESTADO_CARRETERA: "Adecuado"}
    )
    assert resultado["accidente"] == pytest.approx(0.02)
    assert resultado["no_accidente"] == pytest.approx(0.98)


def test_escenario_parcial():
    resultado = evaluar_riesgo({LLUVIA: "Sí"})
    assert resultado["accidente"] == pytest.approx(0.236)
    assert resultado["no_accidente"] == pytest.approx(0.764)


def test_evidencia_vacia_equivale_al_prior():
    assert evaluar_riesgo({}) == evaluar_riesgo()


def test_resultado_incluye_distribucion_completa():
    resultado = evaluar_riesgo({LLUVIA: "Sí"})
    assert set(resultado["distribucion"]) == set(ESTADOS_ACCIDENTE)
    assert sum(resultado["distribucion"].values()) == pytest.approx(1.0)


def test_acepta_modelo_inyectado(modelo):
    resultado = evaluar_riesgo({LLUVIA: "Sí"}, modelo=modelo)
    assert resultado["accidente"] == pytest.approx(0.236)


def test_evidencia_con_variable_desconocida_lanza_error():
    with pytest.raises(ValueError, match="Variable desconocida"):
        evaluar_riesgo({"Variable_inexistente": "Sí"})


def test_evidencia_con_estado_invalido_lanza_error():
    with pytest.raises(ValueError, match="Estado inválido"):
        evaluar_riesgo({LLUVIA: "Tal_vez"})


def test_evidencia_que_no_es_diccionario_lanza_error():
    with pytest.raises(ValueError, match="diccionario"):
        evaluar_riesgo([(LLUVIA, "Sí")])


def test_no_modifica_la_evidencia_recibida():
    evidencia = {LLUVIA: "Sí", ESTADO_CARRETERA: "Deficiente"}
    original = dict(evidencia)

    evaluar_riesgo(evidencia)

    assert evidencia == original


def test_distribucion_coincide_con_el_motor(modelo):
    from src.bayesian import inferir_accidente

    evidencia = {LLUVIA: "Sí"}
    resultado = evaluar_riesgo(evidencia, modelo=modelo)
    esperado = inferir_accidente(modelo, evidencia)

    assert resultado["distribucion"] == pytest.approx(esperado)
    assert resultado["accidente"] == pytest.approx(
        esperado[ESTADOS_ACCIDENTE[1]]
    )
    assert resultado["no_accidente"] == pytest.approx(
        esperado[ESTADOS_ACCIDENTE[0]]
    )
