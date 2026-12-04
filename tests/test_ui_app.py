"""Pruebas de humo de la interfaz Streamlit con AppTest.

AppTest ejecuta la aplicación sin navegador y permite inspeccionar los
elementos renderizados. Se usa para verificar la navegación y el flujo
básico de la página de evaluación.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RUTA_APP = Path(__file__).resolve().parents[1] / "app.py"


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

    app.radio(key="eval_lluvia").set_value("Sí")
    app.radio(key="eval_estado_carretera").set_value("Deficiente")
    app.button[0].click().run()

    app.switch_page("pages/1_dashboard.py").run()

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert metricas["Última evaluación"] == "70.0%"
    assert str(metricas["Evaluaciones en la sesión"]) == "1"
    assert len(app.dataframe) == 1


def test_dashboard_muestra_evolucion_con_dos_evaluaciones():
    app = _abrir_pagina("pages/3_evaluacion.py")

    app.radio(key="eval_lluvia").set_value("Sí")
    app.radio(key="eval_estado_carretera").set_value("Deficiente")
    app.button[0].click().run()

    app.radio(key="eval_lluvia").set_value("No")
    app.radio(key="eval_estado_carretera").set_value("Adecuado")
    app.button[0].click().run()

    app.switch_page("pages/1_dashboard.py").run()

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert str(metricas["Evaluaciones en la sesión"]) == "2"
    assert any("Evolución" in subheader.value for subheader in app.subheader)


def test_navegacion_a_evaluacion():
    app = _abrir_pagina("pages/3_evaluacion.py")

    assert not app.exception
    assert app.title[0].value == "Evaluación de escenarios"
    assert len(app.radio) == 2
    assert app.button[0].label == "Evaluar riesgo"


def test_evaluacion_adversa_muestra_el_resultado():
    app = _abrir_pagina("pages/3_evaluacion.py")

    app.radio(key="eval_lluvia").set_value("Sí")
    app.radio(key="eval_estado_carretera").set_value("Deficiente")
    app.button[0].click().run()

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert metricas["Accidente"] == "70.0%"
    assert metricas["No accidente"] == "30.0%"


def test_evaluacion_favorable_muestra_el_resultado():
    app = _abrir_pagina("pages/3_evaluacion.py")

    app.radio(key="eval_lluvia").set_value("No")
    app.radio(key="eval_estado_carretera").set_value("Adecuado")
    app.button[0].click().run()

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert metricas["Accidente"] == "2.0%"
    assert metricas["No accidente"] == "98.0%"


def test_simulador_compara_dos_escenarios():
    app = _abrir_pagina("pages/4_simulador.py")

    assert not app.exception
    assert app.title[0].value == "Simulador y comparación"
    assert len(app.radio) == 4

    app.radio(key="sim_a_lluvia").set_value("Sí")
    app.radio(key="sim_a_estado_carretera").set_value("Deficiente")
    app.radio(key="sim_b_lluvia").set_value("No")
    app.radio(key="sim_b_estado_carretera").set_value("Adecuado")
    app.button[0].click().run()

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert metricas["Escenario A"] == "70.0%"
    assert metricas["Escenario B"] == "2.0%"
    assert metricas["Diferencia"] == "68.0 pp"
    assert metricas["Escenario más riesgoso"] == "Escenario A"
    assert len(app.dataframe) == 1


def test_simulador_detecta_empate():
    app = _abrir_pagina("pages/4_simulador.py")

    app.button[0].click().run()

    assert not app.exception
    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert metricas["Diferencia"] == "0.0 pp"
    assert metricas["Escenario más riesgoso"] == "Empate"


def test_pagina_red_bayesiana_muestra_estructura():
    app = _abrir_pagina("pages/2_red_bayesiana.py")

    assert not app.exception
    assert app.title[0].value == "Red bayesiana"

    metricas = {metrica.label: metrica.value for metrica in app.metric}
    assert str(metricas["Nodos"]) == "3"
    assert str(metricas["Aristas"]) == "2"
    assert str(metricas["Variables raíz"]) == "2"

    assert len(app.selectbox) == 1
    assert app.selectbox[0].value == "Accidente"
    assert len(app.dataframe) >= 1


def test_pagina_red_bayesiana_permite_cambiar_de_variable():
    app = _abrir_pagina("pages/2_red_bayesiana.py")

    app.selectbox[0].select("Lluvia").run()

    assert not app.exception
    assert app.selectbox[0].value == "Lluvia"
    assert len(app.dataframe) >= 1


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

    app.radio(key="eval_lluvia").set_value("Sí")
    app.radio(key="eval_estado_carretera").set_value("Deficiente")
    app.button[0].click().run()

    assert not app.exception
    assert contar_evaluaciones() == 1

    registro = listar_evaluaciones()[0]
    assert registro["evidencia"]["Lluvia"] == "Sí"
    assert registro["probabilidad_accidente"] == pytest.approx(0.70)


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
