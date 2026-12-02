
# CONTEXTO GENERAL DEL PROYECTO

## Nombre
Sistema inteligente de evaluación probabilística y análisis de factores de riesgo de accidentes de tránsito en Bolivia mediante redes bayesianas.

## Objetivo
Desarrollar un sistema que permita evaluar escenarios de riesgo de accidentes de tránsito mediante inferencia probabilística utilizando una red bayesiana.

## Tecnologías obligatorias
- Python
- pgmpy
- Streamlit
- Pandas
- NetworkX
- Plotly
- SQLite
- pytest

## Arquitectura
- La lógica probabilística estará en src/bayesian/.
- La persistencia estará en src/database/.
- Los servicios estarán en src/services/.
- Las utilidades estarán en src/utils/.
- La interfaz principal estará en app.py.
- Las páginas adicionales estarán en pages/.
- La documentación estará en docs/.
- Las pruebas estarán en tests/.

## Modelo inicial
El modelo contempla 13 nodos:

Variables humanas:
- Alcohol
- Fatiga
- Distracción
- Velocidad excesiva

Variables ambientales y viales:
- Lluvia
- Niebla
- Estado de la carretera

Variables mecánicas:
- Estado de frenos
- Estado de neumáticos

Nodos intermedios:
- Riesgo humano
- Riesgo ambiental
- Riesgo mecánico

Nodo final:
- Accidente

## Reglas de desarrollo
1. No implementar funcionalidades sin explicar su propósito.
2. No mezclar interfaz y lógica de negocio.
3. No inventar estadísticas oficiales.
4. Toda probabilidad debe tener una fuente o estar identificada como supuesto.
5. Mantener código modular y legible.
6. Crear pruebas para los componentes probabilísticos.
7. Actualizar la documentación cuando se modifique el modelo.
8. No cambiar las tecnologías principales sin autorización.
9. No implementar todo el proyecto en un único archivo.
10. Explicar cómo ejecutar y verificar cada módulo.

## Forma de trabajo
Trabajar por etapas pequeñas:
1. Analizar.
2. Proponer solución.
3. Explicar la implementación.
4. Implementar.
5. Ejecutar pruebas.
6. Documentar.
7. Revisar.

No avanzar a la siguiente etapa si la anterior tiene errores importantes.
