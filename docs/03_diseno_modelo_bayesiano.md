# Diseño del modelo bayesiano

**Proyecto:** Sistema inteligente de evaluación probabilística y análisis de factores de riesgo de accidentes de tránsito en Bolivia mediante redes bayesianas.

**Documento:** `docs/03_diseno_modelo_bayesiano.md`

**Estado:** diseño implementado como motor ilustrativo de 13 nodos. Las probabilidades siguen siendo supuestos no oficiales.

**Versión:** 1.0

> **Nota de trazabilidad.** El documento académico de referencia «EJEMPLO PROYECTO RBAY» fue incorporado al repositorio en formato PDF y analizado. Su estructura y sus tablas se contrastan en la sección 12. Sus probabilidades **no se copian ni se adoptan**: se detectaron errores de dirección causal, filas de CPT no normalizadas y valores sin fuente. El modelo de este documento se mantiene basado en `AGENTS.md` y en la lista de 13 nodos aprobada por el equipo.

---

## 1. Objetivo y alcance

Diseñar conceptual y matemáticamente una red bayesiana discreta que estime la probabilidad de ocurrencia de un accidente de tránsito a partir de factores humanos, ambientales/viales y mecánicos, y que permita:

1. Evaluar un escenario concreto mediante evidencia observada.
2. Interpretar el aporte de cada factor al riesgo.
3. Comparar escenarios.
4. Comunicar resultados de forma transparente, distinguiendo datos oficiales de supuestos.

**Fuera del alcance de la versión 1:**

- Severidad del accidente (lesiones, fallecimientos).
- Exposición (kilómetros recorridos, volumen de tráfico).
- Dinámica temporal o series de tiempo.
- Tipo de vehículo, experiencia del conductor, tipo de vía.
- Inferencia causal formal (intervenciones `do`) como funcionalidad principal.

Estas variables podrían incorporarse en versiones posteriores sin romper el diseño actual.

---

## 2. Fundamentos matemáticos

La red representa un conjunto de variables aleatorias discretas `X = {X1, …, X13}` mediante un grafo dirigido acíclico (DAG) y una distribución conjunta que factoriza como:

```
P(X1, …, X13) = ∏_{i=1}^{13} P(Xi | Pa(Xi))
```

donde `Pa(Xi)` es el conjunto de padres de `Xi` en el DAG. Cada factor `P(Xi | Pa(Xi))` se almacena en una **tabla de probabilidad condicional (CPT)**.

Consecuencias del diseño:

- **Independencia condicional:** cada variable es independiente de sus no descendientes dado sus padres.
- **Inferencia:** las consultas se resuelven con eliminación de variables u otro algoritmo exacto.
- **Tamaño:** el número de filas de una CPT es `|Xi| × ∏_{p∈Pa(Xi)} |p|`.
- **Parámetros libres:** como cada fila de probabilidades suma 1, los parámetros libres son `(|Xi| − 1) × ∏ |Pa(Xi)|`.

Notación de cardinalidad: `|X|` = número de estados de la variable `X`.

---

## 3. Definición técnica de variables y estados

### 3.1. Factor humano

| Variable | Definición técnica | Operacionalización (cómo se observa) | Estados propuestos | Tipo |
|---|---|---|---|---|
| `Alcohol` | Consumo de alcohol por parte del conductor por encima del límite legal o con afectación de la conducción. | Prueba de alcoholemia, parte policial, autorreporte. | `No`, `Sí` | Observable |
| `Fatiga` | Estado de somnolencia o disminución de la atención por conducción prolongada o descanso insuficiente. | Horas de conducción, autorreporte, signos en el parte. | `No`, `Sí` | Observable |
| `Distraccion` | Desvío de la atención del conductor hacia una tarea secundaria (teléfono, conversación, controles). | Parte policial, autorreporte, evidencia del siniestro. | `No`, `Sí` | Observable |
| `Velocidad_excesiva` | Velocidad superior al límite legal o inadecuada para las condiciones de la vía y el entorno. | Cinemática del siniestro, peritaje, límite de vía. | `No`, `Sí` | Observable |

### 3.2. Factor ambiental y vial

| Variable | Definición técnica | Operacionalización (cómo se observa) | Estados propuestos | Tipo |
|---|---|---|---|---|
| `Lluvia` | Presencia de precipitación pluvial durante el evento o en el tramo evaluado. | Registro meteorológico, parte policial, observación. | `No`, `Sí` | Observable |
| `Niebla` | Reducción de visibilidad por niebla o neblina. | Registro meteorológico, parte policial, observación. | `No`, `Sí` | Observable |
| `Estado_carretera` | Condición superficial y estructural de la calzada: pavimento, baches, señalización, calzada mojada o deteriorada. | Inspección vial, inventario de vías, parte policial. | `Adecuado`, `Deficiente` | Observable |

