"""Carga del histórico real de UMivale desde el CSV de Jira (Sprint 2, R6).

Reglas (decisiones D1–D4 de la ficha del Sprint 2, apoyadas en la ficha de análisis de datos):
- Se usa «Nivel jerarquía» (Épica / Estándar / Subtarea), no «Issue Type»: hay subtareas con tipo «API».
- Solo se importan elementos con «Status Category» = «Listo» (los demás no sirven como referencia).
- Un campo de horas vacío es «sin datos» (None), nunca 0. Un 0 real se conserva como 0.
- Las horas de la tarea son el «Tiempo registrado (h)»; se guarda aparte la «Estimación inicial (h)».
- Una tarea sin Parent, o cuyo padre no está en la muestra, va a la épica «(sin épica)».
- Los datos NO están en el repositorio (condiciones de uso de UMivale): se leen de una ruta local.
"""
import csv
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from estimacion.historico import Historico
from estimacion.modelo import Epica, Horas, Proyecto, Subtarea, Tarea

SIN_EPICA = "(sin épica)"
COLUMNAS_OBLIGATORIAS = (
    "Issue key", "Issue Type", "Nivel jerarquía", "Summary", "Status Category",
    "Project key", "Project name", "Parent", "Tiempo registrado (h)", "Estimación inicial (h)",
)


class ErrorCsv(Exception):
    """El archivo no tiene el formato esperado."""


@dataclass
class Informe:
    filas: int = 0
    proyectos: int = 0
    tareas_importadas: int = 0
    subtareas_importadas: int = 0
    omitidas_no_listo: int = 0
    subtareas_sin_tarea: int = 0
    subtareas_como_tarea: int = 0
    tareas_sin_horas: int = 0
    avisos: List[str] = field(default_factory=list)


def _horas(texto: str) -> Horas:
    texto = (texto or "").strip()
    if texto == "":
        return None  # hueco: «sin datos», NO cero
    try:
        return float(texto.replace(",", "."))
    except ValueError:
        return None


def cargar_historico(ruta: str):
    """Devuelve (Historico, Informe). Lanza ErrorCsv si faltan columnas."""
    try:
        with open(ruta, newline="", encoding="utf-8-sig") as archivo:
            lector = csv.DictReader(archivo)
            faltan = [c for c in COLUMNAS_OBLIGATORIAS if c not in (lector.fieldnames or [])]
            if faltan:
                raise ErrorCsv("Faltan columnas en el CSV: " + ", ".join(faltan))
            filas = list(lector)
    except OSError as error:
        raise ErrorCsv(f"No se puede leer el archivo: {error}") from error

    informe = Informe(filas=len(filas))
    por_proyecto: Dict[str, List[dict]] = {}
    for fila in filas:
        por_proyecto.setdefault(fila["Project key"], []).append(fila)
    informe.proyectos = len(por_proyecto)

    historico = Historico()
    for clave_proyecto, elementos in por_proyecto.items():
        listos = [e for e in elementos if e["Status Category"].strip() == "Listo"]
        informe.omitidas_no_listo += len(elementos) - len(listos)

        epicas: Dict[str, Epica] = {}
        for e in elementos:  # la épica es solo un contenedor: no hace falta que esté «Listo»
            if e["Nivel jerarquía"] == "Épica":
                epicas[e["Issue key"]] = Epica(e["Summary"].strip() or e["Issue key"], clave=e["Issue key"])
        sin_epica = Epica(SIN_EPICA)

        tareas: Dict[str, Tarea] = {}
        tipos: List[str] = []
        for e in listos:
            if e["Nivel jerarquía"] != "Estándar":
                continue
            tarea = Tarea(
                e["Summary"].strip() or e["Issue key"], _horas(e["Tiempo registrado (h)"]),
                clave=e["Issue key"], estimacion_inicial=_horas(e["Estimación inicial (h)"]),
            )
            tareas[e["Issue key"]] = tarea
            tipos.append(e["Issue Type"].strip())
            epicas.get(e["Parent"], sin_epica).agregar_tarea(tarea)
            informe.tareas_importadas += 1

        for e in listos:
            if e["Nivel jerarquía"] != "Subtarea":
                continue
            if e["Parent"] in epicas:
                # Subtarea colgada directamente de una épica: es trabajo real sin tarea intermedia,
                # así que se trata como tarea de esa épica (no se pierden sus horas).
                tarea = Tarea(e["Summary"].strip() or e["Issue key"], _horas(e["Tiempo registrado (h)"]),
                              clave=e["Issue key"], estimacion_inicial=_horas(e["Estimación inicial (h)"]))
                epicas[e["Parent"]].agregar_tarea(tarea)
                informe.subtareas_como_tarea += 1
                informe.tareas_importadas += 1
                continue
            padre = tareas.get(e["Parent"])
            if padre is None:
                informe.subtareas_sin_tarea += 1  # su tarea no está en la muestra o no está «Listo»
                continue
            padre.agregar_subtarea(Subtarea(e["Summary"].strip() or e["Issue key"],
                                            _horas(e["Tiempo registrado (h)"]), e["Issue key"]))
            informe.subtareas_importadas += 1

        lista_epicas = [ep for ep in epicas.values() if ep.tareas]
        if sin_epica.tareas:
            lista_epicas.append(sin_epica)
        if not lista_epicas:
            continue
        nombre = elementos[0]["Project name"].strip()
        frecuentes = sorted(set(tipos), key=lambda t: (-tipos.count(t), t))
        informe.tareas_sin_horas += sum(
            1 for ep in lista_epicas for t in ep.tareas if t.horas_propuestas()[0] is None
        )
        historico.agregar(Proyecto(
            nombre=f"{clave_proyecto} · {nombre}", sistema=nombre, tipo_trabajo=frecuentes[0],
            epicas=lista_epicas, tipos_extra=tuple(frecuentes), sistema_por_contenido=True,
        ))

    if informe.subtareas_como_tarea:
        informe.avisos.append(f"{informe.subtareas_como_tarea} subtarea(s) cuelgan de una épica y se tratan como tarea.")
    if informe.subtareas_sin_tarea:
        informe.avisos.append(f"{informe.subtareas_sin_tarea} subtarea(s) cuya tarea no está «Listo» o no está en la muestra: no se importan.")
    return historico, informe
