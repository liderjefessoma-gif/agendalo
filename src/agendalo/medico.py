from datetime import datetime, timedelta

from agendalo.excepciones import DatoInvalidoError
from agendalo.persona import Persona
from agendalo.reportable import Reportable

ESPECIALIDADES = {
    "1": "Medicina general",
    "2": "Cardiología",
    "3": "Pediatría",
}

DIAS = {
    "L": "Lunes",
    "M": "Martes",
    "X": "Miércoles",
    "J": "Jueves",
    "V": "Viernes",
    "S": "Sábado",
}

LETRAS_DE_LA_SEMANA = ["L", "M", "X", "J", "V", "S", "D"]


class Medico(Persona, Reportable):
    """Un médico de la clínica, con su especialidad y su horario de atención."""

    def __init__(self, cmp, nombres, apellidos, especialidad, dias, hora_inicio, hora_fin):
        super().__init__(nombres, apellidos)
        self.__cmp = cmp
        self.__especialidad = especialidad
        self.__dias = dias
        self.__hora_inicio = hora_inicio
        self.__hora_fin = hora_fin
        self.validar()

    @property
    def cmp(self):
        """Devuelve el CMP. Es de solo lectura: no cambia después del registro."""
        return self.__cmp

    @property
    def especialidad(self):
        """Devuelve la especialidad del médico."""
        return self.__especialidad

    @property
    def dias(self):
        """Devuelve las letras de los días de atención, por ejemplo ["L", "X", "V"]."""
        return self.__dias

    @property
    def hora_inicio(self):
        """Devuelve la hora en que empieza a atender."""
        return self.__hora_inicio

    @property
    def hora_fin(self):
        """Devuelve la hora en que termina de atender."""
        return self.__hora_fin

    def describir(self):
        """Devuelve, por ejemplo: Dr. Luis Fernández Soto — Cardiología."""
        return f"Dr. {self.nombre_completo()} — {self.__especialidad}"

    def validar(self):
        """Reglas del médico: CMP de 6 dígitos, al menos un día y hora de fin mayor que la de inicio."""
        if len(self.__cmp) != 6 or not self.__cmp.isdigit():
            raise DatoInvalidoError(">> Error: el CMP debe tener 6 dígitos numéricos. Intente de nuevo.")
        if len(self.__dias) == 0:
            raise DatoInvalidoError(">> Error: ingrese al menos un día (L M X J V S).")
        if self.__hora_fin <= self.__hora_inicio:
            raise DatoInvalidoError(">> Error: la hora de inicio debe ser menor que la hora de fin.")

    def horas_semanales(self):
        """Cálculo: horas de atención por semana = días de atención × horas de cada día."""
        minutos_inicio = self.__hora_inicio.hour * 60 + self.__hora_inicio.minute
        minutos_fin = self.__hora_fin.hour * 60 + self.__hora_fin.minute
        horas_por_dia = (minutos_fin - minutos_inicio) / 60
        return len(self.__dias) * horas_por_dia

    def generar_reporte(self):
        """Devuelve, por ejemplo: Médico Luis Fernández Soto | Cardiología | 25.0 h por semana."""
        return f"Médico {self.nombre_completo()} | {self.__especialidad} | {self.horas_semanales():.1f} h por semana"

    def horario_en_texto(self):
        """Devuelve, por ejemplo: 08:00 a 13:00."""
        return f"{self.__hora_inicio.strftime('%H:%M')} a {self.__hora_fin.strftime('%H:%M')}"

    def horarios_del_dia(self, fecha):
        """Devuelve las horas de sus bloques de 30 minutos en esa fecha, o una lista vacía si no atiende ese día."""
        letra_del_dia = LETRAS_DE_LA_SEMANA[fecha.weekday()]
        if letra_del_dia not in self.__dias:
            return []

        horarios = []
        bloque = datetime.combine(fecha, self.__hora_inicio)
        fin = datetime.combine(fecha, self.__hora_fin)
        while bloque < fin:
            horarios.append(bloque.time())
            bloque = bloque + timedelta(minutes=30)

        return horarios
