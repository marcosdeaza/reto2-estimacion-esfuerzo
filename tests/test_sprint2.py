"""Pruebas del Sprint 2: carga del CSV, reglas con datos reales, acentos y validación (R5).

El CSV de las pruebas (tests/fixtures/mini_jira.csv) es SINTÉTICO: no contiene datos de UMivale.
La prueba con el CSV real se omite si no está en datos/ (esos datos no están en el repositorio).
"""
import os
import unittest

from estimacion.importar_csv import ErrorCsv, cargar_historico
from estimacion.propuesta import Estado, GeneradorPropuesta, Nivel, PropuestaValidadaError, ServicioEstimacion

MINI = os.path.join(os.path.dirname(__file__), "fixtures", "mini_jira.csv")
REAL = os.path.join(os.path.dirname(__file__), "..", "datos", "reto2_jira_umivale_v1.2.csv")


def _propuesta(sistema="Facturación", tipo="Tarea"):
    servicio = ServicioEstimacion(cargar_historico(MINI)[0])
    return servicio.proponer(sistema, tipo)


class CargaDelCsv(unittest.TestCase):
    def test_carga_proyectos_y_cuenta_lo_importado(self):
        historico, informe = cargar_historico(MINI)
        self.assertEqual(len(historico), 2)
        self.assertEqual(informe.proyectos, 2)
        self.assertEqual(informe.omitidas_no_listo, 1)  # ZZ-10 «En curso» no es referencia

    def test_vacio_es_sin_datos_y_cero_real_es_cero(self):
        propuesta = _propuesta()
        por_clave = {l.origen.clave: l for l in propuesta.lineas if l.nivel is Nivel.TAREA}
        self.assertIsNone(por_clave["ZZ-5"].horas)   # hueco: «sin datos»
        self.assertEqual(por_clave["ZZ-6"].horas, 0.0)  # cero real: se conserva
        self.assertTrue(propuesta.total_parcial)

    def test_dos_tareas_casi_iguales_una_con_horas_y_otra_sin(self):
        propuesta = _propuesta()
        por_clave = {l.origen.clave: l for l in propuesta.lineas if l.nivel is Nivel.TAREA}
        self.assertEqual(por_clave["ZZ-4"].horas, 12.0)
        self.assertIsNone(por_clave["ZZ-5"].horas)

    def test_no_hay_doble_conteo_padre_e_hijas(self):
        propuesta = _propuesta()
        analizar = [l for l in propuesta.lineas if l.nivel is Nivel.TAREA and l.nombre == "Analizar"][0]
        self.assertEqual(analizar.horas, 4.0)  # tiene horas propias: la subtarea de 1,5 h no suma
        revisar = [l for l in propuesta.lineas if l.nombre == "Revisar requisitos"][0]
        self.assertFalse(revisar.suma_al_total)

    def test_tarea_sin_horas_propias_usa_la_suma_de_sus_subtareas(self):
        propuesta = _propuesta()
        padre = [l for l in propuesta.lineas if l.nombre == "Padre sin horas propias"][0]
        self.assertEqual(padre.horas, 5.0)  # 2 + 3
        self.assertTrue(padre.horas_de_subtareas)
        self.assertTrue(any("suma de sus subtareas" in a for a in propuesta.avisos()))

    def test_total_de_la_referencia(self):
        # 4 (Analizar) + 12 + 0 + 5 (suma hijas) + 6 (subtarea API como tarea) + 1 (sin épica); ZZ-5 sin datos
        self.assertEqual(_propuesta().total_horas, 28.0)

    def test_subtarea_de_tipo_api_colgada_de_la_epica_se_trata_como_tarea(self):
        propuesta = _propuesta()
        api = [l for l in propuesta.lineas if l.origen.clave == "ZZ-11"][0]
        self.assertIs(api.nivel, Nivel.TAREA)

    def test_origen_es_la_clave_de_jira(self):
        for linea in _propuesta().lineas:
            self.assertTrue(linea.origen.clave)

    def test_tarea_sin_epica_va_a_sin_epica(self):
        propuesta = _propuesta()
        sin = [l for l in propuesta.lineas if l.origen.clave == "ZZ-12"][0]
        self.assertEqual(sin.epica, "(sin épica)")

    def test_csv_con_columnas_que_faltan_da_error_claro(self):
        ruta = os.path.join(os.path.dirname(__file__), "fixtures", "no_es_jira.csv")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write("a,b\n1,2\n")
        try:
            with self.assertRaises(ErrorCsv):
                cargar_historico(ruta)
        finally:
            os.remove(ruta)

    def test_avisa_siempre_de_horas_posiblemente_sin_registrar(self):
        self.assertTrue(any("inferiores al esfuerzo real" in a for a in _propuesta().avisos()))


