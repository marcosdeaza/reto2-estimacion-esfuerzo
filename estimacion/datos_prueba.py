"""Datos FICTICIOS del G2 (proyectos A y B). No son datos de UMivale.

Proyecto A (Facturación / Integración): épica «Integración» con «Analizar» 4 h
(que contiene la subtarea «Revisar requisitos», 1,5 h) e «Implementar» 12 h.
Proyecto B (Nómina / Mantenimiento). Total esperado para A: 16 h.
"""
from typing import Optional

from estimacion.historico import Historico
from estimacion.modelo import Epica, Proyecto, Subtarea, Tarea


def _proyecto_a(horas_implementar: Optional[float]) -> Proyecto:
    analizar = Tarea("Analizar", 4.0).agregar_subtarea(Subtarea("Revisar requisitos", 1.5))
    integracion = Epica("Integración").agregar_tarea(analizar)
    integracion.agregar_tarea(Tarea("Implementar", horas_implementar))
    return Proyecto("Proyecto A", "Facturación", "Integración").agregar_epica(integracion)


def _proyecto_b() -> Proyecto:
    correcciones = Epica("Correcciones").agregar_tarea(Tarea("Corregir cálculo de nómina", 6.0))
    return Proyecto("Proyecto B", "Nómina", "Mantenimiento").agregar_epica(correcciones)


def historico_de_prueba() -> Historico:
    historico = Historico()
    historico.agregar(_proyecto_a(12.0))
    historico.agregar(_proyecto_b())
    return historico


def historico_con_horas_incompletas() -> Historico:
    """Igual que el anterior, pero a «Implementar» de A le faltan las horas.

    Sirve para el caso de datos incompletos: total parcial de 4 h.
    """
    historico = Historico()
    historico.agregar(_proyecto_a(None))
    historico.agregar(_proyecto_b())
    return historico