### 3.3. Factor mecánico

| Variable | Definición técnica | Operacionalización (cómo se observa) | Estados propuestos | Tipo |
|---|---|---|---|---|
| `Frenos` | Condición funcional del sistema de frenos del vehículo. | Revisión técnica, peritaje mecánico, parte policial. | `Adecuado`, `Deficiente` | Observable |
| `Neumaticos` | Condición de los neumáticos: banda de rodadura, presión y desgaste. | Revisión técnica, peritaje mecánico, inspección visual. | `Adecuado`, `Deficiente` | Observable |

### 3.4. Nodos intermedios

| Variable | Definición técnica | Estados propuestos | Tipo |
|---|---|---|---|
| `Riesgo_humano` | Nivel agregado de peligro atribuible al comportamiento y estado del conductor. | `Bajo`, `Alto` | Latente |
| `Riesgo_ambiental` | Nivel agregado de peligro atribuible a las condiciones ambientales y de la vía. | `Bajo`, `Alto` | Latente |
| `Riesgo_mecanico` | Nivel agregado de peligro atribuible al estado mecánico del vehículo. | `Bajo`, `Alto` | Latente |

### 3.5. Nodo final

| Variable | Definición técnica | Estados propuestos | Tipo |
|---|---|---|---|
| `Accidente` | Ocurrencia de un siniestro de tránsito en el escenario evaluado. | `No`, `Sí` | Observable / objetivo |

> **Decisión pendiente D1.** Se propone un esquema **binario** para las 13 variables en la versión 1. Alternativas multinivel (p. ej. `Bajo/Medio/Alto`) se analizan en la sección 7. Requiere aprobación.

> **Decisión pendiente D2.** Nombres canónicos en código: se propone `snake_case` sin tildes (`distraccion`, `velocidad_excesiva`, `estado_carretera`, `neumaticos`, `riesgo_humano`, `riesgo_ambiental`, `riesgo_mecanico`). Requiere aprobación para usarse como identificadores estables en modelo, BD y UI.

---

## 4. Grafo dirigido propuesto

### 4.1. Diagrama

```mermaid
graph TD
    Alcohol --> RH[Riesgo_humano]
    Fatiga --> RH
    Distraccion --> RH
    Velocidad_excesiva --> RH

    Lluvia --> RA[Riesgo_ambiental]
    Niebla --> RA
    Estado_carretera --> RA

    Frenos --> RM[Riesgo_mecanico]
    Neumaticos --> RM

    RH --> Acc[Accidente]
    RA --> Acc
    RM --> Acc
```

### 4.2. Lista de aristas (12)

1. `Alcohol → Riesgo_humano`
2. `Fatiga → Riesgo_humano`
3. `Distraccion → Riesgo_humano`
4. `Velocidad_excesiva → Riesgo_humano`
5. `Lluvia → Riesgo_ambiental`
6. `Niebla → Riesgo_ambiental`
7. `Estado_carretera → Riesgo_ambiental`
8. `Frenos → Riesgo_mecanico`
9. `Neumaticos → Riesgo_mecanico`
10. `Riesgo_humano → Accidente`
11. `Riesgo_ambiental → Accidente`
12. `Riesgo_mecanico → Accidente`

### 4.3. Propiedades del DAG

- **Acíclico** y con una única raíz de salida (`Accidente`).
- **Sin variables de confusión explícitas** en la versión 1.
- **Estructura jerárquica de tres niveles:** factores observables → riesgos latentes → accidente.

---

## 5. Justificación de cada dependencia

| Arista | Justificación conceptual | Supuesto que introduce |
|---|---|---|
| `Alcohol → Riesgo_humano` | El alcohol deteriora reflejos, percepción y juicio, incrementando el riesgo atribuible al conductor. | El efecto del alcohol queda mediado por el riesgo humano agregado. |
| `Fatiga → Riesgo_humano` | La somnolencia reduce tiempo de reacción y atención sostenida. | Ídem. |
| `Distraccion → Riesgo_humano` | Las tareas secundarias reducen la atención a la vía. | Ídem. |
| `Velocidad_excesiva → Riesgo_humano` | La velocidad inadecuada reduce el margen de reacción y aumenta la energía del impacto. | Se considera un factor de comportamiento del conductor. |
| `Lluvia → Riesgo_ambiental` | La lluvia reduce adherencia y visibilidad. | El efecto se agrega en el riesgo ambiental. |
| `Niebla → Riesgo_ambiental` | La niebla reduce la visibilidad y la distancia de detección. | Ídem. |
| `Estado_carretera → Riesgo_ambiental` | El deterioro o la calzada mojada reducen la seguridad de la vía. | La vía se agrupa con el entorno. |
| `Frenos → Riesgo_mecanico` | Un sistema de frenos deficiente aumenta la distancia de frenado. | El efecto mecánico se agrega por separado. |
| `Neumaticos → Riesgo_mecanico` | Neumáticos desgastados reducen adherencia y estabilidad. | Ídem. |
| `Riesgo_humano → Accidente` | Un mayor riesgo humano eleva la probabilidad de siniestro. | Los riesgos agregados son causas próximas del accidente. |
| `Riesgo_ambiental → Accidente` | Un entorno adverso eleva la probabilidad de siniestro. | Ídem. |
| `Riesgo_mecanico → Accidente` | Una condición mecánica deficiente eleva la probabilidad de siniestro. | Ídem. |

