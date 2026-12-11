from datetime import date

from agendalo.excepciones import DatoInvalidoError
from agendalo.persona import Persona


class Paciente(Persona):
    """Un paciente de la clínica, con su DNI y sus datos de contacto."""

    def __init__(self, dni, nombres, apellidos, telefono, fecha_nacimiento):
        super().__init__(nombres, apellidos)
        self.__dni = dni
        self.__telefono = telefono
        self.__fecha_nacimiento = fecha_nacimiento
        self.validar()

    @property
    def dni(self):
        """Devuelve el DNI. Es de solo lectura: no cambia después del registro."""
        return self.__dni

    @property
    def telefono(self):
        """Devuelve el teléfono del paciente."""
        return self.__telefono

    @property
    def fecha_nacimiento(self):
        """Devuelve la fecha de nacimiento del paciente."""
        return self.__fecha_nacimiento

    def describir(self):
        """Devuelve, por ejemplo: Ana María Quispe Rojas (DNI 45678912)."""
        return f"{self.nombre_completo()} (DNI {self.__dni})"

    def validar(self):
        """Reglas del paciente: DNI de 8 dígitos y fecha de nacimiento que no sea futura."""
        if len(self.__dni) != 8 or not self.__dni.isdigit():
            raise DatoInvalidoError(">> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.")
        if self.__fecha_nacimiento > date.today():
            raise DatoInvalidoError(">> Error: la fecha de nacimiento no puede ser futura.")

    def edad(self):
        """Cálculo: años cumplidos a la fecha de hoy."""
        hoy = date.today()
        anios = hoy.year - self.__fecha_nacimiento.year
        if hoy.month < self.__fecha_nacimiento.month:
            anios = anios - 1
        elif hoy.month == self.__fecha_nacimiento.month and hoy.day < self.__fecha_nacimiento.day:
            anios = anios - 1
        return anios
