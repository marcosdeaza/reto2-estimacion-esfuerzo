"""Demo por consola: muestra el flujo completo sin interfaz gráfica.

Ejecutar desde la carpeta del repositorio:
    python -m app.consola
"""
from estimacion.datos_prueba import historico_con_horas_incompletas, historico_de_prueba
from estimacion.propuesta import Nivel, Propuesta, ServicioEstimacion


def _formatear_horas(horas) -> str:
    return "sin datos" if horas is None else f"{horas:g} h"


def imprimir_propuesta(propuesta: Propuesta) -> None:
    print(f"Referencia: {propuesta.proyecto_referencia}")
    for linea in propuesta.lineas:
        sangria = "    " if linea.nivel is Nivel.SUBTAREA else "  "
        nota = "" if linea.suma_al_total else "  (incluida en la tarea, no suma)"
        print(f"{sangria}[{linea.epica}] {linea.nombre}: {_formatear_horas(linea.horas)}{nota}")
        print(f"{sangria}   origen: {linea.origen.proyecto} > {linea.origen.epica} > {linea.origen.tarea}")
    etiqueta = "Total parcial" if propuesta.total_parcial else "Total"
    print(f"{etiqueta}: {propuesta.total_horas:g} h")
    for aviso in propuesta.avisos():
        print(f"  ! {aviso}")


def ejecutar(titulo: str, servicio: ServicioEstimacion, sistema: str, tipo: str) -> None:
    print(f"\n=== {titulo}: sistema={sistema!r}, tipo={tipo!r} ===")
    propuesta = servicio.proponer(sistema, tipo)
    if propuesta is None:
        print("Sin coincidencias: no se genera ninguna propuesta.")
    else:
        imprimir_propuesta(propuesta)


def main() -> None:
    servicio = ServicioEstimacion(historico_de_prueba())
    ejecutar("Caso 1 (con coincidencia)", servicio, "Facturación", "Integración")
    ejecutar("Caso 2 (sin coincidencia)", servicio, "Nómina", "Integración")

    servicio_incompleto = ServicioEstimacion(historico_con_horas_incompletas())
    ejecutar("Caso 3 (horas incompletas)", servicio_incompleto, "Facturación", "Integración")


if __name__ == "__main__":
    main()
