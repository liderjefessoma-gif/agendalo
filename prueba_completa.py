import unittest
import sys
from datetime import date, timedelta, time

from sistema_gestion_clinica import SistemaClinica, Cita


import unittest
import sys
from datetime import date, timedelta

# =========================== PRUEBAS AUTOMÁTICAS ===========================
class PruebasSistemaClinica(unittest.TestCase):
    def setUp(self):
        self.s = SistemaClinica()
        self.s.registrar_paciente("12345678", "Ana María", "Quispe Rojas",
                                  "956123478", "22/07/1988")
        self.s.registrar_medico("054321", "Luis", "Fernández Soto", "Cardiología",
                                "L M X J V", "08:00", "13:00")
        # 10/12/2026 es jueves; la fecha se calcula relativamente para no usar
        # una fecha pasada al ejecutar las pruebas en otro momento.
        self.fecha_laboral = date.today() + timedelta(days=(3 - date.today().weekday()) % 7)
        if self.fecha_laboral < date.today():
            self.fecha_laboral += timedelta(days=7)

    def test_hu01_registro_y_dni_duplicado(self):
        self.assertIn("12345678", self.s.pacientes)
        with self.assertRaisesRegex(ValueError, "ya está registrado"):
            self.s.registrar_paciente("12345678", "Otro", "Paciente", "987654321", "01/01/1990")

    def test_hu02_registro_medico_y_cmp_duplicado(self):
        self.assertIn("054321", self.s.medicos)
        with self.assertRaisesRegex(ValueError, "CMP ya está registrado"):
            self.s.registrar_medico("054321", "Otro", "Médico", "Pediatría", "L", "09:00", "12:00")

    def test_hu03_reserva_y_bloqueo_de_cruce(self):
        cita = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        self.assertEqual(cita.estado, "Reservada")
        with self.assertRaisesRegex(ValueError, "Horario ocupado"):
            self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")

    def test_hu04_reprogramacion(self):
        cita = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        nueva = self.fecha_laboral + timedelta(days=1)
        # Buscar siguiente día de atención (viernes).
        if not self.s.medico_atiende(self.s.medicos["054321"], nueva):
            nueva += timedelta(days=1)
        self.s.reprogramar_cita(cita.codigo, nueva, "10:00")
        self.assertEqual(cita.fecha, nueva)
        self.assertEqual(cita.hora, time(10, 0))

    def test_hu05_cancelacion_libera_horario(self):
        cita = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        self.s.cancelar_cita(cita.codigo)
        self.assertEqual(cita.estado, "Cancelada")
        # La cita queda almacenada, pero su bloque puede reservarse de nuevo.
        otra = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        self.assertNotEqual(cita.codigo, otra.codigo)

    def test_hu06_historial_solo_medico(self):
        self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        paciente, citas, resumen = self.s.consultar_historial("12345678", "Médico")
        self.assertEqual(paciente.dni, "12345678")
        self.assertEqual(resumen["Total"], 1)
        with self.assertRaises(PermissionError):
            self.s.consultar_historial("12345678", "Admisión")

    def test_hu07_ocupacion(self):
        # Agenda de 5 h en cada día laborable del periodo, y una cita de 0.5 h.
        self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        resultados, disponibles, reservadas, ocupacion = self.s.calcular_ocupacion(
            self.fecha_laboral, self.fecha_laboral
        )
        self.assertAlmostEqual(disponibles, 5.0)
        self.assertAlmostEqual(reservadas, 0.5)
        self.assertAlmostEqual(ocupacion, 10.0)
        self.assertEqual(len(resultados), 1)

    def test_hu07_resultado_de_referencia_del_tb1(self):
        # Reproduce los datos de ejemplo de P07 (TB1, págs. 14-16 y 22).
        demo = SistemaClinica()
        demo.registrar_medico("054321", "Luis", "Fernández Soto", "Cardiología",
                              "L M X J V", "08:00", "13:00")
        demo.registrar_medico("065432", "Carmen", "Ruiz Paz", "Medicina general",
                              "L M X", "14:00", "18:00")
        inicio = date(2026, 11, 23)
        for n in range(30):
            dia = inicio + timedelta(days=n % 5)
            demo.citas[f"L{n:03d}"] = Cita(f"L{n:03d}", "12345678", "054321",
                                             dia, time(8, 0), "Reservada")
        for n in range(20):
            dia = inicio + timedelta(days=n % 3)
            estado = "Atendida" if n % 2 == 0 else "Reservada"
            demo.citas[f"C{n:03d}"] = Cita(f"C{n:03d}", "12345678", "065432",
                                             dia, time(14, 0), estado)
        demo.citas["CANCELADA"] = Cita("CANCELADA", "12345678", "054321",
                                      date(2026, 11, 24), time(8, 0), "Cancelada")
        filas, disp, res, ocup = demo.calcular_ocupacion(
            inicio, date(2026, 11, 29)
        )
        self.assertAlmostEqual(filas[0]["disponibles"], 25.0)
        self.assertAlmostEqual(filas[0]["reservadas"], 15.0)
        self.assertAlmostEqual(filas[0]["ocupacion"], 60.0)
        self.assertAlmostEqual(filas[1]["disponibles"], 12.0)
        self.assertAlmostEqual(filas[1]["reservadas"], 10.0)
        self.assertAlmostEqual(filas[1]["ocupacion"], 100 * 10 / 12)
        self.assertAlmostEqual(disp, 37.0)
        self.assertAlmostEqual(res, 25.0)
        self.assertAlmostEqual(ocup, 100 * 25 / 37)

    def test_no_permite_fecha_pasada(self):
        ayer = date.today() - timedelta(days=1)
        with self.assertRaisesRegex(ValueError, "fecha ya pasó"):
            self.s.reservar_cita("12345678", "054321", ayer, "09:00")


def ejecutar_pruebas() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PruebasSistemaClinica)
    resultado = unittest.TextTestRunner(verbosity=2).run(suite)
    if not resultado.wasSuccessful():
        raise SystemExit(1)

if __name__ == "__main__":
    ejecutar_pruebas()
