# Estimación de esfuerzo · Proyecto 1 · Sprint 1

Primer incremento del Reto 2 (UMivale). Dado un **sistema** y un **tipo de trabajo**, busca proyectos
cerrados parecidos en un histórico local y propone un desglose (épica → tarea → subtarea) con horas,
indicando **de dónde sale cada cifra**.

> **Estado honesto:** el histórico son **datos ficticios** (proyectos A y B del G2). La coincidencia por
> sistema y tipo es una regla inicial, **no una predicción validada**. Aún no se ha contrastado con datos de UMivale.

## Cómo ejecutarlo

Hace falta Python 3.9+ con tkinter (viene con la instalación oficial de Python). No hay que instalar nada más.

**Para enseñarlo:** abre `iniciar.py` con `python3 iniciar.py`, o haz doble clic en `Abrir.command`
(en el Finder; la primera vez puede pedir permiso: clic derecho → Abrir). Se abre la ventana y, al cerrarla,
termina todo. Los botones «Casos del G2» rellenan y ejecutan los tres casos de la demo.

```bash
python3 iniciar.py                              # abre la ventana
python3 -m app.consola                          # demo por consola (los 3 casos del G2)
python3 -m unittest discover -s tests -t . -v   # pruebas
```

Los comandos se ejecutan desde esta carpeta, `estimacion_p1`. No uses el botón ▷ de VS Code: falla con rutas que tienen espacios.

## Mapa de ficheros y tareas del Sprint Backlog

| Fichero | Qué hace | Tarea |
|---|---|---|
| `estimacion/modelo.py` | Clases Proyecto, Épica, Tarea, Subtarea. `None` = «sin datos» (no es 0) | T2 |
| `estimacion/datos_prueba.py` | Datos ficticios del G2 (proyectos A y B) | T2 |
| `estimacion/historico.py` | Histórico y búsqueda por sistema **y** tipo | T3 |
| `estimacion/propuesta.py` | Genera la propuesta, calcula el total, avisos, origen de cada cifra; `ServicioEstimacion` | T4, T6 |
| `iniciar.py` | Un solo archivo para abrir la aplicación | T5 |
| `app/interfaz.py` | Ventana tkinter: formulario, referencias, tabla, total y avisos | T5 |
| `app/consola.py` | Demo por consola | — |
| `tests/test_casos_g2.py` | Los tres casos del G2 + reglas de búsqueda + interfaz sin pantalla | T7 |

## Decisiones de diseño

- **Horas `None` ≠ 0.** Un hueco no se presenta como cero; el total pasa a ser «Total parcial» y se avisa.
- **Las subtareas no se suman.** Las horas de la tarea ya las incluyen; la subtarea se muestra con su origen pero no suma.
- **Búsqueda = sistema Y tipo.** Se ignoran mayúsculas y espacios de los extremos. Si no hay coincidencia, **no se inventa propuesta**.
- **Origen en cada línea** (proyecto › épica › tarea de la referencia).
- **La interfaz solo llama a `ServicioEstimacion`.** No contiene reglas del dominio, así se puede cambiar la interfaz sin tocar la lógica.

## Lo que NO hay todavía

- Datos reales de UMivale ni importación de ellos.
- Validación de la regla de coincidencia (no se mide si acierta).
- Ajustes por tamaño o complejidad, ni intervalos de confianza.
- Guardado/exportación de la propuesta.

## Preguntas guía para entender el código (las debe poder responder cada miembro)

1. ¿Por qué `horas` es `None` y no `0` cuando faltan datos? ¿Qué cambia en el total?
2. ¿Por qué la subtarea de «Analizar» (1,5 h) no se suma al total de 16 h?
3. ¿Qué devuelve `proponer()` si no hay coincidencias y qué hace la interfaz con eso?
4. ¿Qué haría falta cambiar para que la búsqueda coincida solo por sistema? ¿En qué fichero?
5. ¿Qué comprueba cada una de las pruebas de `tests/test_casos_g2.py`?

## Uso de IA

Este código base lo generó Claude (Claude Code) el 19-nov-2026 a petición del equipo. Debe quedar
registrado como uso de IA en el G2 (necesidad → prompt → propuesta → decisión → cambio) y
**cada miembro debe poder explicar su parte** antes de entregarlo.
