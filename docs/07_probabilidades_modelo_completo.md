# Probabilidades y supuestos del modelo completo

**Proyecto:** Sistema inteligente de evaluación probabilística y análisis de factores de riesgo de accidentes de tránsito en Bolivia mediante redes bayesianas.

**Documento:** `docs/07_probabilidades_modelo_completo.md`

**Versión:** 1.0 — implementación ilustrativa.

**Estado:** motor de 13 nodos implementado y probado. La interfaz todavía consume el prototipo de 3 variables; su ampliación se realizará en una etapa posterior.

---

## 1. Advertencia de procedencia

Todos los valores de este documento son **hipotéticos e ilustrativos**. No son estadísticas oficiales de Bolivia, no provienen de literatura revisada y no han sido validados mediante un proceso formal de elicitación con expertos.

El objetivo de estos valores es:

1. Construir y validar el grafo de 13 nodos.
2. Comprobar que las CPT están completas y normalizadas.
3. Ejecutar consultas de inferencia con evidencia total o parcial.
4. Disponer de una base reemplazable cuando existan datos oficiales o juicio experto.

Cada nodo se etiqueta en código como `supuesto_ilustrativo` en `src/bayesian/assumptions.py`.

---

## 2. Variables y estados

| Grupo | Variable | Identificador | Estados |
|---|---|---|---|
| Humano | Alcohol | `Alcohol` | `No`, `Sí` |
| Humano | Fatiga | `Fatiga` | `No`, `Sí` |
| Humano | Distracción | `Distraccion` | `No`, `Sí` |
| Humano | Velocidad excesiva | `Velocidad_excesiva` | `No`, `Sí` |
| Ambiental/vial | Lluvia | `Lluvia` | `No`, `Sí` |
| Ambiental/vial | Niebla | `Niebla` | `No`, `Sí` |
| Ambiental/vial | Estado de carretera | `Estado_carretera` | `Adecuado`, `Deficiente` |
| Mecánico | Estado de frenos | `Frenos` | `Adecuado`, `Deficiente` |
| Mecánico | Estado de neumáticos | `Neumaticos` | `Adecuado`, `Deficiente` |
| Intermedio | Riesgo humano | `Riesgo_humano` | `Bajo`, `Alto` |
| Intermedio | Riesgo ambiental | `Riesgo_ambiental` | `Bajo`, `Alto` |
| Intermedio | Riesgo mecánico | `Riesgo_mecanico` | `Bajo`, `Alto` |
| Final | Accidente | `Accidente` | `No`, `Sí` |

Los identificadores no llevan tildes para mantener estabilidad en código, base de datos y pruebas. Las etiquetas de presentación están en `ETIQUETAS_VARIABLES`.

---

## 3. DAG implementado

```
Alcohol ─────────────┐
Fatiga ──────────────┤
Distraccion ─────────┼──> Riesgo_humano ─────┐
Velocidad_excesiva ──┘                       │
                                             │
Lluvia ──────────────┐                       │
Niebla ──────────────┼──> Riesgo_ambiental ──┼──> Accidente
Estado_carretera ────┘                       │
                                             │
Frenos ──────────────┐                       │
Neumaticos ──────────┴──> Riesgo_mecanico ───┘
```

- 13 nodos.
- 12 aristas.
- 9 variables raíz.
- 3 nodos intermedios latentes.
- 1 nodo final.
- Sin ciclos.

---

## 4. Método de asignación

### 4.1. Variables raíz

Cada variable raíz recibe una probabilidad base hipotética para su segundo estado:

- Variables `No/Sí`: `P(Sí)`.
- Variables `Adecuado/Deficiente`: `P(Deficiente)`.

El estado complementario se calcula como `1 - p`, de modo que cada CPT raíz suma 1.

| Variable | `P(Sí)` o `P(Deficiente)` |
|---|---:|
| `Alcohol` | 0.10 |
| `Fatiga` | 0.20 |
| `Distraccion` | 0.25 |
| `Velocidad_excesiva` | 0.30 |
| `Lluvia` | 0.25 |
| `Niebla` | 0.10 |
| `Estado_carretera` | 0.20 |
| `Frenos` | 0.15 |
| `Neumaticos` | 0.18 |

### 4.2. Nodos con padres: Noisy-OR

Para los nodos intermedios y `Accidente` se usa el modelo canónico Noisy-OR:

```
P(hijo = estado_de_riesgo | padres) =
    1 - (1 - leak) * producto(1 - peso_i)
```

donde:

- El producto incluye solo los padres que están en su segundo estado:
  - `Sí` para factores humanos/ambientales.
  - `Deficiente` para carretera, frenos y neumáticos.
  - `Alto` para los riesgos intermedios.