### 5.1. Supuestos de independencia condicional

1. Dado `Riesgo_humano`, los factores humanos son independientes de los ambientales y mecánicos. Esto **no** implica independencia marginal: un mismo siniestro puede involucrar varios factores.
2. Los factores de entrada no tienen aristas entre sí. Se asume que la correlación observada entre ellos (p. ej. lluvia y velocidad) no se modela en la versión 1.
3. Los riesgos latentes capturan la interacción agregada; no se modelan interacciones específicas entre pares de factores.
4. No hay aristas directas de los factores observables a `Accidente`; todo efecto pasa por los nodos intermedios.

> **Decisión pendiente D3.** Aprobar o rechazar los supuestos de independencia anteriores. Si el equipo considera que algún factor actúa directamente sobre el accidente, debe añadirse una arista y recalcular la CPT de `Accidente`.

---

## 6. Análisis: ¿son necesarios los nodos intermedios?

### 6.1. Comparación de estructuras

| Estructura | Nodos | Parámetros libres (binario) | Ventajas | Desventajas |
|---|---|---|---|---|
| **A. Jerárquica propuesta** (3 riesgos latentes) | 13 | 45 | Compacta, interpretable, permite reportar riesgo por dimensión, facilita elicitación por bloques. | Introduce supuestos de independencia y pérdida de interacciones. |
| **B. Directa** (9 factores → `Accidente`) | 10 | 511 | Menos supuestos de agregación; modela interacciones completas. | CPT de `Accidente` con 2⁹ = 512 configuraciones; elicitación inviable sin datos. |
| **C. Riesgo único** (un solo nodo `Riesgo`) | 11 | — | Máxima simplicidad. | Pierde la desagregación por dimensión; no permite comparar factores. |
| **D. Híbrida** (3 riesgos + aristas directas de factores dominantes) | 13+ | Intermedia | Mayor realismo si la evidencia lo justifica. | Requiere justificar cada arista extra y recalcular CPT. |

### 6.2. Conclusión

Los nodos intermedios **no son matemáticamente imprescindibles**, pero sí **metodológicamente recomendables** para este proyecto:

1. **Compresión de parámetros:** la estructura A reduce de 511 a 45 parámetros libres frente a la estructura B, lo que hace factible la elicitación con expertos cuando no hay datos.
2. **Modularidad:** permiten elicitar y validar el conocimiento por bloques (humano, ambiental, mecánico) y reportar riesgo por dimensión en la interfaz.
3. **Interpretabilidad:** facilitan explicar al usuario por qué un escenario es riesgoso.
4. **Trazabilidad académica:** la desagregación coincide con el marco conceptual del proyecto (tres factores).

**Costo:** los nodos intermedios imponen que todo efecto pase por una agregación latente. Esto es aceptable como **supuesto explícito** de la versión 1 y debe validarse con análisis de sensibilidad.

> **Decisión pendiente D4.** Confirmar la estructura A (tres riesgos latentes) como diseño oficial de la versión 1, o adoptar la estructura D si se identifican factores con efecto directo sobre `Accidente`.
>
> **Decisión pendiente D5.** Definir si los nodos intermedios son **latentes probabilísticos** (recomendado) o **deterministas** (índices calculados). Un nodo determinista no añade incertidumbre y sus CPT serían 0/1; un nodo latente sí modela incertidumbre no observada.

---

## 7. Cardinalidad y tamaño de las tablas CPT

### 7.1. Diseño binario propuesto (versión 1)

Sean `n_c` = número de configuraciones de los padres = `∏ |Pa(X)|`; filas de la CPT = `|X| × n_c`; parámetros libres = `(|X| − 1) × n_c`.

