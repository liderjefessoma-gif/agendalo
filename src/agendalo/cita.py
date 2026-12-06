from agendalo.reportable import Reportable

RESERVADA = "Reservada"
CANCELADA = "Cancelada"
ATENDIDA = "Atendida"


class Cita(Reportable):
    """Una cita de un paciente con un médico, en una fecha y hora.

    Relaciones: se asocia con un médico y un paciente (los usa, pero no es su dueña).
    """

    def __init__(self, codigo, paciente, medico, fecha_hora):
        self.codigo = codigo
        self.paciente = paciente
        self.medico = medico
        self.fecha_hora = fecha_hora
        self.estado = RESERVADA

    def describir(self):
        """Devuelve, por ejemplo: 25/11/2026 09:30 — Dr. Luis Fernández Soto."""
        fecha_y_hora = self.fecha_hora.strftime("%d/%m/%Y %H:%M")
        return f"{fecha_y_hora} — Dr. {self.medico.nombre_completo()}"

    def generar_reporte(self):
        """Devuelve, por ejemplo: Cita C0001 | 25/11/2026 09:30 | Ana María Quispe Rojas | Dr. Luis Fernández Soto | Reservada."""
        fecha_y_hora = self.fecha_hora.strftime("%d/%m/%Y %H:%M")
        paciente = self.paciente.nombre_completo()
        medico = self.medico.nombre_completo()
        return f"Cita {self.codigo} | {fecha_y_hora} | {paciente} | Dr. {medico} | {self.estado}"
