"""Pruebas del servicio de estructura de la red bayesiana."""

import pytest

from src.bayesian import (
    ACCIDENTE,
    ESTADO_CARRETERA,
    ESTADOS_ACCIDENTE,
    ESTADOS_ESTADO_CARRETERA,
    ESTADOS_LLUVIA,
    LLUVIA,
    construir_red_prototipo,
)
from src.services.network_service import obtener_estructura_red


@pytest.fixture
def estructura():
    return obtener_estructura_red()


def test_estructura_tiene_los_tres_nodos(estructura):
    ids = {nodo["id"] for nodo in estructura["nodos"]}
    assert ids == {LLUVIA, ESTADO_CARRETERA, ACCIDENTE}


def test_estructura_tiene_las_dos_aristas(estructura):
    aristas = {
        (arista["origen"], arista["destino"])
        for arista in estructura["aristas"]
    }
    assert aristas == {
        (LLUVIA, ACCIDENTE),
        (ESTADO_CARRETERA, ACCIDENTE),
    }


def test_tipos_de_nodo(estructura):
    tipos = {nodo["id"]: nodo["tipo"] for nodo in estructura["nodos"]}
    assert tipos[LLUVIA] == "Raíz"
    assert tipos[ESTADO_CARRETERA] == "Raíz"
    assert tipos[ACCIDENTE] == "Final"


def test_estados_y_padres(estructura):
    nodos = {nodo["id"]: nodo for nodo in estructura["nodos"]}
    assert nodos[LLUVIA]["estados"] == list(ESTADOS_LLUVIA)
    assert nodos[ESTADO_CARRETERA]["estados"] == list(
        ESTADOS_ESTADO_CARRETERA
    )
    assert nodos[ACCIDENTE]["estados"] == list(ESTADOS_ACCIDENTE)
    assert nodos[ACCIDENTE]["padres"] == [LLUVIA, ESTADO_CARRETERA]


def test_cpd_raiz_tiene_una_fila_por_estado(estructura):
    cpd = estructura["cpds"][LLUVIA]

    assert cpd["padres"] == []
    assert len(cpd["filas"]) == len(ESTADOS_LLUVIA)
    assert {fila["Estado"] for fila in cpd["filas"]} == set(ESTADOS_LLUVIA)
    assert sum(
        fila["Probabilidad"] for fila in cpd["filas"]
    ) == pytest.approx(1.0)


def test_cpd_accidente_tiene_una_fila_por_combinacion(estructura):
    cpd = estructura["cpds"][ACCIDENTE]

    assert cpd["padres"] == [LLUVIA, ESTADO_CARRETERA]
    assert len(cpd["filas"]) == 4
    assert sum(
        valor
        for fila in cpd["filas"]
        for clave, valor in fila.items()
        if clave.startswith("P(")
    ) / len(cpd["filas"]) == pytest.approx(1.0)


def test_cada_fila_de_la_cpd_suma_uno(estructura):
    for fila in estructura["cpds"][ACCIDENTE]["filas"]:
        probabilidades = [
            valor
            for clave, valor in fila.items()
            if clave.startswith("P(")
        ]
        assert sum(probabilidades) == pytest.approx(1.0)


def test_columnas_de_la_cpd_de_accidente(estructura):
    fila = estructura["cpds"][ACCIDENTE]["filas"][0]

    assert LLUVIA in fila
    assert ESTADO_CARRETERA in fila
    assert f"P({ACCIDENTE}=No)" in fila
    assert f"P({ACCIDENTE}=Sí)" in fila


def test_valor_conocido_en_escenario_adverso(estructura):
    filas = estructura["cpds"][ACCIDENTE]["filas"]
    fila = next(
        fila
        for fila in filas
        if fila[LLUVIA] == "Sí"
        and fila[ESTADO_CARRETERA] == "Deficiente"
    )

    assert fila[f"P({ACCIDENTE}=Sí)"] == pytest.approx(0.70)


def test_acepta_modelo_inyectado():
    modelo = construir_red_prototipo()
    estructura = obtener_estructura_red(modelo=modelo)

    assert len(estructura["nodos"]) == 3
