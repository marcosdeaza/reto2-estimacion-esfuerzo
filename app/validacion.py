"""Contraste con los proyectos terminados (S2-T11): ¿se acerca la propuesta al esfuerzo real?

Para cada proyecto terminado (XCI y ODMEZ) se deja FUERA del histórico, se busca con su sistema y
se compara lo que propondría la herramienta con las horas registradas del proyecto real.
No se usan las cifras del proyecto validado como entrada de la propuesta.

    python3 -m app.validacion datos/reto2_jira_umivale_v1.2.csv
"""
import sys

from estimacion.historico import Historico
from estimacion.importar_csv import cargar_historico
from estimacion.propuesta import GeneradorPropuesta, ServicioEstimacion

TERMINADOS = ("XCI", "ODMEZ")


def _totales(proyecto):
    p = GeneradorPropuesta.generar(proyecto)
    tareas = [l for l in p.lineas if l.nivel.value == "tarea"]
    inicial = sum(l.estimacion_inicial for l in tareas if l.estimacion_inicial is not None)
    return {"tareas": len(tareas), "registrado": p.total_horas, "inicial": inicial, "sin_horas": p.tareas_sin_horas}


def contrastar(ruta: str) -> str:
    historico, _ = cargar_historico(ruta)
    proyectos = [historico.proyecto(i) for i in range(len(historico))]
    lineas = ["Contraste con proyectos terminados (el proyecto validado queda fuera del histórico)", ""]
    for clave in TERMINADOS:
        objetivo = next(p for p in proyectos if p.nombre.startswith(clave + " ·"))
        real = _totales(objetivo)
        resto = Historico()
        for p in proyectos:
            if p is not objetivo:
                resto.agregar(p)
        servicio = ServicioEstimacion(resto)
        lineas.append(
            f"{objetivo.nombre}: {real['tareas']} tareas «Listo»; registrado {real['registrado']:g} h; "
            f"estimación inicial {real['inicial']:g} h; {real['sin_horas']} tarea(s) sin horas."
        )
        for etiqueta, sistema in (("por su nombre", objetivo.sistema), ("por el prefijo del área", objetivo.sistema.split()[0])):
            referencias = servicio.buscar_referencias(sistema, objetivo.tipo_trabajo)
            if not referencias:
                lineas.append(f"  Búsqueda {etiqueta} («{sistema}» + {objetivo.tipo_trabajo}): 0 referencias → no hay propuesta.")
                continue
            lineas.append(f"  Búsqueda {etiqueta} («{sistema}» + {objetivo.tipo_trabajo}): {len(referencias)} referencia(s):")
            for c in referencias:
                ref = _totales(resto.proyecto(c.posicion))
                lineas.append(
                    f"    {resto.proyecto(c.posicion).nombre}: propondría {ref['registrado']:g} h "
                    f"({ref['tareas']} tareas, {ref['sin_horas']} sin horas) frente a {real['registrado']:g} h reales."
                )
        lineas.append("")
    return "\n".join(lineas)


if __name__ == "__main__":
    print(contrastar(sys.argv[1] if len(sys.argv) > 1 else "datos/reto2_jira_umivale_v1.2.csv"))
