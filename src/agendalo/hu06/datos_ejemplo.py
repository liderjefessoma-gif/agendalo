from datetime import date, datetime, time

from agendalo.clinica import ERROR_PACIENTE_NO_ENCONTRADO, ERROR_SIN_COINCIDENCIAS
from agendalo.hu03.datos_ejemplo import proximo_martes
from agendalo.hu06.pantalla import mostrar_historial
from agendalo.paciente import Paciente
from agendalo.validaciones import validar_dni


def cargar_datos_ejemplo(clinica):
    """Registra una paciente sin citas y un segundo Quispe para probar la búsqueda por nombre, sin mostrar nada."""
    rosa = Paciente("47777777", "Rosa", "Lara Díaz", "955555555", date(2001, 6, 30))
    clinica.registrar_paciente(rosa)

    pedro = Paciente("43333333", "Pedro", "Quispe Lara", "933333333", date(1978, 10, 5))
    clinica.registrar_paciente(pedro)


def mostrar_pruebas(clinica):
    """Muestra un historial válido y un caso rechazado por cada regla de HU06."""
    print("===== HU06 CONSULTAR HISTORIAL DEL PACIENTE: DATOS DE EJEMPLO =====")

    print("----- Historial válido -----")
    ana_maria = clinica.buscar_paciente("45678912")
    luis = clinica.buscar_medico("054321")
    cita = clinica.reservar_cita(ana_maria, luis, datetime.combine(proximo_martes(), time(8, 0)))
    print(f"Se reserva {cita.codigo} a las 08:00, después de las otras citas; el historial la muestra primero.")
    print("DNI 45678912:")
    mostrar_historial(clinica, ana_maria)

    print("----- Casos rechazados -----")

    print("DNI con 4 dígitos:")
    try:
        validar_dni("4567")
    except ValueError as error:
        print(error)

    print("DNI no registrado (99999999):")
    if clinica.buscar_paciente("99999999") is None:
        print(ERROR_PACIENTE_NO_ENCONTRADO)

    print("DNI 47777777, paciente sin citas:")
    mostrar_historial(clinica, clinica.buscar_paciente("47777777"))

    print("----- Búsqueda por nombre -----")
    print("Nombre \"salas\" (un resultado):")
    for paciente in clinica.buscar_pacientes_por_nombre("salas"):
        print(f"- {paciente.describir()}")

    print("Nombre \"QUISPE\" (varios resultados, sin distinguir mayúsculas):")
    for paciente in clinica.buscar_pacientes_por_nombre("QUISPE"):
        print(f"- {paciente.describir()}")

    print("Nombre \"Gómez\" (ningún resultado):")
    if len(clinica.buscar_pacientes_por_nombre("Gómez")) == 0:
        print(ERROR_SIN_COINCIDENCIAS)
