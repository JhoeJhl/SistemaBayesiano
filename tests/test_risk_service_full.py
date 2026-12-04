"""Pruebas del servicio de riesgo con el modelo completo de 13 nodos."""

import pytest

from src.bayesian import (
    ALCOHOL,
    ESTADO_CARRETERA,
    ESTADOS_RIESGO,
    FATIGA,
    FRENOS,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    construir_red_prototipo,
)
from src.bayesian.variables import (
    DISTRACCION,
    VELOCIDAD_EXCESIVA,
)
from src.services.risk_service import evaluar_riesgo_completo

EVIDENCIA_ADVERSA = {
    ALCOHOL: "Sí",
    FATIGA: "Sí",
    DISTRACCION: "Sí",
    VELOCIDAD_EXCESIVA: "Sí",
    LLUVIA: "Sí",
    NIEBLA: "Sí",
    ESTADO_CARRETERA: "Deficiente",
    FRENOS: "Deficiente",
    NEUMATICOS: "Deficiente",
}

EVIDENCIA_FAVORABLE = {
    ALCOHOL: "No",
    FATIGA: "No",
    DISTRACCION: "No",
    VELOCIDAD_EXCESIVA: "No",
    LLUVIA: "No",
    NIEBLA: "No",
    ESTADO_CARRETERA: "Adecuado",
    FRENOS: "Adecuado",
    NEUMATICOS: "Adecuado",
}


def test_prior_usa_el_modelo_completo():
    resultado = evaluar_riesgo_completo()
    assert resultado["accidente"] == pytest.approx(0.14597307680593907)
    assert resultado["no_accidente"] == pytest.approx(0.8540269231940609)


def test_evaluacion_con_las_nueve_variables():
    resultado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)
    assert resultado["accidente"] == pytest.approx(0.45723468631794434)
    assert resultado["no_accidente"] == pytest.approx(0.5427653136820557)


def test_escenario_favorable():
    resultado = evaluar_riesgo_completo(EVIDENCIA_FAVORABLE)
    assert resultado["accidente"] == pytest.approx(0.02771427790000002)
    assert resultado["no_accidente"] == pytest.approx(0.9722857221000001)


def test_evidencia_parcial():
    resultado = evaluar_riesgo_completo({ALCOHOL: "Sí"})
    assert resultado["accidente"] == pytest.approx(0.2519921244519647)
    assert resultado["evidencia"] == {ALCOHOL: "Sí"}


def test_resultado_incluye_distribucion_de_accidente():
    resultado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)
    assert set(resultado["distribucion"]) == {"No", "Sí"}
    assert sum(resultado["distribucion"].values()) == pytest.approx(1.0)


def test_resultado_incluye_los_tres_riesgos():
    resultado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)
    assert set(resultado["riesgos"]) == {
        RIESGO_HUMANO,
        RIESGO_AMBIENTAL,
        RIESGO_MECANICO,
    }
    for distribucion in resultado["riesgos"].values():
        assert set(distribucion) == set(ESTADOS_RIESGO)
        assert sum(distribucion.values()) == pytest.approx(1.0)


def test_riesgos_reflejan_la_evidencia():
    resultado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)
    assert resultado["riesgos"][RIESGO_HUMANO]["Alto"] == pytest.approx(0.77362)
    assert resultado["riesgos"][RIESGO_AMBIENTAL]["Alto"] == pytest.approx(0.5926)
    assert resultado["riesgos"][RIESGO_MECANICO]["Alto"] == pytest.approx(0.5884)


def test_devuelve_copia_de_la_evidencia():
    evidencia = {ALCOHOL: "Sí"}
    resultado = evaluar_riesgo_completo(evidencia)

    assert resultado["evidencia"] == evidencia
    assert resultado["evidencia"] is not evidencia


def test_no_modifica_la_evidencia_recibida():
    evidencia = dict(EVIDENCIA_ADVERSA)
    original = dict(evidencia)

    evaluar_riesgo_completo(evidencia)

    assert evidencia == original


def test_modelo_prototipo_inyectado_conserva_compatibilidad():
    resultado = evaluar_riesgo_completo(
        {LLUVIA: "Sí"},
        modelo=construir_red_prototipo(),
    )
    assert resultado["accidente"] == pytest.approx(0.236)
    assert resultado["riesgos"] == {}


def test_evidencia_con_variable_desconocida():
    with pytest.raises(ValueError, match="Variable desconocida"):
        evaluar_riesgo_completo({"Variable_inexistente": "Sí"})


def test_evidencia_con_estado_invalido():
    with pytest.raises(ValueError, match="Estado inválido"):
        evaluar_riesgo_completo({ALCOHOL: "Tal_vez"})


def test_evidencia_que_no_es_diccionario():
    with pytest.raises(ValueError, match="diccionario"):
        evaluar_riesgo_completo([(ALCOHOL, "Sí")])
