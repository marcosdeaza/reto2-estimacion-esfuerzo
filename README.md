# Estimación de esfuerzo · Proyecto 1 · Sprint 1 y Sprint 2

Primer incremento del Reto 2 (UMivale). Dado un **sistema** y un **tipo de trabajo**, busca proyectos
cerrados parecidos en un histórico local y propone un desglose (épica → tarea → subtarea) con horas,
indicando **de dónde sale cada cifra**.

> **Estado honesto:** por defecto el histórico son **datos ficticios** (proyectos A y B del G2). Con el botón
> «Cargar CSV…» se usa el CSV real de UMivale. La coincidencia es una regla inicial, **no una predicción validada**:
> contrastada con los proyectos terminados XCI y ODMEZ (`python3 -m app.validacion`), las propuestas quedan lejos
> de las horas reales (ver la ficha del Sprint 2).

## Sprint 2 (lo nuevo)

- **Cargar el CSV real** (`estimacion/importar_csv.py`): lee `reto2_jira_umivale_v1.2.csv`, usa «Nivel jerarquía» (no «Issue Type»),
  solo elementos «Listo», campo vacío = «sin datos» (nunca 0), origen = clave de Jira.
- **Sin doble conteo:** si la tarea no tiene horas propias se usa la suma de sus subtareas y se indica.
- **Borrador / Validada** (`estimacion/propuesta.py`): doble clic en una fila para editar horas; «Validar propuesta» bloquea los cambios y
  conserva el total original y el final.
- **Aviso de horas sin registrar** siempre visible, con la lista de tareas «sin datos».
- **Búsqueda sin acentos ni mayúsculas.** Con datos reales, sistema = nombre del proyecto (por contenido, p. ej. «TIRO») y tipo = tipo de
  elemento de Jira (Tarea, Error, Historia, API). Es una propuesta pendiente de confirmar con UMivale.

### Datos de UMivale: NO se suben al repositorio

Uso exclusivo de la asignatura; **no publicar ni subir a repositorios públicos**. Copia el CSV a la carpeta local `datos/`
(está en `.gitignore`) y cárgalo desde la ventana con «Cargar CSV…». Las pruebas usan `tests/fixtures/mini_jira.csv`, que es sintético.

## Cómo ejecutarlo

Hace falta Python 3.9+ con tkinter (viene con la instalación oficial de Python). No hay que instalar nada más.

**Para enseñarlo:** abre `iniciar.py` con `python3 iniciar.py`, o haz doble clic en `Abrir.command`
(en el Finder; la primera vez puede pedir permiso: clic derecho → Abrir). Se abre la ventana y, al cerrarla,
termina todo. Los botones «Casos del G2» rellenan y ejecutan los tres casos de la demo.

```bash
python3 iniciar.py                              # abre la ventana
python3 -m app.consola                          # demo por consola (los 3 casos del G2)
python3 -m app.validacion datos/reto2_jira_umivale_v1.2.csv   # contraste con XCI y ODMEZ (necesita el CSV local)
python3 -m unittest discover -s tests -t . -v   # pruebas
```

Los comandos se ejecutan desde la carpeta del repositorio. No uses el botón ▷ de VS Code: falla con rutas que tienen espacios.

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
| `estimacion/importar_csv.py` | Carga del CSV real de Jira (Sprint 2) | S2-T3 |
| `tests/test_sprint2.py` | Carga, sin doble conteo, acentos, borrador/validada, interfaz (Sprint 2) | S2-T10 |
| `app/validacion.py` | Contraste con proyectos terminados (Sprint 2) | S2-T11 |

## Decisiones de diseño

- **Horas `None` ≠ 0.** Un hueco no se presenta como cero; el total pasa a ser «Total parcial» y se avisa.
- **Las subtareas no se suman.** Las horas de la tarea ya las incluyen; la subtarea se muestra con su origen pero no suma.
- **Búsqueda = sistema Y tipo.** Se ignoran mayúsculas y espacios de los extremos. Si no hay coincidencia, **no se inventa propuesta**.
- **Origen en cada línea** (proyecto › épica › tarea de la referencia).
- **La interfaz solo llama a `ServicioEstimacion`.** No contiene reglas del dominio, así se puede cambiar la interfaz sin tocar la lógica.

## Lo que NO hay todavía

- Conexión por API de Jira ni reestimación en ejecución.
- Validación de la regla de coincidencia: el contraste con XCI y ODMEZ muestra mucha dispersión (no acierta de forma fiable).
- Ajustes por tamaño o complejidad, ni intervalos de confianza.
- Guardado/exportación de la propuesta validada.

## Preguntas guía para entender el código (las debe poder responder cada miembro)

1. ¿Por qué `horas` es `None` y no `0` cuando faltan datos? ¿Qué cambia en el total?
2. ¿Por qué la subtarea de «Analizar» (1,5 h) no se suma al total de 16 h?
3. ¿Qué devuelve `proponer()` si no hay coincidencias y qué hace la interfaz con eso?
4. ¿Qué haría falta cambiar para que la búsqueda coincida solo por sistema? ¿En qué fichero?
5. ¿Qué comprueba cada una de las pruebas de `tests/test_casos_g2.py`?

## Uso de IA

Este código base lo generó Claude (Claude Code) el 19-nov-2026 y la ampliación del Sprint 2 (carga del CSV, borrador/validada,
avisos, acentos, validación) el 03-dic-2026, a petición del equipo. Debe quedar
registrado como uso de IA en el G2 (necesidad → prompt → propuesta → decisión → cambio) y
**cada miembro debe poder explicar su parte** antes de entregarlo.