class BusquedaSinAcentos(unittest.TestCase):
    def setUp(self):
        self.servicio = ServicioEstimacion(cargar_historico(MINI)[0])

    def test_acentos_y_mayusculas_dan_el_mismo_resultado(self):
        for sistema in ("Facturación", "facturacion", "FACTURACIÓN", "  facturación "):
            self.assertEqual(len(self.servicio.buscar_referencias(sistema, "Tarea")), 1, sistema)
        self.assertEqual(len(self.servicio.buscar_referencias("nomina", "error")), 1)

    def test_sistema_por_contenido_del_nombre_y_tipo_de_elemento(self):
        self.assertEqual(len(self.servicio.buscar_referencias("SYS", "Tarea")), 1)  # solo uno tiene «Tarea»
        self.assertEqual(len(self.servicio.buscar_referencias("SYS", "Error")), 1)

    def test_sin_coincidencia_no_hay_propuesta(self):
        self.assertIsNone(self.servicio.proponer("Facturación", "Historia"))
        self.assertIsNone(self.servicio.proponer("", "Tarea"))


class RevisionYValidacion(unittest.TestCase):
    def test_nace_en_borrador_con_original_guardado(self):
        propuesta = _propuesta()
        self.assertIs(propuesta.estado, Estado.BORRADOR)
        self.assertEqual(propuesta.total_original, propuesta.total_horas)

    def test_editar_horas_recalcula_el_total_y_conserva_la_original(self):
        propuesta = _propuesta()
        antes = propuesta.total_horas
        indice = [i for i, l in enumerate(propuesta.lineas) if l.origen.clave == "ZZ-4"][0]
        propuesta.editar_horas(indice, 20.0)
        self.assertEqual(propuesta.total_horas, antes + 8.0)
        self.assertEqual(propuesta.total_original, antes)
        self.assertTrue(propuesta.lineas[indice].modificada)
        self.assertTrue(any("Propuesta modificada" in a for a in propuesta.avisos()))

    def test_rellenar_una_tarea_sin_datos_quita_el_aviso_de_parcial(self):
        propuesta = _propuesta()
        indice = [i for i, l in enumerate(propuesta.lineas) if l.origen.clave == "ZZ-5"][0]
        propuesta.editar_horas(indice, 3.0)
        self.assertFalse(propuesta.total_parcial)

    def test_validar_bloquea_cambios_y_conserva_original_y_final(self):
        propuesta = _propuesta()
        indice = [i for i, l in enumerate(propuesta.lineas) if l.origen.clave == "ZZ-4"][0]
        propuesta.editar_horas(indice, 10.0)
        propuesta.validar()
        self.assertIs(propuesta.estado, Estado.VALIDADA)
        with self.assertRaises(PropuestaValidadaError):
            propuesta.editar_horas(indice, 1.0)
        self.assertEqual(propuesta.total_original, propuesta.total_horas + 2.0)

    def test_horas_negativas_no_se_aceptan(self):
        with self.assertRaises(ValueError):
            _propuesta().editar_horas(0, -1.0)


class InterfazSprint2(unittest.TestCase):
    def setUp(self):
        try:
            import tkinter as tk

            self.raiz = tk.Tk()
        except Exception as error:
            self.skipTest(f"No se puede crear una ventana tkinter: {error}")
        self.raiz.withdraw()
        from app.interfaz import VentanaEstimacion
        from estimacion.datos_prueba import historico_de_prueba

        self.ventana = VentanaEstimacion(self.raiz, ServicioEstimacion(historico_de_prueba()))

    def tearDown(self):
        if hasattr(self, "raiz"):
            self.raiz.destroy()

    def test_cargar_csv_buscar_editar_y_validar(self):
        v = self.ventana
        v.cargar_csv(MINI)
        self.assertIn("CSV cargado", v.mensaje.get())
        v.entrada_sistema.insert(0, "facturacion")
        v.entrada_tipo.insert(0, "Tarea")
        v.buscar()
        self.assertEqual(v.total.get(), "Total parcial: 28 h")
        self.assertEqual(v.estado.get(), "Estado: Borrador")
        v.editar_linea([i for i, l in enumerate(v._propuesta.lineas) if l.origen.clave == "ZZ-5"][0], "2")
        self.assertEqual(v.total.get(), "Total: 30 h")
        v.validar()
        self.assertEqual(v.estado.get(), "Estado: Validada")
        v.editar_linea(0, "99")
        self.assertIn("validada", v.mensaje.get())
        self.assertEqual(v.total.get(), "Total: 30 h")

    def test_texto_no_numerico_no_cambia_nada(self):
        v = self.ventana
        v.entrada_sistema.insert(0, "Facturación")
        v.entrada_tipo.insert(0, "Integración")
        v.buscar()
        v.editar_linea(0, "abc")
        self.assertEqual(v.total.get(), "Total: 16 h")


@unittest.skipUnless(os.path.exists(REAL), "El CSV real no está en datos/ (no se publica)")
class ConElCsvReal(unittest.TestCase):
    def test_coincide_con_el_leeme_de_umivale(self):
        historico, informe = cargar_historico(REAL)
        self.assertEqual(informe.filas, 1682)
        self.assertEqual(informe.proyectos, 9)
        self.assertEqual(len(historico), 9)

    def test_buscar_por_prefijo_y_tipo_devuelve_proyectos(self):
        servicio = ServicioEstimacion(cargar_historico(REAL)[0])
        self.assertGreaterEqual(len(servicio.buscar_referencias("TIRO", "Tarea")), 4)
        propuesta = servicio.proponer("X-CATA Incendios", "Tarea")
        self.assertIsNotNone(propuesta)
        self.assertTrue(any(l.horas is None for l in propuesta.lineas))  # hay tareas «sin datos»


if __name__ == "__main__":
    unittest.main()
