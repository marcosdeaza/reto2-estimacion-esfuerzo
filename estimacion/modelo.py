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
    clave: Optional[str] = None  # clave de Jira (Issue key), si el dato viene de un CSV


@dataclass
class Tarea:
    nombre: str
    # Las horas de la tarea YA incluyen a sus subtareas (regla del G2): no se suman aparte.
    horas: Horas = None
    subtareas: List[Subtarea] = field(default_factory=list)
    clave: Optional[str] = None
    estimacion_inicial: Horas = None  # primera estimación registrada (solo datos reales)

    def horas_propuestas(self):
        """Horas que se proponen para la tarea y si salen de sus subtareas (decisión D2).

        Si la tarea tiene horas propias se usan esas y las subtareas NO suman (ya están incluidas).
        Si no tiene, pero alguna subtarea sí, se usa la suma de las subtareas con horas y se indica.
        Si no hay ninguna cifra, devuelve (None, False): «sin datos», nunca 0.
        """
        if self.horas is not None:
            return self.horas, False
        conocidas = [s.horas for s in self.subtareas if s.horas is not None]
        if conocidas:
            return sum(conocidas), True
        return None, False

    def agregar_subtarea(self, subtarea: Subtarea) -> "Tarea":
        self.subtareas.append(subtarea)
        return self  # permite encadenar: tarea.agregar_subtarea(a).agregar_subtarea(b)


@dataclass
class Epica:
    nombre: str
    clave: Optional[str] = None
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
    # Solo para datos reales (CSV de Jira): tipos de elemento presentes en el proyecto y búsqueda
    # del sistema por contenido del nombre. Con los datos del G2 se mantiene la coincidencia exacta.
    tipos_extra: tuple = ()
    sistema_por_contenido: bool = False

    def agregar_epica(self, epica: Epica) -> "Proyecto":
        self.epicas.append(epica)
        return self