| Nodo | Padres | `n_c` | Estados del nodo | Filas CPT | Parámetros libres |
|---|---|---|---|---|---|
| `Alcohol` | — | 1 | 2 | 2 | 1 |
| `Fatiga` | — | 1 | 2 | 2 | 1 |
| `Distraccion` | — | 1 | 2 | 2 | 1 |
| `Velocidad_excesiva` | — | 1 | 2 | 2 | 1 |
| `Lluvia` | — | 1 | 2 | 2 | 1 |
| `Niebla` | — | 1 | 2 | 2 | 1 |
| `Estado_carretera` | — | 1 | 2 | 2 | 1 |
| `Frenos` | — | 1 | 2 | 2 | 1 |
| `Neumaticos` | — | 1 | 2 | 2 | 1 |
| `Riesgo_humano` | 4 binarios | 2⁴ = 16 | 2 | 32 | 16 |
| `Riesgo_ambiental` | 3 binarios | 2³ = 8 | 2 | 16 | 8 |
| `Riesgo_mecanico` | 2 binarios | 2² = 4 | 2 | 8 | 4 |
| `Accidente` | 3 binarios | 2³ = 8 | 2 | 16 | 8 |
| **Total** | | | | **90 filas** | **45 parámetros** |

**Interpretación:** la red completa requiere 90 filas de CPT, pero solo 45 valores independientes por la restricción de normalización. Es un tamaño manejable para elicitación manual y pruebas exhaustivas.

### 7.2. Alternativa multinivel (para evaluación)

Si las 9 variables de entrada usaran 3 estados y los nodos de riesgo/accidente siguieran binarios:

| Bloque | Cálculo | Filas CPT | Parámetros libres |
|---|---|---|---|
| 9 raíces (3 estados) | 9 × 3 | 27 | 18 |
| `Riesgo_humano` | 3⁴ × 2 | 162 | 81 |
| `Riesgo_ambiental` | 3³ × 2 | 54 | 27 |
| `Riesgo_mecanico` | 3² × 2 | 18 | 9 |
| `Accidente` | 2³ × 2 | 16 | 8 |
| **Total** | | **277** | **143** |

**Conclusión:** el esquema binario es el más adecuado para la versión 1 por su viabilidad de elicitación y verificación. El esquema multinivel triplica los parámetros y aumenta el riesgo de inconsistencias sin datos que lo respalden.

> **Decisión pendiente D6.** Aprobar el esquema binario de la versión 1 y registrar el multinivel como trabajo futuro.

---

## 8. Estrategia para establecer las probabilidades

No se asignarán probabilidades "oficiales" inventadas. Toda probabilidad se clasificará con una etiqueta de origen:

- `oficial`: publicada por una fuente institucional verificable.
- `literatura`: estimada a partir de estudios revisados.
- `experto`: elicitada de especialistas.
- `supuesto`: hipótesis de trabajo del equipo, explícitamente marcada.

### 8.1. Prioridades (`P(Xi)` de las raíces)

1. Buscar prevalencias en fuentes oficiales de Bolivia (ver sección 9).
2. Si no existen, elicitar con expertos en seguridad vial.
3. Si no es posible, usar un supuesto conservador y documentarlo.
4. Registrar en cada valor: fuente, fecha, tipo y justificación.

### 8.2. CPT de los nodos intermedios

Se proponen tres vías, en orden de preferencia:

1. **Datos:** estimación por máxima verosimilitud o Dirichlet bayesiano si se obtiene un conjunto de casos.
2. **Elicitación estructurada:** método Delphi o juicio experto calibrado, con 3–5 especialistas y agregación por mediana.
3. **Modelo canónico (Noisy-OR):** derivar la CPT completa a partir de pocos parámetros de influencia y un término de "fuga" (leak), reduciendo la carga de elicitación. Se documentará como supuesto de independencia causal.

Ejemplo conceptual de Noisy-OR para `Riesgo_humano` (binario):

```
P(Riesgo_humano = Alto | x1,…,x4) = 1 − (1 − q0) · ∏_{i=1}^{4} (1 − w_i)^{x_i}
```

donde `w_i` es la probabilidad de que el factor `i`, por sí solo, eleve el riesgo, y `q0` es la probabilidad base no atribuida a los factores modelados. La CPT completa se genera a partir de `w_i` y `q0`, que deben elicitarse y aprobarse.

> **Decisión pendiente D7.** Elegir el método principal de elicitación (datos, expertos o Noisy-OR) y aprobar los valores resultantes. Hasta entonces, la CPT no debe implementarse.

### 8.3. CPT de `Accidente`

- Si hay datos: estimar la tasa base y los efectos condicionales.
- Si no: elicitar `P(Accidente = Sí | RH, RA, RM)` con expertos, o derivar mediante Noisy-OR de los tres riesgos.
- La probabilidad base `P(Accidente = Sí)` debe contrastarse con la incidencia de siniestros en Bolivia si existe una fuente oficial; de lo contrario se marca como supuesto.

### 8.4. Validación y sensibilidad

