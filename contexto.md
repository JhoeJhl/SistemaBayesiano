# Contexto del proyecto

**Sistema inteligente de evaluación probabilística y análisis de factores de riesgo de accidentes de tránsito en Bolivia mediante redes bayesianas.**

**Estado:** motor bayesiano completo de 13 nodos implementado y probado; el prototipo de 3 variables se conserva como referencia. La interfaz Streamlit (5 páginas), los servicios y la persistencia siguen operando con el prototipo hasta la etapa de integración visual. Hay 133 pruebas automatizadas.

**Entorno verificado:** Python 3.14.4 · pgmpy 1.1.2 · Streamlit 1.68.0 · Pandas 3.1.2 · NetworkX 3.7 · Plotly 7.2.0 · pytest 9.2.0.

---

## 1. Objetivo

Evaluar escenarios de riesgo de accidentes de tránsito mediante inferencia probabilística con una red bayesiana, mostrando la probabilidad de accidente y permitiendo comparar escenarios.

El diseño completo contempla **13 nodos**:

- 9 variables de entrada.
- 3 nodos intermedios (`Riesgo_humano`, `Riesgo_ambiental`, `Riesgo_mecanico`).
- 1 nodo final (`Accidente`).

El **motor completo de 13 nodos ya está implementado**. El **prototipo de 3 nodos** se conserva como referencia funcional y es el que todavía consumen los servicios y la interfaz.

---

## 2. Arquitectura implementada

```
SistemaBayesiano/
├── app.py                         # Punto de entrada y navegación Streamlit
├── components/
│   ├── layout.py                  # Estilos, encabezados, sidebar
│   ├── forms.py                   # Formularios de evaluación y comparación
│   ├── charts.py                  # Gráficos Plotly
│   └── network_view.py            # Red con NetworkX + Plotly
├── pages/
│   ├── 1_dashboard.py             # Implementada
│   ├── 2_red_bayesiana.py         # Implementada
│   ├── 3_evaluacion.py            # Implementada
│   ├── 4_simulador.py             # Implementada
│   └── 5_historial.py             # Implementada
├── src/
│   ├── bayesian/
│   │   ├── variables.py           # Nombres, estados y aristas
│   │   ├── assumptions.py         # Priors, pesos Noisy-OR y procedencia
│   │   ├── cpt.py                 # CPD del prototipo y del modelo completo
│   │   ├── model.py               # Construcción y validación
│   │   └── inference.py           # VariableElimination y consultas Q1-Q4
│   ├── services/
│   │   ├── risk_service.py        # Evaluación de un escenario
│   │   ├── simulation_service.py  # Comparación de dos escenarios
│   │   └── network_service.py     # Estructura y CPT para visualización
│   ├── database/
│   │   └── history_repository.py  # Persistencia SQLite del historial
│   └── utils/                     # Vacío
├── data/
│   └── historial.db               # Base local (ignorada por git)
├── tests/                         # 133 pruebas
├── docs/                          # Documentación académica
│   ├── 03_diseno_modelo_bayesiano.md
│   └── 07_probabilidades_modelo_completo.md
└── contexto.md                    # Este archivo
```

### Separación de capas

- **Lógica probabilística:** `src/bayesian/`.
- **Servicios:** `src/services/`; la interfaz consume únicamente esta capa.
- **Interfaz:** `pages/` y `components/`; no realiza cálculos probabilísticos.
- **Persistencia:** `src/database/`; la página de evaluación guarda y la de historial consulta.

---

## 3. Diseño del modelo

Documento: `docs/03_diseno_modelo_bayesiano.md` (versión 1.0).
Detalle de probabilidades: `docs/07_probabilidades_modelo_completo.md`.

### 3.1. Modelo completo implementado (13 nodos)

**Factor humano:** `Alcohol`, `Fatiga`, `Distraccion`, `Velocidad_excesiva`.

**Factor ambiental:** `Lluvia`, `Niebla`, `Estado_carretera`.

**Factor mecánico:** `Frenos`, `Neumaticos`.

**Intermedios:** `Riesgo_humano`, `Riesgo_ambiental`, `Riesgo_mecanico`.

**Final:** `Accidente`.

Con estados binarios, la red completa requiere **90 filas de CPT** y **45 parámetros libres**. Los nodos intermedios reducen la CPT de `Accidente` de 511 a 45 parámetros frente a un modelo directo de 9 variables.

El motor completo está implementado en `src/bayesian/`:

- `variables.py`: catálogo, estados y DAG de 13 nodos.
- `assumptions.py`: priors, pesos Noisy-OR, leaks y procedencia.
- `cpt.py`: CPT del prototipo y CPT completas.
- `model.py`: `construir_red_completa()` y `construir_red_prototipo()`.
- `inference.py`: Q1–Q4, validación por modelo y evidencia parcial.

Las CPT del modelo completo usan Noisy-OR con valores **ilustrativos**. Los servicios y la interfaz aún consumen el prototipo.

### 3.2. Prototipo implementado (3 nodos)

| Variable | Estados |
|---|---|
| `Lluvia` | `No`, `Sí` |
| `Estado_carretera` | `Adecuado`, `Deficiente` |
| `Accidente` | `No`, `Sí` |

DAG:

```
Lluvia           -> Accidente
Estado_carretera -> Accidente
```

El nodo intermedio `Riesgo_ambiental` se omitió en el prototipo; ambas causas se conectan directamente al accidente manteniendo su independencia marginal.

### 3.3. CPT hipotéticas

**Importante:** todos los valores son ilustrativos, no provienen de estadísticas oficiales.

- `P(Lluvia = No) = 0.75`, `P(Lluvia = Sí) = 0.25`.
- `P(Estado_carretera = Adecuado) = 0.80`, `P(Deficiente) = 0.20`.
- `P(Accidente = Sí | Lluvia, Estado_carretera)`:
  - `No, Adecuado`: 0.02
  - `No, Deficiente`: 0.30
  - `Sí, Adecuado`: 0.12
  - `Sí, Deficiente`: 0.70

Resultados del motor:

- `P(Accidente = Sí)` = **11.6 %**.
- Escenario favorable (`Lluvia=No`, `Adecuado`) = **2.0 %**.
- Escenario adverso (`Lluvia=Sí`, `Deficiente`) = **70.0 %**.

### 3.4. Contraste con el documento RBAY

Se analizó el PDF «EJEMPLO PROYECTO RBAY». Se adoptaron su encuadre y su taxonomía, pero **no sus probabilidades**. Errores detectados y no heredados:

- Dirección causal invertida (`AT → FH/IM → factores`).
- Una fila de CPT no normalizada.
- Nodos intermedios usados como categorías, no como niveles de riesgo.
- `Edad` binaria sin definición operacional.
- Solapamiento fatiga/sueño.
- Probabilidades sin fuente ni validación.

### 3.5. Decisiones pendientes de aprobación

El documento de diseño deja pendientes **D1–D11**: esquema binario, nombres canónicos, aristas, necesidad y naturaleza de los intermedios, cardinalidad, método de elicitación, definición de accidente, alcance, severidad/exposición y contraste del documento de referencia. Antes de ampliar el modelo deben cerrarse.

---

## 4. Capa bayesiana

### `variables.py`
Fuente única de nombres, estados y aristas del prototipo.

### `cpt.py`
Construye las `TabularCPD` con valores hipotéticos documentados.

### `model.py`
`construir_red_prototipo()` crea un `DiscreteBayesianNetwork`, añade las CPD y ejecuta `check_model()`. Valida que cada CPD corresponda a sus padres y que las filas sumen 1.

### `inference.py`
- `validar_evidencia(evidencia)`: variables y estados válidos.
- `inferir_accidente(modelo, evidencia)`: distribución posterior de `Accidente`.
- `probabilidad_de_accidente(modelo, evidencia)`: `P(Accidente = Sí | evidencia)`.

Usa `VariableElimination` de pgmpy con evidencia por nombres de estado.

---

## 5. Capa de servicios

### `risk_service.evaluar_riesgo(evidencia, modelo=None)`
Valida y consulta el motor. Devuelve:

```python
{
    "accidente": float,
    "no_accidente": float,
    "distribucion": {"No": float, "Sí": float},
}
```

### `simulation_service.comparar_escenarios(a, b, modelo=None)`
Construye una sola red y evalúa ambos escenarios. Devuelve:

```python
{
    "escenario_a": {...},
    "escenario_b": {...},
    "diferencia": P(A) - P(B),
    "diferencia_absoluta": float,
    "escenario_mas_riesgoso": "A" | "B" | "empate",
}
```

### `network_service.obtener_estructura_red(modelo=None)`
Extrae nodos, aristas y CPT en estructuras simples, sin inferencia:

```python
{
    "nodos": [{"id", "estados", "padres", "hijos", "tipo"}],
    "aristas": [{"origen", "destino"}],
    "cpds": {variable: {"padres", "estados", "filas"}},
}
```

### Persistencia del historial (`src/database/history_repository.py`)

Base SQLite en `data/historial.db` (configurable con `HISTORIAL_DB`). La tabla `evaluaciones` guarda:

| Columna | Contenido |
|---|---|
| `id` | Identificador autoincremental |
| `fecha` | Marca ISO 8601 |
| `evidencia` | JSON con las variables observadas |
| `probabilidad_accidente` | `P(Accidente = Sí)` |
| `probabilidad_no_accidente` | `P(Accidente = No)` |

Funciones expuestas:

- `guardar_evaluacion(evidencia, resultado)`.
- `listar_evaluaciones(limite=100)`.
- `contar_evaluaciones()`.
- `resumen_historial()`: total, promedio y máximo.
- `limpiar_historial()`.
- `ruta_historial()`.

La evidencia se almacena como JSON para no acoplar el esquema a las variables concretas del prototipo. Los errores de SQLite se convierten en `ErrorPersistencia`, que la interfaz muestra como advertencia sin perder el resultado del cálculo.

---

## 6. Interfaz Streamlit

### Navegación (`app.py`)

```
General      -> Dashboard
Evaluación   -> Evaluación de escenarios · Simulador y comparación
Análisis     -> Red bayesiana · Historial de evaluaciones
```

Usa `st.navigation` y `st.Page`, con estilos comunes en `components/layout.py`.

### Páginas implementadas

**Dashboard**
- Riesgo base, última evaluación con delta y total de evaluaciones de la sesión.
- Medidor y distribución Plotly.
- Evolución de las evaluaciones (desde la segunda).
- Tabla de las últimas 5 evaluaciones.
- Estado vacío con enlace a evaluación.

**Evaluación de escenarios**
- Formulario de evidencia (`Lluvia`, `Estado_carretera`).
- Medidor, métricas de accidente/no accidente, evidencia aplicada y distribución completa.
- Guarda la evaluación en SQLite y la añade al historial de la sesión.

**Simulador y comparación**
- Formulario único con Escenario A y B.
- Métricas: probabilidad de A, de B, diferencia en puntos porcentuales y escenario más riesgoso.
- Dos medidores, barras agrupadas y tabla de detalle.
- Conserva la última comparación en la sesión.

**Red bayesiana**
- KPIs de nodos, aristas y raíces.
- Grafo interactivo con NetworkX + Plotly, flechas, colores por tipo y hover.
- Selector de variable con su CPT formateada.
- Detalle de nodos en un expander.

**Historial de evaluaciones**
- Métricas de total registrado, riesgo promedio y riesgo máximo.
- Tabla con fecha, evidencia y probabilidades; barra de progreso para `P(accidente)`.
- Descarga del historial en CSV.
- Limpieza total con confirmación explícita y mensaje de resultado.
- Estado vacío con enlace a la página de evaluación.

### Estado de sesión y persistencia

- `historial_evaluaciones`: lista de evaluaciones de la sesión (máximo 50), usada por el dashboard.
- `ultima_evaluacion`: última evaluación realizada.
- `ultima_comparacion`: última comparación del simulador.
- `data/historial.db`: historial persistente consultado por la página de historial.

El dashboard mantiene la vista de sesión; la página de historial muestra los registros guardados en SQLite, que sobreviven a la recarga.

---

## 7. Pruebas

**Total: 133 pruebas aprobadas.**

| Archivo | Pruebas | Cobertura |
|---|---:|---|
| `test_bayesian_prototype.py` | 17 | Estructura, CPD, validez, inferencia, evidencia inválida |
| `test_risk_service.py` | 12 | Prior, escenarios, validación, inyección de modelo |
| `test_simulation_service.py` | 9 | Comparación, signo, empate, errores |
| `test_network_service.py` | 10 | Nodos, aristas, tipos, CPT, sumas |
| `test_history_repository.py` | 13 | Guardado, orden, límite, resumen, limpieza, errores |
| `test_ui_app.py` | 16 | Navegación, dashboard, evaluación, simulador, red e historial |
| `test_bayesian_full_model.py` | 34 | 13 nodos, 12 aristas, DAG, CPT, Noisy-OR, procedencia |
| `test_inference_queries.py` | 22 | Q1–Q4, evidencia parcial, validación, prototipo |

