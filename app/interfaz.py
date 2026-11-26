"""Interfaz gráfica (tkinter, incluido en Python: no hay que instalar nada).

Para abrirla: python3 iniciar.py   (o doble clic en Abrir.command)

La ventana solo habla con ServicioEstimacion. No contiene reglas de negocio:
buscar, calcular el total y generar los avisos lo hace el módulo estimacion.
"""
import tkinter as tk
from tkinter import ttk

from estimacion.datos_prueba import historico_con_horas_incompletas, historico_de_prueba
from estimacion.propuesta import Nivel, ServicioEstimacion

# Paleta sencilla: papel claro, tinta oscura y un único acento para los avisos.
TINTA = "#1f2430"
APOYO = "#5b6270"
FONDO = "#f6f4ef"
AVISO_FONDO = "#fff1c2"
AVISO_TINTA = "#6b4a00"
SIN_DATOS = "#b3501a"

FUENTE = ("Helvetica Neue", 13)
FUENTE_PEQUENA = ("Helvetica Neue", 11)
FUENTE_TITULO = ("Helvetica Neue", 22, "bold")
FUENTE_TOTAL = ("Helvetica Neue", 26, "bold")


def _etiqueta(padre, texto="", variable=None, **opciones) -> tk.Label:
    """tk.Label (no ttk) porque en macOS solo este deja cambiar el color de fondo."""
    opciones.setdefault("bg", FONDO)
    opciones.setdefault("fg", TINTA)
    opciones.setdefault("font", FUENTE)
    opciones.setdefault("anchor", "w")
    if variable is not None:
        return tk.Label(padre, textvariable=variable, **opciones)
    return tk.Label(padre, text=texto, **opciones)