1. **Consistencia:** cada fila de CPT debe sumar 1 (prueba automatizada).
2. **Sensibilidad univariada:** variar cada parámetro ±X % y medir el cambio en `P(Accidente = Sí)`.
3. **Importancia de factores:** comparar `P(Accidente | X_i = Sí)` vs. `P(Accidente | X_i = No)`.
4. **Análisis de escenarios extremos:** todos los factores desfavorables vs. todos favorables.
5. **Revisión por pares:** contraste con el documento de referencia y con literatura.

### 8.5. Gobernanza de datos

- Almacenar los parámetros en un archivo versionado (`data/cpt_assumptions.json` o similar) con metadatos.
- No sobrescribir valores aprobados sin registro de cambio.
- Separar claramente supuestos de datos oficiales en la interfaz y en la documentación.

---

## 9. Fuentes que debemos investigar

> Ninguna fuente se da por válida hasta verificar su acceso, fecha y definición de variables.

### 9.1. Fuentes nacionales (Bolivia)

- **Instituto Nacional de Estadística (INE):** anuarios estadísticos, hechos de tránsito, parque vehicular.
- **Policía Boliviana — Dirección Nacional de Tránsito:** partes policiales y estadísticas de siniestros.
- **Agencia Nacional de Seguridad Vial / Observatorio de Seguridad Vial** (si está operativo): indicadores y campañas.
- **Ministerio de Obras Públicas / Vías Bolivia:** estado de la red vial.
- **Gobiernos municipales** (La Paz, Santa Cruz, Cochabamba): datos locales de tránsito.
- **Normativa nacional de tránsito y seguridad vial:** límites de alcohol y velocidad.

### 9.2. Fuentes internacionales

- **OMS — Global Status Report on Road Safety:** comparabilidad internacional y factores de riesgo.
- **OPS/PAHO:** seguridad vial en la región.
- **Banco Mundial, BID, CAF:** estudios de seguridad vial en América Latina.
- **IRTAD / OECD:** metodologías de indicadores.
- **SciELO, Redalyc, Scopus, PubMed, Google Scholar:** artículos sobre redes bayesianas aplicadas a accidentes de tránsito.
- **Literatura metodológica:** elicitation de CPT, Noisy-OR, validación de redes bayesianas.

### 9.3. Criterios de aceptación de una fuente

1. Institución o publicación identificable.
2. Año y periodo de referencia explícitos.
3. Definición operacional de las variables compatible con este diseño.
4. Datos desagregados, si es posible, por factor humano, ambiental y mecánico.
5. Posibilidad de citar y auditar el dato.

---

## 10. Consultas probabilísticas del sistema

### 10.1. Consultas principales

| ID | Consulta | Fórmula / descripción | Uso en la interfaz |
|---|---|---|---|
| Q1 | Riesgo base | `P(Accidente = Sí)` | Dashboard / referencia |
| Q2 | Riesgo con evidencia | `P(Accidente = Sí | e)` | Evaluación de escenario |
| Q3 | Riesgo por dimensión | `P(Riesgo_humano = Alto | e)`, `P(Riesgo_ambiental = Alto | e)`, `P(Riesgo_mecanico = Alto | e)` | Explicación del resultado |
| Q4 | Efecto marginal de un factor | `P(Accidente = Sí | X_i = x)` para cada estado | Análisis de factores |
| Q5 | Explicación más probable | `argmax P(asignación | e)` sobre variables no observadas | Diagnóstico del escenario |
| Q6 | Comparación de escenarios | `ΔP = P(Accidente | e1) − P(Accidente | e2)` | Página de comparación |
| Q7 | Sensibilidad / ranking | Variación de `P(Accidente | e)` al perturbar cada parámetro | Validación y análisis |
| Q8 | Escenario contrafactual (opcional) | `P(Accidente | do(X_i = x))` | Trabajo futuro |

### 10.2. Semántica de la evidencia

- **Observación:** `P(Accidente | X = x)` — se condiciona sobre un valor observado.
- **Intervención:** `P(Accidente | do(X = x))` — se modifica el mecanismo; requiere tratar el nodo como intervenido y no como observado. La versión 1 implementará observaciones; las intervenciones se documentan como extensión.

### 10.3. Requisitos de implementación (referencia para etapas posteriores)

- Algoritmo exacto de inferencia (eliminación de variables) para 13 nodos binarios.
- Consultas por lotes para comparación de escenarios.
- Valores de probabilidad redondeados solo en presentación, no en cálculo.
- Manejo explícito de evidencia incompleta (no todos los nodos observados).

---

## 11. Limitaciones y supuestos del modelo

