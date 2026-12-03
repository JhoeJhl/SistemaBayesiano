"""Pruebas del servicio de comparación de escenarios."""

import pytest

from src.bayesian import ESTADO_CARRETERA, LLUVIA, construir_red_prototipo
from src.services.simulation_service import comparar_escenarios

FAVORABLE = {LLUVIA: "No", ESTADO_CARRETERA: "Adecuado"}
ADVERSO = {LLUVIA: "Sí", ESTADO_CARRETERA: "Deficiente"}


@pytest.fixture
def modelo():
    return construir_red_prototipo()


def test_compara_escenario_favorable_y_adverso():
    resultado = comparar_escenarios(FAVORABLE, ADVERSO)

    assert resultado["escenario_a"]["accidente"] == pytest.approx(0.02)
    assert resultado["escenario_b"]["accidente"] == pytest.approx(0.70)
    assert resultado["diferencia"] == pytest.approx(-0.68)
    assert resultado["diferencia_absoluta"] == pytest.approx(0.68)
    assert resultado["escenario_mas_riesgoso"] == "B"


def test_escenario_a_puede_ser_el_mas_riesgoso():
    resultado = comparar_escenarios(ADVERSO, FAVORABLE)

    assert resultado["diferencia"] == pytest.approx(0.68)
    assert resultado["escenario_mas_riesgoso"] == "A"


def test_escenarios_iguales_producen_empate():
    resultado = comparar_escenarios(ADVERSO, dict(ADVERSO))

    assert resultado["diferencia"] == pytest.approx(0.0)
    assert resultado["diferencia_absoluta"] == pytest.approx(0.0)
    assert resultado["escenario_mas_riesgoso"] == "empate"


def test_orden_invertido_cambia_el_signo():
    ida = comparar_escenarios(FAVORABLE, ADVERSO)
    vuelta = comparar_escenarios(ADVERSO, FAVORABLE)

    assert ida["diferencia"] == pytest.approx(-vuelta["diferencia"])
    assert ida["diferencia_absoluta"] == pytest.approx(
        vuelta["diferencia_absoluta"]
    )


def test_escenario_vacio_usa_el_prior():
    resultado = comparar_escenarios(None, {})

    assert resultado["escenario_a"]["accidente"] == pytest.approx(0.116)
    assert resultado["escenario_b"]["accidente"] == pytest.approx(0.116)
    assert resultado["escenario_mas_riesgoso"] == "empate"


def test_devuelve_los_dos_resultados_completos():
    resultado = comparar_escenarios(FAVORABLE, ADVERSO)

    for clave in ("escenario_a", "escenario_b"):
        assert "accidente" in resultado[clave]
        assert "no_accidente" in resultado[clave]
        assert "distribucion" in resultado[clave]

    assert resultado["escenario_a"]["accidente"] + resultado["escenario_a"][
        "no_accidente"
    ] == pytest.approx(1.0)


def test_acepta_modelo_inyectado(modelo):
    resultado = comparar_escenarios(FAVORABLE, ADVERSO, modelo=modelo)

    assert resultado["diferencia"] == pytest.approx(-0.68)


def test_escenario_invalido_lanza_error():
    with pytest.raises(ValueError, match="Variable desconocida"):
        comparar_escenarios(FAVORABLE, {"Variable_inexistente": "Sí"})


def test_estado_invalido_lanza_error():
    with pytest.raises(ValueError, match="Estado inválido"):
        comparar_escenarios({LLUVIA: "Tal_vez"}, ADVERSO)
