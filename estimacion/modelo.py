"""Clases del dominio del Reto 2 (estimación de esfuerzo).

Un Proyecto tiene Épicas; una Épica tiene Tareas; una Tarea puede tener Subtareas.
No hay nada de interfaz aquí: solo datos y reglas del dominio.
"""
from dataclasses import dataclass, field
from typing import List, Optional

# Horas registradas. None significa "sin datos" y NO es lo mismo que 0 horas:
# UMivale avisa de que hay campos incompletos y no queremos presentar un hueco como un cero.
Horas = Optional[float]


@dataclass
class Subtarea:
    nombre: str
    horas: Horas = None


@dataclass
class Tarea:
    nombre: str
    # Las horas de la tarea YA incluyen a sus subtareas (regla del G2): no se suman aparte.
    horas: Horas = None
    subtareas: List[Subtarea] = field(default_factory=list)

    def agregar_subtarea(self, subtarea: Subtarea) -> "Tarea":
        self.subtareas.append(subtarea)
        return self  # permite encadenar: tarea.agregar_subtarea(a).agregar_subtarea(b)


@dataclass
class Epica:
    nombre: str
    tareas: List[Tarea] = field(default_factory=list)

    def agregar_tarea(self, tarea: Tarea) -> "Epica":
        self.tareas.append(tarea)
        return self


@dataclass
class Proyecto:
    nombre: str
    sistema: str
    tipo_trabajo: str
    epicas: List[Epica] = field(default_factory=list)

    def agregar_epica(self, epica: Epica) -> "Proyecto":
        self.epicas.append(epica)
        return self