1. **Datos:** la ausencia de un conjunto de datos validado obliga a usar supuestos y juicio experto; el modelo no debe presentarse como predicción oficial.
2. **Agregación:** los nodos intermedios ocultan interacciones específicas entre factores.
3. **Discretización binaria:** pierde grados de severidad (p. ej. lluvia leve vs. intensa).
4. **Estaticidad:** no modela exposición ni evolución temporal.
5. **Confusión:** no se incluyen variables como experiencia, tipo de vía o vehículo, que pueden confundir las relaciones.
6. **Causalidad:** el DAG refleja supuestos causales cualitativos; la inferencia observacional no prueba causalidad.
7. **Generalización:** los resultados dependen del contexto boliviano y de la calidad de las fuentes.
8. **Documento de referencia:** el contraste con «EJEMPLO PROYECTO RBAY» se realizó (sección 12); sus errores detectados no se heredan a este diseño.

---

## 12. Contraste con el documento de referencia «EJEMPLO PROYECTO RBAY»

### 12.1. Identificación

- **Título:** «Red bayesiana para determinar la probabilidad de accidentes de tránsito en Bolivia».
- **Contexto:** Universidad Pública de El Alto, Carrera de Ingeniería de Sistemas, materia Ingeniería Artificial I.
- **Herramienta:** Elvira (no pgmpy).
- **Extensión:** 12 páginas.
- **Contenido relevante:** definición de variables, estados binarios, CPT, consultas y conclusiones.

El documento **sí aporta valor** como antecedente académico y como ejemplo del flujo de trabajo (variables → enlaces causales → estados → CPT → consultas). Sin embargo, su implementación probabilística contiene errores que **no deben replicarse**.

### 12.2. Estructura del modelo de referencia

El documento define **13 nodos**: 10 variables de entrada, 2 nodos intermedios y 1 nodo final.

| Bloque | Variables del documento | Cardinalidad |
|---|---|---|
| Factor humano (7) | Exceso de velocidad (EV), Influencia de alcohol (IA), Uso del celular (UC), Drogas (D), Fatiga por estrés (FPE/FE), Sueño (S), Edad (E) | Binaria |
| Influencia del medio (3) | Mal estado de las vías (MEV), Irrespeto a las señales de tránsito (IST), Falta de mantenimiento al vehículo (FMV) | Binaria |
| Intermedios (2) | Factor Humano (FH), Influencia del Medio (IM) | Binaria |
| Final (1) | Accidentes de tránsito (AT) | Binaria |

Aunque también suma 13 nodos, su composición **no coincide** con la de nuestro modelo: agrupa lo mecánico dentro del medio, no separa lluvia/niebla y no distingue un riesgo mecánico propio.

### 12.3. Correspondencia con nuestro modelo

| Documento RBAY | Nuestro modelo | Decisión |
|---|---|---|
| `AT` | `Accidente` | Adoptar el concepto; **no** su CPT. |
| `FH` (Factor Humano) | `Riesgo_humano` | Refinar de «categoría» a nivel de riesgo. |
| `IM` (Influencia del Medio) | `Riesgo_ambiental` + `Riesgo_mecanico` | Separar lo ambiental de lo mecánico. |
| `EV` | `Velocidad_excesiva` | Adoptar. |
| `IA` | `Alcohol` | Adoptar. |
| `UC` | `Distraccion` | Generalizar a cualquier distracción. |
| `FPE` / `FE` | `Fatiga` | Adoptar, unificando fatiga y sueño. |
| `S` (Sueño) | `Fatiga` | Fusionar para evitar doble conteo. |
| `MEV` | `Estado_carretera` | Adoptar. |
| `FMV` | `Frenos` + `Neumaticos` | Descomponer en dos variables. |
| `D` (Drogas) | — | Fuera de alcance v1; trabajo futuro. |
| `E` (Edad) | — | Fuera de alcance v1; requiere estados por rango, no binario. |
| `IST` (Irrespeto a señales) | — | Fuera de alcance v1; podría sumarse al riesgo humano. |
| — | `Lluvia` | Aporte propio; el documento solo lo menciona en el texto. |
| — | `Niebla` | Aporte propio. |
| — | `Riesgo_mecanico` | Aporte propio; corrige la mezcla de lo mecánico con el medio. |

### 12.4. Elementos que se adoptan

1. La motivación y el encuadre del problema en el contexto boliviano.
2. La taxonomía general por bloques (humano, ambiental/vial, mecánico).
3. La conveniencia de usar estados binarios como punto de partida.
4. La necesidad de un nodo de agregación entre factores y accidente (aunque el documento lo implemente como categoría).
5. El tipo de consultas condicionales y de comparación de escenarios.

### 12.5. Errores y debilidades detectadas

Se documentan para **no heredarlos** al proyecto:

1. **Dirección causal invertida (error principal).** Las CPT se presentan como `P(IM | AT)`, `P(FH | AT)`, `P(EV | FH)`, `P(MEV | IM)`, etc. (p. 9). Esto implica flechas `AT → FH/IM → factores`, es decir, el accidente «causa» los factores. Para un sistema de evaluación de riesgo, la dirección correcta es `factores → riesgo → Accidente`. Una red diagnóstica puede tener valor, pero no es el objetivo de este proyecto y produce condicionales poco plausibles.
2. **Fila de CPT no normalizada.** En `P(FH | AT)` con `AT = F`: `0.1 + 0.017 = 0.117 ≠ 1` (p. 9). Una CPT válida debe sumar 1 en cada fila; esta tabla no puede usarse tal cual.
3. **Nodos intermedios que son categorías, no riesgos.** `FH` e `IM` representan «factor humano» e «influencia del medio», no niveles de riesgo (bajo/alto). Como categorías no aportan una agregación probabilística interpretable.
4. **Mezcla de dimensiones.** `FMV` (mantenimiento del vehículo) se agrupa bajo «influencia del medio», y `IST` (irrespeto a señales, comportamiento humano) también. La clasificación no es coherente con la taxonomía humano/ambiental/mecánico.
5. **`Edad` como variable binaria «sí/no».** La edad no es una condición presente/ausente; requeriría rangos o categorías. Tal como está, la variable carece de definición operacional.
6. **Solapamiento fatiga/sueño.** `FPE` y `S` modelan fenómenos muy relacionados; incluirlos por separado puede duplicar el efecto sin justificación.
7. **Probabilidades sin fuente.** La prior `P(AT) = 0.5/0.5` es arbitraria; el resto de valores (p. ej. `0.998`, `0.002`) no se justifican con datos ni con elicitación documentada. La bibliografía (p. 12) es genérica y no respalda las cifras (incluye una referencia sobre algoritmos genéticos, ajena al modelo).
8. **Datos contextuales sin referencia formal.** Las cifras de muertes anuales y de hechos de tránsito de 2016 (p. 3) no tienen cita verificable en el documento; deben contrastarse con INE o la Policía antes de usarse.
9. **Notación inconsistente.** `FPE`, `FC` y `FE` se usan para la misma variable; se emplean `+AT`, `-AT` y barras `/` en lugar de la notación de condicionamiento `P(X | Y)` (pp. 7–9).
10. **Resultados no verificables.** Las consultas `P(+AT | +E, +IA, +D) = 0.52`, `P(+AT | +MEV, +IST) = 0.19`, `P(+AT | +E, +UC) = 0.52` y «no accidente = 0.71» (p. 11) dependen de CPT invertidas y de al menos una fila no normalizada; no deben tomarse como validación.
11. **Conclusiones causales sin análisis de sensibilidad.** Se afirma que el factor humano explica «en su mayoría» los accidentes (p. 12) sin cuantificar contribuciones ni comparar escenarios. Es una conclusión plausible como hipótesis, no como resultado demostrado.
12. **Ausencia de validación.** No se reportan pruebas de consistencia, calibración, sensibilidad ni comparación con datos observados.
13. **Errores formales menores.** Numeración de páginas repetida (pp. 9–12), erratas («ACCIDETES», «irrepeto»).

### 12.6. Decisión sobre las probabilidades del documento

**No se copia ningún valor numérico del documento de referencia.** Sus cifras:

- no tienen fuente verificable;
- están asociadas a una dirección causal invertida;
- incluyen al menos una fila de CPT no normalizada.

Los valores de nuestras CPT se obtendrán con la estrategia de la sección 8 y se etiquetarán como `oficial`, `literatura`, `experto` o `supuesto`. El documento RBAY se citará como antecedente metodológico, no como fuente de probabilidades.

### 12.7. Consecuencias para nuestro diseño

1. Se **mantiene** la dirección `factores → riesgo → Accidente`.
2. Se **mantiene** la estructura de tres riesgos latentes propuesta en la sección 6, que corrige la mezcla de dimensiones del documento.
3. Se **refuerza** la necesidad de una validación automática de CPT (cada fila suma 1).
4. Se **descarta** la variable `Edad` en su forma binaria; si se incorpora, será multinivel y en una versión posterior.
5. Se **descarta** separar `Fatiga` y `Sueño` en la v1.
6. Se **registran** `Drogas`, `Edad` e `Irrespeto a señales` como candidatas a trabajo futuro.
7. Se **confirma** que los nodos intermedios deben ser niveles de riesgo (latentes), no categorías.

---

## 13. Decisiones pendientes de aprobación humana

