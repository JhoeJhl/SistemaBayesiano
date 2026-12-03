"""Pruebas de humo de la interfaz Streamlit con AppTest.

AppTest ejecuta la aplicación sin navegador y permite inspeccionar los
elementos renderizados. Se usa para verificar la navegación y el flujo
básico de la página de evaluación.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

RUTA_APP = Path(__file__).resolve().parents[1] / "app.py"

PAGINAS_PENDIENTES = [
    ("pages/2_red_bayesiana.py", "Red bayesiana"),
    ("pages/4_simulador.py", "Simulador y comparación"),
    ("pages/5_historial.py", "Historial de evaluaciones"),
]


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


def test_paginas_pendientes_cargan_sin_error():
    for ruta, titulo in PAGINAS_PENDIENTES:
        app = _abrir_pagina(ruta)

        assert not app.exception
        assert app.title[0].value == titulo
        assert any(
            "etapa posterior" in info.value for info in app.info
        )
