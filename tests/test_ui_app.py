"""Pruebas de humo de la interfaz Streamlit con AppTest.

AppTest ejecuta la aplicación sin navegador y permite inspeccionar los
elementos renderizados. Se usa para verificar la navegación y el flujo
básico de la página de evaluación.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.bayesian import (
    ALCOHOL,
    ESTADO_CARRETERA,
    FATIGA,
    FRENOS,
    LLUVIA,
    NEUMATICOS,
    NIEBLA,
    RIESGO_AMBIENTAL,
    RIESGO_HUMANO,
    RIESGO_MECANICO,
    VERSION_MODELO_COMPLETO,
)
from src.bayesian.variables import DISTRACCION, VELOCIDAD_EXCESIVA
from src.services import (
    comparar_escenarios_completo,
    evaluar_riesgo_completo,
)

RUTA_APP = Path(__file__).resolve().parents[1] / "app.py"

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


def _seleccionar_evidencia(
    app: AppTest,
    evidencia: dict[str, str],
    prefijo: str = "eval",
) -> None:
    for variable, estado in evidencia.items():
        app.selectbox(key=f"{prefijo}_{variable.lower()}").select(estado)


def _metricas(app: AppTest) -> dict[str, str]:
    return {metrica.label: metrica.value for metrica in app.metric}


@pytest.fixture(autouse=True)
def _historial_aislado(monkeypatch, tmp_path):
    """Evita que las pruebas escriban en la base real del proyecto."""
    monkeypatch.setenv("HISTORIAL_DB", str(tmp_path / "historial.db"))


def _abrir_pagina(ruta: str) -> AppTest:
    app = AppTest.from_file(RUTA_APP, default_timeout=30).run()
    app.switch_page(ruta).run()
    return app


def test_app_carga_dashboard_por_defecto():
    app = AppTest.from_file(RUTA_APP, default_timeout=30).run()

    assert not app.exception
    assert app.title[0].value == "Dashboard"


def test_dashboard_muestra_el_riesgo_base():
    app = _abrir_pagina("pages/1_dashboard.py")

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert metricas["Riesgo base"] == "11.6%"
    assert metricas["Última evaluación"] == "—"
    assert str(metricas["Evaluaciones en la sesión"]) == "0"


def test_dashboard_refleja_la_ultima_evaluacion():
    app = _abrir_pagina("pages/3_evaluacion.py")

    _seleccionar_evidencia(app, EVIDENCIA_ADVERSA)
    app.button[0].click().run()

    app.switch_page("pages/1_dashboard.py").run()

    esperado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)["accidente"]
    assert not app.exception
    metricas = _metricas(app)
    assert metricas["Última evaluación"] == f"{esperado:.1%}"
    assert str(metricas["Evaluaciones en la sesión"]) == "1"
    assert len(app.dataframe) == 1


def test_dashboard_muestra_evolucion_con_dos_evaluaciones():
    app = _abrir_pagina("pages/3_evaluacion.py")

    _seleccionar_evidencia(app, EVIDENCIA_ADVERSA)
    app.button[0].click().run()

    _seleccionar_evidencia(app, EVIDENCIA_FAVORABLE)
    app.button[0].click().run()

    app.switch_page("pages/1_dashboard.py").run()

    assert not app.exception
    metricas = _metricas(app)
    assert str(metricas["Evaluaciones en la sesión"]) == "2"
    assert any("Evolución" in subheader.value for subheader in app.subheader)


def test_navegacion_a_evaluacion():
    app = _abrir_pagina("pages/3_evaluacion.py")

    assert not app.exception
    assert app.title[0].value == "Evaluación de escenarios"
    assert len(app.selectbox) == 9
    assert app.button[0].label == "Evaluar riesgo"


def test_evaluacion_adversa_muestra_el_resultado():
    app = _abrir_pagina("pages/3_evaluacion.py")

    _seleccionar_evidencia(app, EVIDENCIA_ADVERSA)
    app.button[0].click().run()

    esperado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)
    assert not app.exception
    assert 0.45 < esperado["accidente"] < 0.46
    metricas = _metricas(app)
    assert metricas["Accidente"] == f"{esperado['accidente']:.1%}"
    assert metricas["No accidente"] == f"{esperado['no_accidente']:.1%}"
    assert metricas["Riesgo humano alto"] == (
        f"{esperado['riesgos'][RIESGO_HUMANO]['Alto']:.1%}"
    )
    assert metricas["Riesgo ambiental alto"] == (
        f"{esperado['riesgos'][RIESGO_AMBIENTAL]['Alto']:.1%}"
    )
    assert metricas["Riesgo mecánico alto"] == (
        f"{esperado['riesgos'][RIESGO_MECANICO]['Alto']:.1%}"
    )


def test_evaluacion_favorable_muestra_el_resultado():
    app = _abrir_pagina("pages/3_evaluacion.py")

    _seleccionar_evidencia(app, EVIDENCIA_FAVORABLE)
    app.button[0].click().run()

    esperado = evaluar_riesgo_completo(EVIDENCIA_FAVORABLE)
    assert not app.exception
    assert 0.027 < esperado["accidente"] < 0.029
    metricas = _metricas(app)
    assert metricas["Accidente"] == f"{esperado['accidente']:.1%}"
    assert metricas["No accidente"] == f"{esperado['no_accidente']:.1%}"


def test_evaluacion_permite_variables_no_especificadas():
    app = _abrir_pagina("pages/3_evaluacion.py")

    app.selectbox(key="eval_alcohol").select("Sí")
    app.button[0].click().run()

    esperado = evaluar_riesgo_completo({ALCOHOL: "Sí"})
    assert not app.exception
    metricas = _metricas(app)
    assert metricas["Accidente"] == f"{esperado['accidente']:.1%}"
    assert any(
        "1 de 9 variables especificadas" in caption.value
        for caption in app.caption
    )


def test_limpiar_formulario_restablece_los_campos():
    app = _abrir_pagina("pages/3_evaluacion.py")

    _seleccionar_evidencia(app, EVIDENCIA_ADVERSA)
    app.button[0].click().run()

    boton_limpiar = next(
        boton
        for boton in app.button
        if boton.label == "Limpiar formulario"
    )
    boton_limpiar.click().run()

    assert not app.exception
    assert all(
        selectbox.value == "No especificado"
        for selectbox in app.selectbox
    )
    assert not any(metrica.label == "Accidente" for metrica in app.metric)


def test_simulador_compara_dos_escenarios():
    app = _abrir_pagina("pages/4_simulador.py")

    assert not app.exception
    assert app.title[0].value == "Simulador y comparación"
    assert len(app.selectbox) == 18

    _seleccionar_evidencia(app, EVIDENCIA_ADVERSA, prefijo="sim_a")
    _seleccionar_evidencia(app, EVIDENCIA_FAVORABLE, prefijo="sim_b")
    app.button[0].click().run()

    esperado = comparar_escenarios_completo(
        EVIDENCIA_ADVERSA,
        EVIDENCIA_FAVORABLE,
    )
    assert not app.exception
    metricas = _metricas(app)
    assert metricas["Accidente A"] == (
        f"{esperado['escenario_a']['accidente']:.1%}"
    )
    assert metricas["No accidente A"] == (
        f"{esperado['escenario_a']['no_accidente']:.1%}"
    )
    assert metricas["Accidente B"] == (
        f"{esperado['escenario_b']['accidente']:.1%}"
    )
    assert metricas["No accidente B"] == (
        f"{esperado['escenario_b']['no_accidente']:.1%}"
    )
    assert metricas["Diferencia absoluta"] == (
        f"{esperado['diferencia_absoluta'] * 100:.1f} pp"
    )
    assert metricas["Escenario más riesgoso"] == "Escenario A"
    assert len(app.dataframe) == 2


def test_simulador_permite_evidencia_parcial_y_muestra_cambios():
    app = _abrir_pagina("pages/4_simulador.py")

    app.selectbox(key="sim_a_alcohol").select("Sí")
    app.selectbox(key="sim_b_alcohol").select("No")
    app.button[0].click().run()

    esperado = comparar_escenarios_completo(
        {ALCOHOL: "Sí"},
        {ALCOHOL: "No"},
    )
    assert not app.exception
    metricas = _metricas(app)
    assert metricas["Accidente A"] == (
        f"{esperado['escenario_a']['accidente']:.1%}"
    )
    assert metricas["Accidente B"] == (
        f"{esperado['escenario_b']['accidente']:.1%}"
    )
    assert len(app.dataframe) == 2

    cambios = app.dataframe[0].value
    assert list(cambios["Variable"]) == ["Alcohol"]
    assert list(cambios["Escenario A"]) == ["Sí"]
    assert list(cambios["Escenario B"]) == ["No"]


def test_simulador_detecta_empate():
    app = _abrir_pagina("pages/4_simulador.py")

    app.button[0].click().run()

    assert not app.exception
    metricas = _metricas(app)
    assert metricas["Diferencia absoluta"] == "0.0 pp"
    assert metricas["Escenario más riesgoso"] == "Empate"
    assert any(
        "No demuestra causalidad" in caption.value
        for caption in app.caption
    )


def test_pagina_red_bayesiana_muestra_estructura():
    app = _abrir_pagina("pages/2_red_bayesiana.py")

    assert not app.exception
    assert app.title[0].value == "Red bayesiana"

    metricas = _metricas(app)
    assert str(metricas["Nodos"]) == "13"
    assert str(metricas["Aristas"]) == "12"
    assert str(metricas["Entrada"]) == "9"
    assert str(metricas["Intermedios"]) == "3"
    assert str(metricas["Resultado"]) == "1"

    assert len(app.selectbox) == 1
    assert app.selectbox[0].value == "Accidente"
    assert len(app.dataframe) >= 2


def test_pagina_red_bayesiana_muestra_estados_y_padres():
    app = _abrir_pagina("pages/2_red_bayesiana.py")

    filas = app.dataframe[0].value.to_dict("records")
    por_variable = {
        fila["Identificador"]: fila for fila in filas
    }

    assert len(filas) == 13
    assert por_variable["Alcohol"]["Estados"] == "No, Sí"
    assert por_variable["Riesgo_humano"]["Clasificación"] == "Intermedio"
    assert por_variable["Accidente"]["Clasificación"] == "Resultado"
    assert set(por_variable["Accidente"]["Padres"].split(", ")) == {
        "Riesgo humano",
        "Riesgo ambiental",
        "Riesgo mecánico",
    }


def test_pagina_red_bayesiana_permite_cambiar_de_variable():
    app = _abrir_pagina("pages/2_red_bayesiana.py")

    app.selectbox[0].select("Lluvia").run()

    assert not app.exception
    assert app.selectbox[0].value == "Lluvia"
    assert len(app.dataframe) >= 2


def test_historial_vacio_muestra_estado_inicial():
    app = _abrir_pagina("pages/5_historial.py")

    assert not app.exception
    assert app.title[0].value == "Historial de evaluaciones"

    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert str(metricas["Evaluaciones registradas"]) == "0"
    assert metricas["Riesgo promedio"] == "—"
    assert metricas["Riesgo máximo"] == "—"
    assert any(
        "Aún no hay evaluaciones guardadas" in info.value
        for info in app.info
    )


def test_evaluacion_se_persiste_en_el_historial():
    from src.database import contar_evaluaciones, listar_evaluaciones

    app = _abrir_pagina("pages/3_evaluacion.py")

    _seleccionar_evidencia(app, EVIDENCIA_ADVERSA)
    app.button[0].click().run()

    esperado = evaluar_riesgo_completo(EVIDENCIA_ADVERSA)
    assert not app.exception
    assert contar_evaluaciones() == 1

    registro = listar_evaluaciones()[0]
    assert registro["evidencia"] == EVIDENCIA_ADVERSA
    assert registro["probabilidad_accidente"] == pytest.approx(
        esperado["accidente"]
    )
    assert registro["modelo_version"] == VERSION_MODELO_COMPLETO
    assert set(registro["riesgos"]) == {
        RIESGO_HUMANO,
        RIESGO_AMBIENTAL,
        RIESGO_MECANICO,
    }


def test_historial_muestra_evaluaciones_guardadas():
    from src.database import guardar_evaluacion

    guardar_evaluacion(
        {"Lluvia": "Sí", "Estado_carretera": "Deficiente"},
        {"accidente": 0.70, "no_accidente": 0.30},
        fecha="2026-01-01T10:00:00",
    )

    app = _abrir_pagina("pages/5_historial.py")

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert str(metricas["Evaluaciones registradas"]) == "1"
    assert metricas["Riesgo promedio"] == "70.0%"
    assert metricas["Riesgo máximo"] == "70.0%"
    assert len(app.dataframe) == 1


def test_historial_exige_confirmacion_para_limpiar():
    from src.database import contar_evaluaciones, guardar_evaluacion

    guardar_evaluacion(
        {"Lluvia": "Sí", "Estado_carretera": "Deficiente"},
        {"accidente": 0.70, "no_accidente": 0.30},
    )

    app = _abrir_pagina("pages/5_historial.py")
    app.button[0].click().run()

    assert not app.exception
    assert contar_evaluaciones() == 1
    assert any(
        "Marca la casilla de confirmación" in warning.value
        for warning in app.warning
    )


def test_historial_permite_limpiar_registros():
    from src.database import contar_evaluaciones, guardar_evaluacion

    guardar_evaluacion(
        {"Lluvia": "Sí", "Estado_carretera": "Deficiente"},
        {"accidente": 0.70, "no_accidente": 0.30},
    )

    app = _abrir_pagina("pages/5_historial.py")
    app.checkbox[0].check()
    app.button[0].click().run()

    assert not app.exception
    assert contar_evaluaciones() == 0
    assert any(
        "Se eliminó 1 evaluación" in success.value
        for success in app.success
    )
    assert any(
        "Aún no hay evaluaciones guardadas" in info.value
        for info in app.info
    )