| ID | Decisión | Opción propuesta | Impacto si cambia |
|---|---|---|---|
| **D1** | Esquema de estados | Binario para las 13 variables | Recalcula todas las CPT y la UI |
| **D2** | Nombres canónicos en código | `snake_case` sin tildes | Identificadores de modelo, BD y UI |
| **D3** | Aristas y supuestos de independencia | Las 12 aristas de la sección 4 | Recalcula CPT afectadas |
| **D4** | Necesidad de los 3 nodos intermedios | Mantener estructura jerárquica A | Cambia el DAG y el tamaño de CPT |
| **D5** | Naturaleza de los nodos intermedios | Latentes probabilísticos | CPT deterministas vs. probabilísticas |
| **D6** | Cardinalidad de la versión 1 | Binaria (90 filas, 45 parámetros) | Adopción de multinivel (277 filas) |
| **D7** | Método de asignación de probabilidades | Noisy-OR ilustrativo implementado; pendiente sustituir por datos o elicitación experta | Valores de CPT y su trazabilidad |
| **D8** | Definición operacional de `Accidente` | Cualquier siniestro de tránsito | Cambia la tasa base y el alcance |
| **D9** | Alcance geográfico y temporal | Bolivia, periodo por definir | Fuentes y generalización |
| **D10** | Documento de referencia | Analizado; se adoptan conceptos y se descartan sus CPT (sección 12) | Solo ajustes si se aprueba otra interpretación |
| **D11** | Inclusión de severidad/exposición | Fuera de alcance en v1 | Cambia el modelo y los datos |

---

## 14. Anexo: glosario mínimo

- **DAG:** grafo dirigido acíclico.
- **CPT:** tabla de probabilidad condicional.
- **Nodo raíz:** variable sin padres.
- **Nodo latente:** variable no observada directamente.
- **Evidencia:** asignación observada de una o más variables.
- **Inferencia:** cálculo de probabilidades posteriores dada la evidencia.
- **Noisy-OR:** modelo canónico que combina causas independientes para generar una CPT compacta.
- **Parámetros libres:** valores independientes de una CPT tras aplicar la normalización.

---

## 15. Próximo paso recomendado

La versión 1.0 ilustrativa ya implementó la estructura, las CPT y las pruebas
del motor completo con supuestos hipotéticos. Los pasos pendientes son:

1. Reemplazar los supuestos por datos oficiales o elicitación experta.
2. Documentar fuente, fecha y responsable de cada valor definitivo.
3. Adaptar servicios e interfaz al modelo completo.
4. Añadir análisis de sensibilidad y validación de calibración.

---

## 16. Implementación del motor completo (v1.0 ilustrativa)

El motor de 13 nodos fue implementado en `src/bayesian/` conservando el
prototipo de tres variables como referencia funcional.

### 16.1. Decisiones aplicadas

| Decisión | Aplicación |
|---|---|
| D1/D6 | Esquema binario para las 13 variables. |
| D2 | Identificadores sin tildes y con estilo estable (`Distraccion`, `Riesgo_humano`, etc.). Las etiquetas de presentación se centralizan aparte. |
| D3/D4 | Se mantienen las 12 aristas y los tres riesgos latentes de la estructura A. |
| D5 | Los nodos intermedios son latentes probabilísticos, no índices deterministas. |
| D7 | Se usa Noisy-OR con parámetros hipotéticos para generar CPT completas. Los valores no son oficiales. |
| D8–D11 | Sin cambios: accidente como cualquier siniestro, alcance Bolivia, documento de referencia descartado como fuente de probabilidades, severidad/exposición fuera de alcance. |

### 16.2. Módulos

- `src/bayesian/variables.py`: 13 nodos, estados, DAG, grupos y etiquetas.
- `src/bayesian/assumptions.py`: priors, pesos Noisy-OR, leaks y procedencia.
- `src/bayesian/cpt.py`: CPT del prototipo y CPT completas del modelo.
- `src/bayesian/model.py`: `construir_red_prototipo()` y `construir_red_completa()`.
- `src/bayesian/inference.py`: validación por modelo, Q1–Q4 y evidencia parcial.

### 16.3. Probabilidades

La tabla completa de priors, pesos, leaks, criterios de asignación y
resultados de referencia está en
`docs/07_probabilidades_modelo_completo.md`.

**Todas las probabilidades son supuestos ilustrativos.** No se copiaron
valores del documento RBAY ni se inventaron estadísticas oficiales de
Bolivia.

### 16.4. Verificación

- 13 nodos y 12 aristas.
- Grafo acíclico y `check_model()` verdadero.
- 90 filas de CPT y 45 parámetros libres.
- Columnas normalizadas.
- Inferencia con evidencia total y parcial.
- 77 pruebas del prototipo conservadas.
- Nuevas pruebas en `tests/test_bayesian_full_model.py` y
  `tests/test_inference_queries.py`.

### 16.5. Pendientes

1. Reemplazar los supuestos por datos oficiales o elicitación experta.
2. Adaptar servicios e interfaz al modelo completo.
3. Versionar el historial para distinguir evaluaciones del prototipo y del
   modelo completo.
4. Añadir análisis de sensibilidad y validación de calibración.
