"""Persistencia SQLite del historial de evaluaciones.

La evidencia se guarda como JSON para desacoplar el esquema de las
variables concretas del prototipo. Al ampliar la red bayesiana, los
registros anteriores siguen siendo legibles.
"""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator

_RAIZ_PROYECTO = Path(__file__).resolve().parents[2]
_RUTA_POR_DEFECTO = _RAIZ_PROYECTO / "data" / "historial.db"
_VARIABLE_ENTORNO = "HISTORIAL_DB"
_VERSION_POR_DEFECTO = "prototipo"
_COLUMNAS_NUEVAS = {
    "modelo_version": "TEXT NOT NULL DEFAULT 'prototipo'",
    "riesgos": "TEXT",
}


class ErrorPersistencia(RuntimeError):
    """Error controlado al leer o escribir el historial."""


def ruta_historial() -> Path:
    """Devuelve la ruta configurada para la base del historial.

    Se puede personalizar con la variable de entorno ``HISTORIAL_DB``.
    Las pruebas la usan para aislar cada ejecución.
    """
    personalizada = os.environ.get(_VARIABLE_ENTORNO)
    return Path(personalizada) if personalizada else _RUTA_POR_DEFECTO


def _resolver_ruta(ruta_db: str | Path | None) -> Path:
    return Path(ruta_db) if ruta_db is not None else ruta_historial()


def _migrar_tabla(conexion: sqlite3.Connection) -> None:
    """Añade columnas nuevas sin alterar los registros existentes."""
    existentes = {
        fila[1]
        for fila in conexion.execute("PRAGMA table_info(evaluaciones)")
    }
    for columna, definicion in _COLUMNAS_NUEVAS.items():
        if columna not in existentes:
            conexion.execute(
                f"ALTER TABLE evaluaciones "
                f"ADD COLUMN {columna} {definicion}"
            )


def _crear_tabla(conexion: sqlite3.Connection) -> None:
    conexion.execute(
        """
        CREATE TABLE IF NOT EXISTS evaluaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            evidencia TEXT NOT NULL,
            probabilidad_accidente REAL NOT NULL,
            probabilidad_no_accidente REAL NOT NULL,
            modelo_version TEXT NOT NULL DEFAULT 'prototipo',
            riesgos TEXT
        )
        """
    )
    _migrar_tabla(conexion)
    conexion.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_evaluaciones_fecha
        ON evaluaciones (fecha DESC, id DESC)
        """
    )


@contextmanager
def _conexion(
    ruta_db: str | Path | None = None,
) -> Iterator[sqlite3.Connection]:
    ruta = _resolver_ruta(ruta_db)
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        conexion = sqlite3.connect(ruta)
    except (OSError, sqlite3.Error) as error:
        raise ErrorPersistencia(
            f"No se pudo abrir la base del historial: {error}"
        ) from error

    conexion.row_factory = sqlite3.Row
    try:
        _crear_tabla(conexion)
        yield conexion
        conexion.commit()
    except sqlite3.Error as error:
        conexion.rollback()
        raise ErrorPersistencia(
            f"No se pudo operar sobre el historial: {error}"
        ) from error
    finally:
        conexion.close()


def _fila_a_registro(fila: sqlite3.Row) -> dict:
    try:
        evidencia = json.loads(fila["evidencia"])
    except (TypeError, json.JSONDecodeError) as error:
        raise ErrorPersistencia(
            "El historial contiene una evidencia con formato inválido."
        ) from error

    riesgos = None
    if fila["riesgos"]:
        try:
            riesgos = json.loads(fila["riesgos"])
        except (TypeError, json.JSONDecodeError) as error:
            raise ErrorPersistencia(
                "El historial contiene riesgos con formato inválido."
            ) from error

    return {
        "id": int(fila["id"]),
        "fecha": fila["fecha"],
        "evidencia": evidencia,
        "probabilidad_accidente": float(fila["probabilidad_accidente"]),
        "probabilidad_no_accidente": float(
            fila["probabilidad_no_accidente"]
        ),
        "modelo_version": fila["modelo_version"],
        "riesgos": riesgos,
    }


def guardar_evaluacion(
    evidencia: dict[str, str],
    resultado: dict,
    ruta_db: str | Path | None = None,
    fecha: str | None = None,
    modelo_version: str = _VERSION_POR_DEFECTO,
    riesgos: dict | None = None,
) -> int:
    """Guarda una evaluación y devuelve su identificador."""
    if not evidencia:
        raise ValueError("La evidencia no puede estar vacía.")

    faltantes = [
        clave
        for clave in ("accidente", "no_accidente")
        if clave not in resultado
    ]
    if faltantes:
        raise ValueError(
            "El resultado debe incluir: " + ", ".join(faltantes)
        )

    marca = fecha or datetime.now().isoformat(timespec="seconds")
    evidencia_json = json.dumps(
        evidencia,
        ensure_ascii=False,
        sort_keys=True,
    )
    riesgos_json = (
        json.dumps(riesgos, ensure_ascii=False, sort_keys=True)
        if riesgos is not None
        else None
    )

    with _conexion(ruta_db) as conexion:
        cursor = conexion.execute(
            """
            INSERT INTO evaluaciones (
                fecha,
                evidencia,
                probabilidad_accidente,
                probabilidad_no_accidente,
                modelo_version,
                riesgos
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                marca,
                evidencia_json,
                float(resultado["accidente"]),
                float(resultado["no_accidente"]),
                modelo_version,
                riesgos_json,
            ),
        )
        identificador = int(cursor.lastrowid)

    return identificador


