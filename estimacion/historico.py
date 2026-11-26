"""Histórico local de proyectos cerrados y búsqueda de referencias (R2)."""
from dataclasses import dataclass
from typing import List

from estimacion.modelo import Proyecto


@dataclass
class Coincidencia:
    """Un resultado de búsqueda.

    Guarda la posición del proyecto en el histórico y qué campos coincidieron,
    para poder explicarle al usuario POR QUÉ se propone esa referencia.
    """

    posicion: int
    coincide_sistema: bool
    coincide_tipo: bool


def _normalizar(texto: str) -> str:
    # strip() quita espacios de los extremos; casefold() iguala mayúsculas y minúsculas
    # (también con tildes: "É" y "é" cuentan como iguales).
    return texto.strip().casefold()


class Historico:
    def __init__(self) -> None:
        self._proyectos: List[Proyecto] = []

    def agregar(self, proyecto: Proyecto) -> None:
        self._proyectos.append(proyecto)

    def __len__(self) -> int:
        return len(self._proyectos)

    def proyecto(self, posicion: int) -> Proyecto:
        return self._proyectos[posicion]

    def buscar(self, sistema: str, tipo: str) -> List[Coincidencia]:
        """Devuelve los proyectos que coinciden en sistema Y en tipo de trabajo.

        Es la regla inicial del Sprint 1: sencilla, no una predicción validada.
        Se contrastará con datos reales de UMivale.
        """
        sistema_buscado = _normalizar(sistema)
        tipo_buscado = _normalizar(tipo)

        resultados = []
        for posicion, proyecto in enumerate(self._proyectos):
            mismo_sistema = _normalizar(proyecto.sistema) == sistema_buscado
            mismo_tipo = _normalizar(proyecto.tipo_trabajo) == tipo_buscado
            if mismo_sistema and mismo_tipo:
                resultados.append(Coincidencia(posicion, mismo_sistema, mismo_tipo))
        return resultados
