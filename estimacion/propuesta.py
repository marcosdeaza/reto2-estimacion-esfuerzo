"""Propuesta de desglose (R1), origen de cada cifra (R3), aviso de horas sin registrar (R4)
y revisión: editar y validar (R5)."""
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

from estimacion.historico import Historico
from estimacion.modelo import Horas, Proyecto


class Nivel(Enum):
    TAREA = "tarea"
    SUBTAREA = "subtarea"


class Estado(Enum):
    BORRADOR = "Borrador"
    VALIDADA = "Validada"


class PropuestaValidadaError(Exception):
    """Una propuesta validada ya no se puede modificar (se conserva la original y la final)."""


@dataclass
class Origen:
    """De dónde sale una cifra: proyecto, épica y tarea de la referencia (R3).

    `clave` es la clave de Jira (Issue key) cuando el dato viene del CSV real.
    """

    proyecto: str
    epica: str
    tarea: str
    clave: Optional[str] = None


@dataclass
class LineaPropuesta:
    nivel: Nivel
    epica: str
    nombre: str
    horas: Horas  # None = "sin datos"
    origen: Origen
    suma_al_total: bool  # False en las subtareas: ya están contenidas en las horas de su tarea
    horas_de_subtareas: bool = False  # la tarea no tenía horas propias: se usó la suma de sus subtareas
    estimacion_inicial: Horas = None  # solo datos reales; se muestra junto a las horas registradas
    modificada: bool = False  # la edita el responsable (R5)


@dataclass
class Propuesta:
    proyecto_referencia: str
    lineas: List[LineaPropuesta] = field(default_factory=list)
    estado: Estado = Estado.BORRADOR
    # Copia de las horas tal como salieron de la referencia (R5: se conserva la propuesta original).
    horas_originales: List[Horas] = field(default_factory=list)

    # ---------- cálculo ----------
    @property
    def total_horas(self) -> float:
        """Suma de las horas CONOCIDAS de las tareas, una sola vez. «Sin datos» no cuenta como 0."""
        return sum(l.horas for l in self.lineas if l.suma_al_total and l.horas is not None)

    @property
    def total_original(self) -> float:
        return sum(
            h for l, h in zip(self.lineas, self.horas_originales) if l.suma_al_total and h is not None
        )

    @property
    def tareas_sin_horas(self) -> int:
        return sum(1 for l in self.lineas if l.suma_al_total and l.horas is None)

    @property
    def total_parcial(self) -> bool:
        return self.tareas_sin_horas > 0

    def nombres_sin_horas(self) -> List[str]:
        return [l.origen.clave or l.nombre for l in self.lineas if l.suma_al_total and l.horas is None]

    # ---------- revisión (R5) ----------
    def editar_horas(self, indice: int, horas: Horas) -> None:
        """Cambia las horas de una línea. None = «sin datos». Solo mientras sea borrador."""
        if self.estado is Estado.VALIDADA:
            raise PropuestaValidadaError("La propuesta ya está validada: no se puede modificar.")
        if horas is not None and horas < 0:
            raise ValueError("Las horas no pueden ser negativas.")
        linea = self.lineas[indice]
        linea.horas = horas
        linea.modificada = linea.horas != self.horas_originales[indice]

    def validar(self) -> None:
        self.estado = Estado.VALIDADA

    @property
    def hay_cambios(self) -> bool:
        return any(l.modificada for l in self.lineas)

    def avisos(self) -> List[str]:
        """Avisos que la interfaz debe mostrar siempre junto a la propuesta."""
        avisos = [
            "Datos y método de prueba: la coincidencia por sistema y tipo es una regla "
            "inicial, no una predicción validada. Revisa la propuesta antes de usarla.",
            "Las horas registradas pueden ser inferiores al esfuerzo real: reuniones, documentación "
            "y parte de las pruebas no siempre se imputan. No se han aplicado ajustes.",
        ]
        if self.total_parcial:
            faltan = self.nombres_sin_horas()
            ejemplo = ", ".join(faltan[:5]) + ("…" if len(faltan) > 5 else "")
            avisos.append(
                f"Total parcial: faltan horas en {self.tareas_sin_horas} tarea(s) "
                f"y no se han contado como cero ({ejemplo})."
            )
        usadas = sum(1 for l in self.lineas if l.horas_de_subtareas)
        if usadas:
            avisos.append(f"{usadas} tarea(s) no tenían horas propias: se muestra la suma de sus subtareas.")
        if self.hay_cambios:
            avisos.append(f"Propuesta modificada: total original {self.total_original:g} h, total actual {self.total_horas:g} h.")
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
                origen = Origen(referencia.nombre, epica.nombre, tarea.nombre, tarea.clave)
                horas, de_subtareas = tarea.horas_propuestas()

                # La tarea es la que suma al total, UNA sola vez.
                propuesta.lineas.append(LineaPropuesta(
                    Nivel.TAREA, epica.nombre, tarea.nombre, horas, origen, True,
                    horas_de_subtareas=de_subtareas, estimacion_inicial=tarea.estimacion_inicial,
                ))
                # Las subtareas se muestran con su origen pero NO suman: ya están en la tarea.
                for subtarea in tarea.subtareas:
                    propuesta.lineas.append(LineaPropuesta(
                        Nivel.SUBTAREA, epica.nombre, subtarea.nombre, subtarea.horas,
                        Origen(referencia.nombre, epica.nombre, tarea.nombre, subtarea.clave or tarea.clave),
                        False,
                    ))
        propuesta.horas_originales = [l.horas for l in propuesta.lineas]
        return propuesta


class ServicioEstimacion:
    """Punto de unión entre la interfaz y la lógica (tarea T6 del Sprint Backlog).

    La interfaz solo llama a esta clase; no sabe cómo se busca ni cómo se calcula.
    """

    def __init__(self, historico: Historico) -> None:
        self._historico = historico

    def cargar_csv(self, ruta: str):
        """Sustituye el histórico por el del CSV de Jira. Devuelve el informe de la carga."""
        from estimacion.importar_csv import cargar_historico

        self._historico, informe = cargar_historico(ruta)
        return informe

    def buscar_referencias(self, sistema: str, tipo: str):
        return self._historico.buscar(sistema, tipo)

    def nombre_proyecto(self, posicion: int) -> str:
        return self._historico.proyecto(posicion).nombre

    def proponer(self, sistema: str, tipo: str, coincidencia_elegida: int = 0) -> Optional[Propuesta]:
        """Genera la propuesta (en Borrador) a partir de una de las coincidencias de la búsqueda.

        Devuelve None si no hay coincidencias o si la posición elegida no existe:
        en esos casos NO se inventa ninguna propuesta ni total.
        """
        coincidencias = self._historico.buscar(sistema, tipo)
        if not 0 <= coincidencia_elegida < len(coincidencias):
            return None
        referencia = self._historico.proyecto(coincidencias[coincidencia_elegida].posicion)
        return GeneradorPropuesta.generar(referencia)
