"""Pruebas del simulador con el modelo completo de 13 nodos."""

import pytest

from src.bayesian import (
    ALCOHOL,
    ESTADO_CARRETERA,
    FATIGA,
    FRENOS,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
)
from src.bayesian.variables import (
    DISTRACCION,
    VELOCIDAD_EXCESIVA,
)
from src.services.simulation_service import comparar_escenarios_completo

ADVERSO = {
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

FAVORABLE = {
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


def test_compara_escenarios_completos():
    resultado = comparar_escenarios_completo(ADVERSO, FAVORABLE)

    assert resultado["escenario_a"]["accidente"] == pytest.approx(
        0.45723468631794434
    )
    assert resultado["escenario_b"]["accidente"] == pytest.approx(
        0.02771427790000002
    )
    assert resultado["diferencia"] == pytest.approx(0.4295204084179443)
    assert resultado["diferencia_absoluta"] == pytest.approx(0.4295204084179443)
    assert resultado["escenario_mas_riesgoso"] == "A"


def test_identifica_las_nueve_variables_modificadas():
    resultado = comparar_escenarios_completo(ADVERSO, FAVORABLE)
    modificadas = resultado["variables_modificadas"]

    assert len(modificadas) == 9
    assert [fila["variable"] for fila in modificadas] == [
        ALCOHOL,
        FATIGA,
        DISTRACCION,
        VELOCIDAD_EXCESIVA,
        LLUVIA,
        NIEBLA,
        ESTADO_CARRETERA,
        FRENOS,
        NEUMATICOS,
    ]
    assert modificadas[0]["etiqueta"] == "Alcohol"
    assert modificadas[2]["etiqueta"] == "Distracción"
    assert modificadas[6]["etiqueta"] == "Estado de carretera"


def test_escenarios_iguales_no_tienen_variables_modificadas():
    resultado = comparar_escenarios_completo(ADVERSO, dict(ADVERSO))

    assert resultado["diferencia"] == pytest.approx(0.0)
    assert resultado["diferencia_absoluta"] == pytest.approx(0.0)
    assert resultado["escenario_mas_riesgoso"] == "empate"
    assert resultado["variables_modificadas"] == []


def test_orden_invertido_cambia_el_signo():
    ida = comparar_escenarios_completo(FAVORABLE, ADVERSO)
    vuelta = comparar_escenarios_completo(ADVERSO, FAVORABLE)

    assert ida["diferencia"] == pytest.approx(-vuelta["diferencia"])
    assert ida["diferencia_absoluta"] == pytest.approx(
        vuelta["diferencia_absoluta"]
    )
    assert ida["escenario_mas_riesgoso"] == "B"


def test_evidencia_parcial_identifica_solo_lo_modificado():
    resultado = comparar_escenarios_completo(
        {ALCOHOL: "Sí", LLUVIA: "No"},
        {ALCOHOL: "No", LLUVIA: "No"},
    )
    modificadas = resultado["variables_modificadas"]

    assert len(modificadas) == 1
    assert modificadas[0]["variable"] == ALCOHOL
    assert modificadas[0]["escenario_a"] == "Sí"
    assert modificadas[0]["escenario_b"] == "No"


def test_variable_presente_solo_en_un_escenario_se_marca_como_modificada():
    resultado = comparar_escenarios_completo(
        {ALCOHOL: "Sí"},
        {ALCOHOL: "Sí", LLUVIA: "Sí"},
    )
    modificadas = resultado["variables_modificadas"]

    assert len(modificadas) == 1
    assert modificadas[0]["variable"] == LLUVIA
    assert modificadas[0]["escenario_a"] is None
    assert modificadas[0]["escenario_b"] == "Sí"


def test_devuelve_resultados_completos_de_cada_escenario():
    resultado = comparar_escenarios_completo(ADVERSO, FAVORABLE)

    for clave in ("escenario_a", "escenario_b"):
        assert "accidente" in resultado[clave]
        assert "no_accidente" in resultado[clave]
        assert "distribucion" in resultado[clave]
        assert "riesgos" in resultado[clave]
        assert "evidencia" in resultado[clave]


def test_escenario_invalido_lanza_error():
    with pytest.raises(ValueError, match="Variable desconocida"):
        comparar_escenarios_completo(ADVERSO, {"Variable_inexistente": "Sí"})


def test_estado_invalido_lanza_error():
    with pytest.raises(ValueError, match="Estado inválido"):
        comparar_escenarios_completo({ALCOHOL: "Tal_vez"}, FAVORABLE)
