"""Pruebas de inferencia y consultas principales del modelo completo."""

import pytest

from src.bayesian import (
    ACCIDENTE,
    ALCOHOL,
    ESTADOS_ACCIDENTE,
    ESTADOS_RIESGO,
    FATIGA,
    FRENOS,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    construir_red_completa,
    construir_red_prototipo,
    efecto_marginal,
    inferir_accidente,
    inferir_distribucion,
    inferir_riesgos,
    probabilidad_de_accidente,
    validar_evidencia,
)
from src.bayesian.variables import (
    DISTRACCION,
    ESTADO_CARRETERA,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
    VELOCIDAD_EXCESIVA,
)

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


@pytest.fixture
def modelo():
    return construir_red_completa()


# ---------------------------------------------------------------------------
# Q1/Q2: distribución de Accidente y evidencia parcial
# ---------------------------------------------------------------------------


def test_distribucion_prior_suma_uno(modelo):
    resultado = inferir_accidente(modelo)
    assert set(resultado) == set(ESTADOS_ACCIDENTE)
    assert sum(resultado.values()) == pytest.approx(1.0)


def test_probabilidad_prior_de_accidente(modelo):
    # Valor de regresión calculado con las CPT ilustrativas actuales.
    assert probabilidad_de_accidente(modelo) == pytest.approx(
        0.14597307680593907
    )


def test_evidencia_adversa_aumenta_el_riesgo(modelo):
    prior = probabilidad_de_accidente(modelo)
    adverso = probabilidad_de_accidente(modelo, EVIDENCIA_ADVERSA)
    assert adverso > prior
    assert adverso == pytest.approx(0.45723468631794434)


def test_evidencia_favorable_reduce_el_riesgo(modelo):
    prior = probabilidad_de_accidente(modelo)
    favorable = probabilidad_de_accidente(modelo, EVIDENCIA_FAVORABLE)
    assert favorable < prior
    assert favorable == pytest.approx(0.02771427790000002)


def test_evidencia_parcial_suma_uno(modelo):
    resultado = inferir_accidente(modelo, {ALCOHOL: "Sí"})
    assert sum(resultado.values()) == pytest.approx(1.0)
    assert set(resultado) == set(ESTADOS_ACCIDENTE)


def test_evidencia_parcial_cambia_la_probabilidad(modelo):
    prior = probabilidad_de_accidente(modelo)
    con_alcohol = probabilidad_de_accidente(modelo, {ALCOHOL: "Sí"})
    assert con_alcohol > prior


def test_evidencia_parcial_multiple(modelo):
    evidencia = {ALCOHOL: "Sí", LLUVIA: "Sí", FRENOS: "Deficiente"}
    resultado = inferir_accidente(modelo, evidencia)
    assert sum(resultado.values()) == pytest.approx(1.0)


# ---------------------------------------------------------------------------
# Q3: riesgos por dimensión
# ---------------------------------------------------------------------------


def test_inferir_riesgos_devuelve_los_tres_nodos(modelo):
    resultado = inferir_riesgos(modelo)
    assert set(resultado) == {
        RIESGO_HUMANO,
        RIESGO_AMBIENTAL,
        RIESGO_MECANICO,
    }


def test_cada_riesgo_suma_uno_y_usa_estados_correctos(modelo):
    for distribucion in inferir_riesgos(modelo).values():
        assert set(distribucion) == set(ESTADOS_RIESGO)
        assert sum(distribucion.values()) == pytest.approx(1.0)


def test_alcohol_aumenta_el_riesgo_humano(modelo):
    prior = inferir_riesgos(modelo)[RIESGO_HUMANO]["Alto"]
    con_alcohol = inferir_riesgos(modelo, {ALCOHOL: "Sí"})[
        RIESGO_HUMANO
    ]["Alto"]
    assert con_alcohol > prior


def test_lluvia_aumenta_el_riesgo_ambiental(modelo):
    prior = inferir_riesgos(modelo)[RIESGO_AMBIENTAL]["Alto"]
    con_lluvia = inferir_riesgos(modelo, {LLUVIA: "Sí"})[
        RIESGO_AMBIENTAL
    ]["Alto"]
    assert con_lluvia > prior


def test_frenos_deficientes_aumentan_el_riesgo_mecanico(modelo):
    prior = inferir_riesgos(modelo)[RIESGO_MECANICO]["Alto"]
    con_frenos = inferir_riesgos(modelo, {FRENOS: "Deficiente"})[
        RIESGO_MECANICO
    ]["Alto"]
    assert con_frenos > prior


# ---------------------------------------------------------------------------
# Q4: efecto marginal de un factor
# ---------------------------------------------------------------------------


def test_efecto_marginal_de_alcohol(modelo):
    resultado = efecto_marginal(modelo, ALCOHOL)
    assert set(resultado) == {"No", "Sí"}
    assert all(0.0 <= valor <= 1.0 for valor in resultado.values())
    assert resultado["Sí"] > resultado["No"]


def test_efecto_marginal_acepta_evidencia_base(modelo):
    resultado = efecto_marginal(
        modelo,
        LLUVIA,
        {ESTADO_CARRETERA: "Deficiente"},
    )
    assert set(resultado) == {"No", "Sí"}
    assert resultado["Sí"] > resultado["No"]


def test_efecto_marginal_rechaza_accidente(modelo):
    with pytest.raises(ValueError, match="distinta de Accidente"):
        efecto_marginal(modelo, ACCIDENTE)


# ---------------------------------------------------------------------------
# Validación y compatibilidad
# ---------------------------------------------------------------------------


def test_validar_evidencia_correcta(modelo):
    validar_evidencia({ALCOHOL: "Sí", LLUVIA: "No"}, modelo=modelo)


def test_evidencia_con_variable_desconocida(modelo):
    with pytest.raises(ValueError, match="Variable desconocida"):
        inferir_accidente(modelo, {"Variable_inexistente": "Sí"})


def test_evidencia_con_estado_invalido(modelo):
    with pytest.raises(ValueError, match="Estado inválido"):
        inferir_accidente(modelo, {ALCOHOL: "Tal_vez"})


def test_inferir_distribucion_de_variable_desconocida(modelo):
    with pytest.raises(ValueError, match="Variable desconocida"):
        inferir_distribucion(modelo, "No_existe")


def test_validacion_especifica_del_prototipo():
    prototipo = construir_red_prototipo()
    with pytest.raises(ValueError, match="Variable desconocida"):
        validar_evidencia({ALCOHOL: "Sí"}, modelo=prototipo)


def test_el_prototipo_conserva_su_resultado_prior():
    prototipo = construir_red_prototipo()
    assert probabilidad_de_accidente(prototipo) == pytest.approx(0.116)


def test_el_prototipo_conserva_su_evidencia_adversa():
    prototipo = construir_red_prototipo()
    evidencia = {
        LLUVIA: "Sí",
        ESTADO_CARRETERA: "Deficiente",
    }
    assert probabilidad_de_accidente(prototipo, evidencia) == pytest.approx(
        0.70
    )
