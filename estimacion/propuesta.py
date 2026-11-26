"""Propuesta inicial de desglose (R1) con el origen de cada cifra (R3)."""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

from estimacion.historico import Historico
from estimacion.modelo import Horas, Proyecto


class Nivel(Enum):
    TAREA = "tarea"
    SUBTAREA = "subtarea"


@dataclass
class Origen:
    """De dónde sale una cifra: proyecto, épica y tarea de la referencia (R3)."""

    proyecto: str
    epica: str
    tarea: str


@dataclass
class LineaPropuesta:
    nivel: Nivel
    epica: str
    nombre: str
    horas: Horas  # None = "sin datos"
    origen: Origen
    suma_al_total: bool  # False en las subtareas: ya están contenidas en las horas de su tarea


@dataclass
class Propuesta:
    proyecto_referencia: str
    lineas: List[LineaPropuesta] = field(default_factory=list)
    total_horas: float = 0.0  # suma de las horas CONOCIDAS de las tareas
    tareas_sin_horas: int = 0

    @property
    def total_parcial(self) -> bool:
        return self.tareas_sin_horas > 0

    def avisos(self) -> List[str]:
        """Avisos que la interfaz debe mostrar siempre junto a la propuesta."""
        avisos = [
            "Datos y método de prueba: la coincidencia por sistema y tipo es una regla "
            "inicial, no una predicción validada. Revisa la propuesta antes de usarla."
        ]
        if self.total_parcial:
            avisos.append(
                f"Total parcial: faltan horas en {self.tareas_sin_horas} tarea(s) "
                "y no se han contado como cero."
            )
        return avisos


class GeneradorPropuesta:
    @staticmethod
    def generar(referencia: Proyecto) -> Propuesta:
        """Copia épicas, tareas, subtareas y horas de la referencia, anotando el origen.

        Es una hipótesis de partida, no una estimación validada ni un ajuste estadístico.
        """
        propuesta = Propuesta(proyecto_referencia=referencia.nombre)

        for epica in referencia.epicas:
            for tarea in epica.tareas:
                origen = Origen(referencia.nombre, epica.nombre, tarea.nombre)

                # La tarea es la que suma al total, UNA sola vez.
                propuesta.lineas.append(
                    LineaPropuesta(Nivel.TAREA, epica.nombre, tarea.nombre, tarea.horas, origen, True)
                )
                if tarea.horas is None:
                    propuesta.tareas_sin_horas += 1
                else:
                    propuesta.total_horas += tarea.horas

                # Las subtareas se muestran con su origen pero NO suman: ya están en la tarea.
                for subtarea in tarea.subtareas:
                    propuesta.lineas.append(
                        LineaPropuesta(
                            Nivel.SUBTAREA, epica.nombre, subtarea.nombre, subtarea.horas, origen, False
                        )
                    )
        return propuesta


class ServicioEstimacion:
    """Punto de unión entre la interfaz y la lógica (tarea T6 del Sprint Backlog).

    La interfaz solo llama a esta clase; no sabe cómo se busca ni cómo se calcula.
    """

    def __init__(self, historico: Historico) -> None:
        self._historico = historico

    def buscar_referencias(self, sistema: str, tipo: str):
        return self._historico.buscar(sistema, tipo)

    def nombre_proyecto(self, posicion: int) -> str:
        return self._historico.proyecto(posicion).nombre

    def proponer(self, sistema: str, tipo: str, coincidencia_elegida: int = 0) -> Optional[Propuesta]:
        """Genera la propuesta a partir de una de las coincidencias de la búsqueda.

        Devuelve None si no hay coincidencias o si la posición elegida no existe:
        en esos casos NO se inventa ninguna propuesta ni total.
        """
        coincidencias = self._historico.buscar(sistema, tipo)
        if not 0 <= coincidencia_elegida < len(coincidencias):
            return None
        referencia = self._historico.proyecto(coincidencias[coincidencia_elegida].posicion)
        return GeneradorPropuesta.generar(referencia)