def listar_evaluaciones(
    limite: int = 100,
    ruta_db: str | Path | None = None,
) -> list[dict]:
    """Devuelve las evaluaciones más recientes, primero las nuevas."""
    if not isinstance(limite, int) or limite < 1:
        raise ValueError("El límite debe ser un entero positivo.")

    with _conexion(ruta_db) as conexion:
        filas = conexion.execute(
            """
            SELECT
                id,
                fecha,
                evidencia,
                probabilidad_accidente,
                probabilidad_no_accidente,
                modelo_version,
                riesgos
            FROM evaluaciones
            ORDER BY fecha DESC, id DESC
            LIMIT ?
            """,
            (limite,),
        ).fetchall()

    return [_fila_a_registro(fila) for fila in filas]


def contar_evaluaciones(
    ruta_db: str | Path | None = None,
) -> int:
    """Devuelve cuántas evaluaciones hay registradas."""
    with _conexion(ruta_db) as conexion:
        fila = conexion.execute(
            "SELECT COUNT(*) AS total FROM evaluaciones"
        ).fetchone()

    return int(fila["total"])


def resumen_historial(
    ruta_db: str | Path | None = None,
) -> dict:
    """Devuelve total, promedio y máximo del riesgo registrado."""
    with _conexion(ruta_db) as conexion:
        fila = conexion.execute(
            """
            SELECT
                COUNT(*) AS total,
                AVG(probabilidad_accidente) AS promedio,
                MAX(probabilidad_accidente) AS maximo
            FROM evaluaciones
            """
        ).fetchone()

    total = int(fila["total"])
    return {
        "total": total,
        "promedio": (
            float(fila["promedio"]) if total and fila["promedio"] else 0.0
        ),
        "maximo": float(fila["maximo"]) if total and fila["maximo"] else 0.0,
    }


def limpiar_historial(
    ruta_db: str | Path | None = None,
) -> int:
    """Elimina todas las evaluaciones y devuelve cuántas se borraron."""
    with _conexion(ruta_db) as conexion:
        cursor = conexion.execute("DELETE FROM evaluaciones")
        eliminadas = cursor.rowcount

    return int(eliminadas)