class VentanaEstimacion(tk.Frame):
    def __init__(self, raiz: tk.Misc, servicio: ServicioEstimacion) -> None:
        super().__init__(raiz, bg=FONDO, padx=24, pady=18)
        self._servicio = servicio
        self._coincidencias = []
        self._ultima_tarea = ""
        self.pack(fill="both", expand=True)
        self._aplicar_estilo()
        self._crear_widgets()

    # ---------- construcción ----------
    def _aplicar_estilo(self) -> None:
        """Tema 'clam': colores fijos, así se ve igual con el modo claro y el oscuro de macOS."""
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        borde = "#d8d4c8"
        estilo.configure("TEntry", fieldbackground="white", foreground=TINTA, bordercolor=borde,
                         lightcolor="white", darkcolor="white", padding=6)
        estilo.configure("TButton", font=FUENTE_PEQUENA, background="#e9e5d9", foreground=TINTA,
                         bordercolor=borde, lightcolor="#e9e5d9", darkcolor="#e9e5d9", padding=(10, 6))
        estilo.map("TButton", background=[("active", "#ddd7c5")])
        estilo.configure("Treeview", font=FUENTE, rowheight=28, background="white",
                         fieldbackground="white", foreground=TINTA, bordercolor=borde)
        estilo.map("Treeview", background=[("selected", "#d9e2f3")], foreground=[("selected", TINTA)])
        estilo.configure("Treeview.Heading", font=FUENTE_PEQUENA, background="#ece8dc",
                         foreground=TINTA, relief="flat", padding=6)

    def _crear_widgets(self) -> None:
        _etiqueta(self, "Estimación de esfuerzo", font=FUENTE_TITULO).pack(fill="x")
        _etiqueta(
            self,
            "Sprint 1 · busca un proyecto parecido y propone un desglose con horas",
            fg=APOYO,
        ).pack(fill="x", pady=(0, 14))

        # 1) Qué se busca
        formulario = tk.Frame(self, bg=FONDO)
        formulario.pack(fill="x")
        formulario.columnconfigure(0, weight=1)
        formulario.columnconfigure(1, weight=1)
        _etiqueta(formulario, "Sistema", fg=APOYO, font=FUENTE_PEQUENA).grid(row=0, column=0, sticky="w")
        _etiqueta(formulario, "Tipo de trabajo", fg=APOYO, font=FUENTE_PEQUENA).grid(
            row=0, column=1, sticky="w", padx=(10, 0)
        )
        self.entrada_sistema = ttk.Entry(formulario, font=FUENTE)
        self.entrada_tipo = ttk.Entry(formulario, font=FUENTE)
        self.entrada_sistema.grid(row=1, column=0, sticky="we")
        self.entrada_tipo.grid(row=1, column=1, sticky="we", padx=(10, 0))
        self.boton_buscar = ttk.Button(formulario, text="Buscar", command=self.buscar)
        self.boton_buscar.grid(row=1, column=2, padx=(10, 0))
        self.entrada_sistema.bind("<Return>", lambda _e: self.buscar())
        self.entrada_tipo.bind("<Return>", lambda _e: self.buscar())

        # 2) Atajos para la demo: los tres casos del G2
        atajos = tk.Frame(self, bg=FONDO)
        atajos.pack(fill="x", pady=(10, 0))
        _etiqueta(atajos, "Casos del G2:", fg=APOYO, font=FUENTE_PEQUENA).pack(side="left")
        for titulo, comando in (
            ("1 · Con coincidencia", self.caso_1),
            ("2 · Sin coincidencia", self.caso_2),
            ("3 · Horas incompletas", self.caso_3),
        ):
            ttk.Button(atajos, text=titulo, command=comando).pack(side="left", padx=(8, 0))

        # 3) Referencia elegida (a la derecha, qué datos se están usando)
        fila_ref = tk.Frame(self, bg=FONDO)
        fila_ref.pack(fill="x", pady=(14, 2))
        _etiqueta(fila_ref, "Proyecto de referencia", fg=APOYO, font=FUENTE_PEQUENA).pack(side="left")
        self.datos_en_uso = tk.StringVar(value="")
        _etiqueta(fila_ref, variable=self.datos_en_uso, fg=APOYO, font=FUENTE_PEQUENA, anchor="e").pack(side="right")
        self.lista = tk.Listbox(
            self, height=2, exportselection=False, font=FUENTE, bg="white", fg=TINTA,
            highlightthickness=1, highlightbackground="#d8d4c8", selectbackground="#d9e2f3", selectforeground=TINTA,
        )
        self.lista.pack(fill="x")
        self.lista.bind("<<ListboxSelect>>", lambda _e: self.proponer())

        # 4) Propuesta
        _etiqueta(self, "Propuesta de desglose", fg=APOYO, font=FUENTE_PEQUENA).pack(fill="x", pady=(14, 2))
        self.tabla = ttk.Treeview(self, columns=("horas", "origen"), show="tree headings", height=7)
        self.tabla.heading("#0", text="Épica · tarea · subtarea")
        self.tabla.heading("horas", text="Horas")
        self.tabla.heading("origen", text="De dónde sale la cifra")
        self.tabla.column("#0", width=300)
        self.tabla.column("horas", width=90, anchor="e")
        self.tabla.column("origen", width=300)
        self.tabla.tag_configure("subtarea", foreground=APOYO)
        self.tabla.tag_configure("sindatos", foreground=SIN_DATOS)
        self.tabla.pack(fill="both", expand=True)

        # 5) Total y avisos: siempre visibles
        self.total = tk.StringVar(value="")
        _etiqueta(self, variable=self.total, font=FUENTE_TOTAL).pack(fill="x", pady=(10, 0))

        self.avisos = tk.StringVar(value="")
        self._caja_avisos = tk.Label(
            self, textvariable=self.avisos, bg=AVISO_FONDO, fg=AVISO_TINTA, font=FUENTE_PEQUENA,
            justify="left", anchor="w", wraplength=780, padx=10, pady=6,
        )

        self.mensaje = tk.StringVar(value="Escribe un sistema y un tipo de trabajo y pulsa «Buscar».")
        self._etiqueta_mensaje = _etiqueta(self, variable=self.mensaje, fg=APOYO, justify="left", wraplength=780)
        self._etiqueta_mensaje.pack(fill="x", pady=(6, 0))
        self._mostrar_datos_en_uso("histórico de prueba")

    # ---------- auxiliares ----------
    def _mostrar_datos_en_uso(self, nombre: str) -> None:
        self.datos_en_uso.set(f"Datos: {nombre} (ficticios)")

    def _limpiar_resultado(self) -> None:
        self.tabla.delete(*self.tabla.get_children())
        self.total.set("")
        self.avisos.set("")
        self._caja_avisos.pack_forget()

    def _rellenar(self, sistema: str, tipo: str) -> None:
        for entrada, texto in ((self.entrada_sistema, sistema), (self.entrada_tipo, tipo)):
            entrada.delete(0, "end")
            entrada.insert(0, texto)

    # ---------- atajos de la demo ----------
    def caso_1(self) -> None:
        self._servicio = ServicioEstimacion(historico_de_prueba())
        self._mostrar_datos_en_uso("histórico de prueba")
        self._rellenar("Facturación", "Integración")
        self.buscar()

    def caso_2(self) -> None:
        self._servicio = ServicioEstimacion(historico_de_prueba())
        self._mostrar_datos_en_uso("histórico de prueba")
        self._rellenar("Nómina", "Integración")
        self.buscar()

    def caso_3(self) -> None:
        self._servicio = ServicioEstimacion(historico_con_horas_incompletas())
        self._mostrar_datos_en_uso("histórico con horas incompletas")
        self._rellenar("Facturación", "Integración")
        self.buscar()

    # ---------- acciones ----------
    def buscar(self) -> None:
        sistema = self.entrada_sistema.get()
        tipo = self.entrada_tipo.get()
        self._coincidencias = self._servicio.buscar_referencias(sistema, tipo)
        self.lista.delete(0, "end")
        self._limpiar_resultado()

        if not self._coincidencias:
            # Regla del G2: sin coincidencia no hay propuesta ni total inventado.
            self.mensaje.set("No hay proyectos de referencia con ese sistema y tipo. No se genera propuesta.")
            return

        for coincidencia in self._coincidencias:
            self.lista.insert("end", self._servicio.nombre_proyecto(coincidencia.posicion))
        self.lista.selection_set(0)
        self.mensaje.set(f"{len(self._coincidencias)} referencia(s) encontrada(s).")
        self.proponer()

    def proponer(self) -> None:
        seleccion = self.lista.curselection()
        if not seleccion:
            return
        propuesta = self._servicio.proponer(
            self.entrada_sistema.get(), self.entrada_tipo.get(), seleccion[0]
        )
        self._limpiar_resultado()
        if propuesta is None:
            return

        padre_por_epica = {}
        for linea in propuesta.lineas:
            if linea.epica not in padre_por_epica:
                padre_por_epica[linea.epica] = self.tabla.insert("", "end", text=linea.epica, open=True)
            sin_datos = linea.horas is None
            texto_horas = "sin datos" if sin_datos else f"{linea.horas:g} h"
            origen = f"{linea.origen.proyecto} › {linea.origen.epica} › {linea.origen.tarea}"
            etiquetas = ("sindatos",) if sin_datos else ()
            if linea.nivel is Nivel.TAREA:
                self._ultima_tarea = self.tabla.insert(
                    padre_por_epica[linea.epica], "end", text=linea.nombre,
                    values=(texto_horas, origen), tags=etiquetas, open=True,
                )
            else:
                self.tabla.insert(
                    self._ultima_tarea, "end", text=f"{linea.nombre}  (incluida en la tarea)",
                    values=(texto_horas, origen), tags=("subtarea",) + etiquetas,
                )

        etiqueta = "Total parcial" if propuesta.total_parcial else "Total"
        self.total.set(f"{etiqueta}: {propuesta.total_horas:g} h")
        self.avisos.set("\n".join(propuesta.avisos()))
        self._caja_avisos.pack(fill="x", before=self._etiqueta_mensaje, pady=(4, 0))


def main() -> None:
    raiz = tk.Tk()
    raiz.title("Estimación de esfuerzo · Proyecto 1 (Sprint 1)")
    raiz.configure(bg=FONDO)
    raiz.geometry("860x760")
    raiz.minsize(760, 680)
    VentanaEstimacion(raiz, ServicioEstimacion(historico_de_prueba()))
    raiz.mainloop()


if __name__ == "__main__":
    main()