Comandos:

```bash
source .venv/bin/activate
python -m pytest -q
```

La interfaz también se verificó con `streamlit.testing.v1.AppTest` y con el servidor real en modo headless (`/_stcore/health` → `ok`, HTTP 200).

---

## 8. Cómo ejecutar

Desde la raíz del proyecto:

```bash
source .venv/bin/activate
streamlit run app.py
```

Abrir `http://localhost:8501`.

Para pruebas:

```bash
python -m pytest -q
```

---

## 9. Decisiones técnicas relevantes

1. **pgmpy 1.1.2:** se usa `DiscreteBayesianNetwork`, `TabularCPD`, `VariableElimination` y `check_model()`.
2. **Sin lógica probabilística en la interfaz:** las páginas solo llaman a `src/services/`.
3. **Inyección de modelo:** los servicios aceptan `modelo=` para reutilizar la red y facilitar pruebas.
4. **Estados por nombre:** la evidencia usa cadenas (`"Sí"`, `"Deficiente"`), no índices.
5. **CPT hipotéticas etiquetadas:** el sistema advierte en la interfaz que no son datos oficiales.
6. **Historial en SQLite:** `data/historial.db`, configurable con `HISTORIAL_DB`; evidencia en JSON para facilitar la ampliación del modelo.
7. **Dashboard de sesión:** mantiene el resumen inmediato sin mezclarlo con la consulta persistente.
8. **Claves únicas en gráficos Plotly:** evitan colisiones cuando dos figuras son idénticas.
9. **Advertencia de pgmpy:** el `FutureWarning` de `pgmpy.estimators` es interno y no afecta el funcionamiento.
10. **Noisy-OR ilustrativo:** las CPT del modelo completo se generan desde priors, pesos y leaks documentados; no son valores oficiales.
11. **Prototipo preservado:** `construir_red_prototipo()` y sus 77 pruebas siguen disponibles como referencia.

---

## 10. Limitaciones actuales

- El motor completo de 13 nodos existe, pero los servicios y la interfaz aún usan el prototipo de 3 variables.
- Las probabilidades son hipotéticas; no hay datos oficiales ni validación estadística.
- El historial es local y de un solo usuario; no hay autenticación ni multiusuario.
- La evidencia histórica corresponde solo a las variables del prototipo.
- No hay análisis de sensibilidad ni escenarios contrafactuales.
- Las decisiones D1–D11 se aplicaron de forma ilustrativa; la elicitación formal sigue pendiente.

---

## 11. Próximos pasos

1. Integrar los servicios al modelo completo de 13 nodos.
2. Adaptar evaluación, simulador, red bayesiana, dashboard e historial a las nuevas variables.
3. Versionar el historial para distinguir evaluaciones del prototipo y del modelo completo.
4. Reemplazar los supuestos ilustrativos por datos oficiales o elicitación experta.
5. Añadir análisis de sensibilidad y validación de calibración.
6. Actualizar la documentación académica y el manual de usuario.

---

## 12. Archivos clave

| Archivo | Descripción |
|---|---|
| `AGENTS.md` | Reglas y contexto del proyecto. |
| `docs/03_diseno_modelo_bayesiano.md` | Diseño conceptual y matemático del modelo. |
| `docs/07_probabilidades_modelo_completo.md` | Probabilidades, supuestos y criterios del modelo completo. |
| `src/bayesian/variables.py` | Catálogo, estados y DAG del prototipo y del modelo completo. |
| `src/bayesian/assumptions.py` | Priors, pesos Noisy-OR y procedencia. |
| `src/bayesian/model.py` | Construcción de ambas redes. |
| `src/bayesian/inference.py` | Motor de inferencia y consultas Q1–Q4. |
| `src/services/risk_service.py` | Evaluación de escenarios. |
| `src/services/simulation_service.py` | Comparación de escenarios. |
| `src/services/network_service.py` | Estructura para visualización. |
| `src/database/history_repository.py` | Persistencia SQLite del historial. |
| `app.py` | Navegación de la interfaz. |
| `pages/1_dashboard.py` | Dashboard. |
| `pages/2_red_bayesiana.py` | Red bayesiana. |
| `pages/3_evaluacion.py` | Evaluación y guardado. |
| `pages/4_simulador.py` | Simulador. |
| `pages/5_historial.py` | Historial persistente, CSV y limpieza. |
| `tests/` | 133 pruebas automatizadas. |
