from datetime import date, datetime, time

from agendalo.cita import CANCELADA, RESERVADA
from agendalo.clinica import ERROR_PACIENTE_NO_ENCONTRADO, ERROR_SIN_COINCIDENCIAS
from agendalo.hu03.datos_ejemplo import proximo_martes
from agendalo.hu06.pantalla import mostrar_historial
from agendalo.paciente import Paciente
from agendalo.validaciones import validar_dni
from agendalo.verificacion import verificar


def cargar_datos_ejemplo(clinica):
    """Registra una paciente sin citas y un segundo Quispe para probar la búsqueda por nombre, sin mostrar nada."""
    rosa = Paciente("47777777", "Rosa", "Lara Díaz", "955555555", date(2001, 6, 30))
    clinica.registrar_paciente(rosa)

    pedro = Paciente("43333333", "Pedro", "Quispe Lara", "933333333", date(1978, 10, 5))
    clinica.registrar_paciente(pedro)


def mostrar_pruebas(clinica):
    """Muestra un historial válido, la búsqueda por nombre y un caso rechazado por cada regla de HU06, con verificaciones."""
    print("===== HU06 CONSULTAR HISTORIAL DEL PACIENTE: DATOS DE EJEMPLO =====")

    print("----- Historial válido -----")
    ana_maria = clinica.buscar_paciente("45678912")
    luis = clinica.buscar_medico("054321")
    cita = clinica.reservar_cita(ana_maria, luis, datetime.combine(proximo_martes(), time(8, 0)))
    print(f"Se reserva {cita.codigo} a las 08:00, después de las otras citas; el historial la muestra primero.")
    print("DNI 45678912:")
    mostrar_historial(clinica, ana_maria)

    historial = clinica.historial_del_paciente(ana_maria)
    horas = []
    estados = []
    for cita_del_historial in historial:
        horas.append(cita_del_historial.fecha_hora.strftime("%H:%M"))
        estados.append(cita_del_historial.estado)
    verificar("el historial tiene 3 citas", len(historial), 3)
    verificar("las citas van de la más antigua a la más reciente", horas, ["08:00", "09:00", "15:00"])
    verificar("muestra citas de todos los estados", estados, [RESERVADA, CANCELADA, RESERVADA])

    resumen = clinica.resumen_del_historial(ana_maria)
    verificar("el resumen cuenta 1 cancelada", resumen["canceladas"], 1)
    verificar("la tasa de cancelación es 33.3 %", round(resumen["tasa_cancelacion"], 1), 33.3)

    print("----- Casos rechazados -----")

    print("DNI con 4 dígitos:")
    try:
        validar_dni("4567")
        obtenido = "sin error"
    except ValueError as error:
        obtenido = str(error)
        print(error)
    verificar("el DNI de 4 dígitos se rechaza", obtenido, ">> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.")

    print("DNI no registrado (99999999):")
    if clinica.buscar_paciente("99999999") is None:
        print(ERROR_PACIENTE_NO_ENCONTRADO)
    verificar("el DNI 99999999 no encuentra a nadie", clinica.buscar_paciente("99999999"), None)

    print("DNI 47777777, paciente sin citas:")
    rosa = clinica.buscar_paciente("47777777")
    mostrar_historial(clinica, rosa)
    verificar("Rosa no tiene citas", len(clinica.historial_del_paciente(rosa)), 0)
    verificar("sin citas, la tasa de cancelación es 0", clinica.resumen_del_historial(rosa)["tasa_cancelacion"], 0)

    print("----- Búsqueda por nombre -----")
    print("Nombre \"salas\" (un resultado):")
    encontrados = clinica.buscar_pacientes_por_nombre("salas")
    for paciente in encontrados:
        print(f"- {paciente.describir()}")
    verificar("\"salas\" encuentra a un paciente", len(encontrados), 1)

    print("Nombre \"QUISPE\" (varios resultados, sin distinguir mayúsculas):")
    encontrados = clinica.buscar_pacientes_por_nombre("QUISPE")
    for paciente in encontrados:
        print(f"- {paciente.describir()}")
    verificar("\"QUISPE\" encuentra a dos pacientes", len(encontrados), 2)

    print("Nombre \"Gómez\" (ningún resultado):")
    encontrados = clinica.buscar_pacientes_por_nombre("Gómez")
    if len(encontrados) == 0:
        print(ERROR_SIN_COINCIDENCIAS)
    verificar("\"Gómez\" no encuentra a nadie", len(encontrados), 0)
