"""Pruebas del repositorio SQLite del historial."""

import json
import sqlite3

import pytest

from src.bayesian import (
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    VERSION_MODELO_COMPLETO,
)
from src.database import (
    ErrorPersistencia,
    contar_evaluaciones,
    guardar_evaluacion,
    limpiar_historial,
    listar_evaluaciones,
    resumen_historial,
    ruta_historial,
)

EVIDENCIA = {"Lluvia": "Sí", "Estado_carretera": "Deficiente"}
RESULTADO = {"accidente": 0.70, "no_accidente": 0.30}
RIESGOS = {
    RIESGO_HUMANO: {"Bajo": 0.2, "Alto": 0.8},
    RIESGO_AMBIENTAL: {"Bajo": 0.4, "Alto": 0.6},
    RIESGO_MECANICO: {"Bajo": 0.3, "Alto": 0.7},
}


@pytest.fixture
def ruta_db(tmp_path):
    return tmp_path / "historial.db"


def test_historial_inicia_vacio(ruta_db):
    assert contar_evaluaciones(ruta_db) == 0
    assert listar_evaluaciones(ruta_db=ruta_db) == []


def test_guardar_y_listar_evaluacion(ruta_db):
    identificador = guardar_evaluacion(
        EVIDENCIA,
        RESULTADO,
        ruta_db=ruta_db,
        fecha="2026-01-01T10:00:00",
    )

    registros = listar_evaluaciones(ruta_db=ruta_db)

    assert identificador == 1
    assert len(registros) == 1
    registro = registros[0]
    assert registro["id"] == identificador
    assert registro["fecha"] == "2026-01-01T10:00:00"
    assert registro["evidencia"] == EVIDENCIA
    assert registro["probabilidad_accidente"] == pytest.approx(0.70)
    assert registro["probabilidad_no_accidente"] == pytest.approx(0.30)
    assert registro["modelo_version"] == "prototipo"
    assert registro["riesgos"] is None


def test_guardar_y_listar_modelo_version_y_riesgos(ruta_db):
    guardar_evaluacion(
        EVIDENCIA,
        RESULTADO,
        ruta_db=ruta_db,
        fecha="2026-01-01T10:00:00",
        modelo_version=VERSION_MODELO_COMPLETO,
        riesgos=RIESGOS,
    )

    registro = listar_evaluaciones(ruta_db=ruta_db)[0]

    assert registro["modelo_version"] == VERSION_MODELO_COMPLETO
    assert registro["riesgos"] == RIESGOS


def _crear_base_antigua(ruta_db):
    conexion = sqlite3.connect(ruta_db)
    conexion.execute(
        """
        CREATE TABLE evaluaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            evidencia TEXT NOT NULL,
            probabilidad_accidente REAL NOT NULL,
            probabilidad_no_accidente REAL NOT NULL
        )
        """
    )
    conexion.executemany(
        """
        INSERT INTO evaluaciones (
            fecha,
            evidencia,
            probabilidad_accidente,
            probabilidad_no_accidente
        )
        VALUES (?, ?, ?, ?)
        """,
        [
            (
                "2026-01-01T10:00:00",
                json.dumps(
                    {"Lluvia": "No", "Estado_carretera": "Adecuado"}
                ),
                0.02,
                0.98,
            ),
            (
                "2026-01-02T10:00:00",
                json.dumps(
                    {"Lluvia": "Sí", "Estado_carretera": "Adecuado"}
                ),
                0.12,
                0.88,
            ),
            (
                "2026-01-03T10:00:00",
                json.dumps(
                    {"Lluvia": "No", "Estado_carretera": "Deficiente"}
                ),
                0.30,
                0.70,
            ),
        ],
    )
    conexion.commit()
    conexion.close()


def test_migra_base_antigua_y_conserva_los_registros(ruta_db):
    _crear_base_antigua(ruta_db)

    registros = listar_evaluaciones(ruta_db=ruta_db)

    assert len(registros) == 3
    assert [registro["probabilidad_accidente"] for registro in registros] == [
        0.30,
        0.12,
        0.02,
    ]
    assert registros[0]["evidencia"] == {
        "Lluvia": "No",
        "Estado_carretera": "Deficiente",
    }
    assert all(
        registro["modelo_version"] == "prototipo"
        for registro in registros
    )
    assert all(registro["riesgos"] is None for registro in registros)

    conexion = sqlite3.connect(ruta_db)
    columnas = {
        fila[1]
        for fila in conexion.execute("PRAGMA table_info(evaluaciones)")
    }
    conexion.close()

    assert {"modelo_version", "riesgos"} <= columnas