- `peso_i` es la influencia individual del padre.
- `leak` es la probabilidad de que el riesgo aparezca por causas no modeladas.

La CPT completa se materializa como `TabularCPD`; no se calcula en la interfaz.

| Nodo | Padre | Peso | Leak |
|---|---|---:|---:|
| `Riesgo_humano` | `Alcohol` | 0.45 | 0.02 |
| `Riesgo_humano` | `Fatiga` | 0.25 | 0.02 |
| `Riesgo_humano` | `Distraccion` | 0.20 | 0.02 |
| `Riesgo_humano` | `Velocidad_excesiva` | 0.30 | 0.02 |
| `Riesgo_ambiental` | `Lluvia` | 0.20 | 0.03 |
| `Riesgo_ambiental` | `Niebla` | 0.30 | 0.03 |
| `Riesgo_ambiental` | `Estado_carretera` | 0.25 | 0.03 |
| `Riesgo_mecanico` | `Frenos` | 0.40 | 0.02 |
| `Riesgo_mecanico` | `Neumaticos` | 0.30 | 0.02 |
| `Accidente` | `Riesgo_humano` | 0.35 | 0.01 |
| `Accidente` | `Riesgo_ambiental` | 0.20 | 0.01 |
| `Accidente` | `Riesgo_mecanico` | 0.25 | 0.01 |

### 4.3. Criterios de asignación

1. **Prior:** cada raíz recibe una prevalencia ilustrativa plausible para el contexto urbano/interurbano.
2. **Noisy-OR:** se usa para evitar 45 números arbitrarios sin estructura y para hacer explícita la contribución individual de cada factor.
3. **Normalización:** cada columna de cada CPT suma 1.
4. **Trazabilidad:** cada nodo tiene metadatos de tipo, método, fuente y justificación.
5. **Reemplazo:** si se obtienen datos oficiales o elicitación experta, se sustituyen únicamente los parámetros de `assumptions.py`.

---

## 5. Tamaño de las CPT

| Nodo | Padres | Configuraciones | Filas | Parámetros libres |
|---|---|---:|---:|---:|
| 9 raíces | 0 | 1 cada una | 2 cada una | 1 cada una |
| `Riesgo_humano` | 4 binarios | 16 | 32 | 16 |
| `Riesgo_ambiental` | 3 binarios | 8 | 16 | 8 |
| `Riesgo_mecanico` | 2 binarios | 4 | 8 | 4 |
| `Accidente` | 3 binarios | 8 | 16 | 8 |
| **Total** | | | **90** | **45** |

---

## 6. Resultados de referencia

Con los supuestos actuales:

- `P(Accidente = Sí)` prior: **0.14597307680593907**.
- Escenario adverso (todos los factores en riesgo): **0.45723468631794434**.
- Escenario favorable (todos los factores sin riesgo): **0.02771427790000002**.
- `P(Riesgo_humano = Alto)` prior: **0.2313687275**.
- `P(Riesgo_ambiental = Alto)` prior: **0.15083775**.
- `P(Riesgo_mecanico = Alto)` prior: **0.1285448**.

Estos valores son de regresión del motor y cambiarán si se sustituyen los supuestos.

---

## 7. Verificación automatizada

Archivos:

- `tests/test_bayesian_full_model.py`
- `tests/test_inference_queries.py`

Cobertura principal:

- 13 nodos y 12 aristas.
- Grafo acíclico.
- `check_model()` verdadero.
- Cardinalidad binaria.
- Estados declarados.
- Padres coincidentes con el DAG.
- Dimensiones de CPT: 90 filas y 45 parámetros libres.
- Normalización de cada columna.
- Procedencia de los 13 nodos.
- Monotonía de Noisy-OR.
- Q1/Q2: prior y evidencia total/parcial.
- Q3: distribución de los tres riesgos.
- Q4: efecto marginal de un factor.
- Compatibilidad del prototipo de 3 variables.

Comando:

```bash
.venv/bin/python -m pytest -q
```

Resultado esperado: **133 pruebas aprobadas** (77 del prototipo + 56 nuevas).

---

## 8. Aspectos pendientes

1. Sustituir los supuestos por datos oficiales o elicitación experta.
2. Documentar fuente, fecha y responsable de cada valor definitivo.
3. Añadir análisis de sensibilidad y ranking de factores.
4. Adaptar servicios e interfaz al modelo completo.
5. Versionar el historial para distinguir evaluaciones del prototipo y del modelo completo.
6. Validar la calibración del modelo con casos observados.
