"""Histórico local de proyectos cerrados y búsqueda de referencias (R2)."""
import unicodedata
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
    # strip() quita espacios de los extremos; casefold() iguala mayúsculas y minúsculas;
    # la descomposición NFKD separa la letra de su tilde y se descartan las tildes (Sprint 2, R2-b):
    # «Integración», «integracion» e «INTEGRACIÓN» cuentan como iguales.
    sin_tildes = unicodedata.normalize("NFKD", texto.strip().casefold())
    return "".join(c for c in sin_tildes if not unicodedata.combining(c))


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

        Regla inicial: sencilla, no una predicción validada. Con los datos reales de UMivale (Sprint 2)
        el sistema es el nombre del proyecto y el tipo es el tipo de elemento de Jira (decisión D1,
        pendiente de confirmar con el cliente).
        """
        sistema_buscado = _normalizar(sistema)
        tipo_buscado = _normalizar(tipo)

        resultados = []
        for posicion, proyecto in enumerate(self._proyectos):
            if not sistema_buscado or not tipo_buscado:
                continue  # un campo vacío nunca coincide
            nombre_sistema = _normalizar(proyecto.sistema)
            if proyecto.sistema_por_contenido:  # datos reales: «TIRO» está en «TIRO- (PAG) Multi idioma.»
                mismo_sistema = sistema_buscado in nombre_sistema
            else:
                mismo_sistema = nombre_sistema == sistema_buscado
            tipos = {_normalizar(proyecto.tipo_trabajo)} | {_normalizar(t) for t in proyecto.tipos_extra}
            mismo_tipo = tipo_buscado in tipos
            if mismo_sistema and mismo_tipo:
                resultados.append(Coincidencia(posicion, mismo_sistema, mismo_tipo))
        return resultados