def test_listar_ordena_de_mas_reciente_a_mas_antigua(ruta_db):
    guardar_evaluacion(
        EVIDENCIA,
        RESULTADO,
        ruta_db=ruta_db,
        fecha="2026-01-01T10:00:00",
    )
    guardar_evaluacion(
        {"Lluvia": "No", "Estado_carretera": "Adecuado"},
        {"accidente": 0.02, "no_accidente": 0.98},
        ruta_db=ruta_db,
        fecha="2026-01-02T10:00:00",
    )

    registros = listar_evaluaciones(ruta_db=ruta_db)

    assert [registro["fecha"] for registro in registros] == [
        "2026-01-02T10:00:00",
        "2026-01-01T10:00:00",
    ]


def test_listar_respeta_el_limite(ruta_db):
    for indice in range(3):
        guardar_evaluacion(
            EVIDENCIA,
            RESULTADO,
            ruta_db=ruta_db,
            fecha=f"2026-01-0{indice + 1}T10:00:00",
        )

    assert len(listar_evaluaciones(limite=2, ruta_db=ruta_db)) == 2


def test_resumen_calcula_total_promedio_y_maximo(ruta_db):
    guardar_evaluacion(
        EVIDENCIA,
        RESULTADO,
        ruta_db=ruta_db,
        fecha="2026-01-01T10:00:00",
    )
    guardar_evaluacion(
        {"Lluvia": "No", "Estado_carretera": "Adecuado"},
        {"accidente": 0.02, "no_accidente": 0.98},
        ruta_db=ruta_db,
        fecha="2026-01-02T10:00:00",
    )

    resumen = resumen_historial(ruta_db)

    assert resumen["total"] == 2
    assert resumen["promedio"] == pytest.approx(0.36)
    assert resumen["maximo"] == pytest.approx(0.70)


def test_resumen_vacio(ruta_db):
    assert resumen_historial(ruta_db) == {
        "total": 0,
        "promedio": 0.0,
        "maximo": 0.0,
    }


def test_limpiar_historial(ruta_db):
    for indice in range(2):
        guardar_evaluacion(
            EVIDENCIA,
            RESULTADO,
            ruta_db=ruta_db,
            fecha=f"2026-01-0{indice + 1}T10:00:00",
        )

    eliminadas = limpiar_historial(ruta_db)

    assert eliminadas == 2
    assert contar_evaluaciones(ruta_db) == 0


def test_crea_el_directorio_padre(tmp_path):
    ruta = tmp_path / "subcarpeta" / "historial.db"

    guardar_evaluacion(EVIDENCIA, RESULTADO, ruta_db=ruta)

    assert ruta.exists()
    assert contar_evaluaciones(ruta) == 1


def test_conserva_unicode_en_la_evidencia(ruta_db):
    guardar_evaluacion(EVIDENCIA, RESULTADO, ruta_db=ruta_db)

    registro = listar_evaluaciones(ruta_db=ruta_db)[0]

    assert registro["evidencia"]["Lluvia"] == "Sí"


def test_rechaza_evidencia_vacia(ruta_db):
    with pytest.raises(ValueError):
        guardar_evaluacion({}, RESULTADO, ruta_db=ruta_db)


def test_rechaza_resultado_incompleto(ruta_db):
    with pytest.raises(ValueError):
        guardar_evaluacion(EVIDENCIA, {"accidente": 0.70}, ruta_db=ruta_db)


def test_ruta_historial_respeta_la_variable_de_entorno(
    monkeypatch,
    tmp_path,
):
    destino = tmp_path / "personalizada.db"
    monkeypatch.setenv("HISTORIAL_DB", str(destino))

    assert ruta_historial() == destino

    guardar_evaluacion(EVIDENCIA, RESULTADO)

    assert destino.exists()


def test_envuelve_errores_de_sqlite(tmp_path):
    with pytest.raises(ErrorPersistencia):
        guardar_evaluacion(EVIDENCIA, RESULTADO, ruta_db=tmp_path)
