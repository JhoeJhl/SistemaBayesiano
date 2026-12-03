"""Inferencia probabilística sobre la red del prototipo.

Se usa eliminación de variables (``VariableElimination``) de pgmpy, que es
un algoritmo exacto adecuado para una red pequeña. La evidencia se expresa
con nombres de estado (cadenas), no con índices, para que la interfaz y los
servicios no dependan del orden interno de pgmpy.
"""

from pgmpy.inference import VariableElimination

from .variables import ACCIDENTE, ESTADOS, ESTADOS_ACCIDENTE


def validar_evidencia(evidencia: dict[str, str]) -> None:
    """Comprueba que la evidencia use variables y estados conocidos.

    Raises
    ------
    ValueError
        Si se indica una variable fuera del modelo o un estado inexistente
        para esa variable.
    """
    for variable, estado in evidencia.items():
        if variable not in ESTADOS:
            raise ValueError(
                f"Variable desconocida en la evidencia: {variable!r}. "
                f"Variables válidas: {sorted(ESTADOS)}"
            )
        if estado not in ESTADOS[variable]:
            raise ValueError(
                f"Estado inválido {estado!r} para {variable!r}. "
                f"Estados válidos: {list(ESTADOS[variable])}"
            )


def inferir_accidente(
    modelo,
    evidencia: dict[str, str] | None = None,
) -> dict[str, float]:
    """Calcula la distribución posterior de ``Accidente``.

    Parameters
    ----------
    modelo : DiscreteBayesianNetwork
        Red construida por ``construir_red_prototipo``.
    evidencia : dict[str, str] | None
        Variables observadas y su estado. Por ejemplo
        ``{"Lluvia": "Sí", "Estado_carretera": "Deficiente"}``.

    Returns
    -------
    dict[str, float]
        Probabilidad de cada estado de ``Accidente``.
    """
    evidencia = evidencia or {}
    validar_evidencia(evidencia)

    motor = VariableElimination(modelo)
    resultado = motor.query(
        [ACCIDENTE],
        evidence=evidencia,
        show_progress=False,
    )
    return {
        estado: float(probabilidad)
        for estado, probabilidad in zip(
            resultado.state_names[ACCIDENTE],
            resultado.values,
        )
    }


def probabilidad_de_accidente(
    modelo,
    evidencia: dict[str, str] | None = None,
) -> float:
    """Devuelve ``P(Accidente = Sí | evidencia)``."""
    return inferir_accidente(modelo, evidencia)[ESTADOS_ACCIDENTE[1]]
