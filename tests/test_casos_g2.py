"""Pruebas de los tres casos del G2 y de las reglas de búsqueda.

Ejecutar desde la carpeta del repositorio:
    python -m unittest discover -s tests -t . -v
"""
import unittest

from estimacion.datos_prueba import historico_con_horas_incompletas, historico_de_prueba
from estimacion.historico import Historico
from estimacion.modelo import Epica, Proyecto, Tarea
from estimacion.propuesta import Nivel, ServicioEstimacion


class CasosG2(unittest.TestCase):
    def test_caso1_con_coincidencia_total_16_horas(self):
        propuesta = ServicioEstimacion(historico_de_prueba()).proponer("Facturación", "Integración")
        self.assertIsNotNone(propuesta)
        self.assertEqual(propuesta.proyecto_referencia, "Proyecto A")
        self.assertEqual(propuesta.total_horas, 16.0)  # 4 + 12; la subtarea de 1,5 h NO se suma
        self.assertFalse(propuesta.total_parcial)

    def test_subtarea_aparece_pero_no_suma(self):
        propuesta = ServicioEstimacion(historico_de_prueba()).proponer("Facturación", "Integración")
        subtareas = [l for l in propuesta.lineas if l.nivel is Nivel.SUBTAREA]
        self.assertEqual(len(subtareas), 1)
        self.assertEqual(subtareas[0].nombre, "Revisar requisitos")
        self.assertFalse(subtareas[0].suma_al_total)

    def test_cada_linea_indica_su_origen(self):
        propuesta = ServicioEstimacion(historico_de_prueba()).proponer("Facturación", "Integración")
        for linea in propuesta.lineas:
            self.assertEqual(linea.origen.proyecto, "Proyecto A")
            self.assertEqual(linea.origen.epica, "Integración")
            self.assertTrue(linea.origen.tarea)

    def test_caso2_sin_coincidencia_no_hay_propuesta(self):
        servicio = ServicioEstimacion(historico_de_prueba())
        self.assertIsNone(servicio.proponer("Nómina", "Integración"))  # el caso del G2
        self.assertIsNone(servicio.proponer("Facturación", "Mantenimiento"))
        self.assertIsNone(servicio.proponer("Sistema que no existe", "Integración"))

    def test_caso3_horas_incompletas_total_parcial_de_4(self):
        propuesta = ServicioEstimacion(historico_con_horas_incompletas()).proponer("Facturación", "Integración")
        self.assertEqual(propuesta.total_horas, 4.0)  # «sin datos» no cuenta como 0
        self.assertTrue(propuesta.total_parcial)
        self.assertEqual(propuesta.tareas_sin_horas, 1)
        sin_datos = [l for l in propuesta.lineas if l.nivel is Nivel.TAREA and l.horas is None]
        self.assertEqual([l.nombre for l in sin_datos], ["Implementar"])
        self.assertTrue(any("Total parcial" in aviso for aviso in propuesta.avisos()))

    def test_aviso_de_metodo_de_prueba_siempre_presente(self):
        propuesta = ServicioEstimacion(historico_de_prueba()).proponer("Facturación", "Integración")
        self.assertTrue(any("no una predicción validada" in aviso for aviso in propuesta.avisos()))


class ReglasDeBusqueda(unittest.TestCase):
    def setUp(self):
        self.historico = historico_de_prueba()

    def test_exige_sistema_y_tipo(self):
        self.assertEqual(len(self.historico.buscar("Facturación", "Integración")), 1)
        self.assertEqual(self.historico.buscar("Facturación", "Mantenimiento"), [])
        self.assertEqual(self.historico.buscar("Nómina", "Integración"), [])

    def test_ignora_mayusculas_y_espacios_de_los_extremos(self):
        self.assertEqual(len(self.historico.buscar("  FACTURACIÓN ", "integración")), 1)

    def test_texto_vacio_no_coincide(self):
        self.assertEqual(self.historico.buscar("", ""), [])

    def test_varias_coincidencias_se_devuelven_todas(self):
        historico = Historico()
        for nombre in ("X1", "X2"):
            historico.agregar(
                Proyecto(nombre, "Contabilidad", "Alta").agregar_epica(Epica("E").agregar_tarea(Tarea("T", 1.0)))
            )
        coincidencias = historico.buscar("Contabilidad", "Alta")
        self.assertEqual([c.posicion for c in coincidencias], [0, 1])
        servicio = ServicioEstimacion(historico)
        self.assertEqual(servicio.proponer("Contabilidad", "Alta", 1).proyecto_referencia, "X2")
        self.assertIsNone(servicio.proponer("Contabilidad", "Alta", 2))


class InterfazSinPantalla(unittest.TestCase):
    """Comprueba que la ventana muestra lo mismo que la lógica. Se omite si no hay pantalla."""

    def setUp(self):
        try:
            import tkinter as tk

            self.raiz = tk.Tk()
        except Exception as error:  # sin display o sin tkinter
            self.skipTest(f"No se puede crear una ventana tkinter: {error}")
        self.raiz.withdraw()
        from app.interfaz import VentanaEstimacion

        self.ventana = VentanaEstimacion(self.raiz, ServicioEstimacion(historico_de_prueba()))

    def tearDown(self):
        if hasattr(self, "raiz"):
            self.raiz.destroy()

    def test_busqueda_con_resultado_muestra_total_y_aviso(self):
        self.ventana.entrada_sistema.insert(0, "Facturación")
        self.ventana.entrada_tipo.insert(0, "Integración")
        self.ventana.buscar()
        self.assertEqual(self.ventana.total.get(), "Total: 16 h")
        self.assertIn("no una predicción validada", self.ventana.avisos.get())

    def test_busqueda_sin_resultado_no_muestra_total(self):
        self.ventana.entrada_sistema.insert(0, "Nómina")
        self.ventana.entrada_tipo.insert(0, "Integración")
        self.ventana.buscar()
        self.assertEqual(self.ventana.total.get(), "")
        self.assertEqual(self.ventana.tabla.get_children(), ())
        self.assertIn("No se genera propuesta", self.ventana.mensaje.get())


if __name__ == "__main__":
    unittest.main()
