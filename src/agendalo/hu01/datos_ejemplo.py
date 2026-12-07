from datetime import date

from agendalo.clinica import ERROR_DNI_REPETIDO
from agendalo.excepciones import AgendaloError
from agendalo.paciente import Paciente
from agendalo.validaciones import validar_dni, validar_fecha_nacimiento, validar_nombre, validar_telefono
from agendalo.verificacion import verificar

ERROR_DNI = ">> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo."


def crear_paciente_ejemplo(dni, nombres, apellidos, telefono, fecha_nacimiento):
    """Valida los datos de un paciente de ejemplo, igual que la pantalla, y devuelve el paciente creado."""
    return Paciente(
        validar_dni(dni),
        validar_nombre(nombres),
        validar_nombre(apellidos),
        validar_telefono(telefono),
        validar_fecha_nacimiento(fecha_nacimiento),
    )


def mostrar_pruebas(clinica):
    """Muestra un registro válido de paciente y un caso rechazado por cada validación de HU01, con verificaciones."""
    print("===== HU01 REGISTRAR PACIENTE: DATOS DE EJEMPLO =====")
    pacientes_antes = len(clinica.pacientes)

    print("----- Registro válido -----")
    luz = crear_paciente_ejemplo("48888888", "Luz", "Paredes Ríos", "944444444", "21/07/1998")
    clinica.registrar_paciente(luz)
    print(f">> Paciente registrado: {luz.describir()}")
    verificar("hay un paciente más en la clínica", len(clinica.pacientes), pacientes_antes + 1)
    verificar("se encuentra a Luz por su DNI", clinica.buscar_paciente("48888888"), luz)

    print("----- Casos rechazados -----")

    print("DNI con 4 dígitos:")
    try:
        validar_dni("4567")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("el DNI de 4 dígitos se rechaza", obtenido, ERROR_DNI)

    print("Nombres vacíos:")
    try:
        validar_nombre("")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("los nombres vacíos se rechazan", obtenido, ">> Error: ingrese nombres y apellidos.")

    print("Teléfono con 6 dígitos:")
    try:
        validar_telefono("987654")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("el teléfono de 6 dígitos se rechaza", obtenido, ">> Error: el teléfono debe tener 9 dígitos numéricos.")

    print("Fecha de nacimiento 1995-05-05:")
    try:
        validar_fecha_nacimiento("1995-05-05")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la fecha mal escrita se rechaza", obtenido, ">> Error: la fecha debe tener el formato DD/MM/AAAA.")

    print("Fecha de nacimiento 01/01/2099:")
    try:
        validar_fecha_nacimiento("01/01/2099")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la fecha futura se rechaza", obtenido, ">> Error: la fecha de nacimiento no puede ser futura.")

    print("DNI 45678912, ya registrado:")
    pacientes_antes = len(clinica.pacientes)
    try:
        repetido = crear_paciente_ejemplo("45678912", "Ana", "Quispe Rojas", "987654321", "14/03/1990")
        clinica.registrar_paciente(repetido)
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("el DNI repetido se rechaza", obtenido, ERROR_DNI_REPETIDO)
    verificar("el DNI repetido no agrega pacientes", len(clinica.pacientes), pacientes_antes)

    print("Paciente creado sin pasar por la pantalla, con DNI de 7 dígitos:")
    try:
        Paciente("4567891", "Pedro", "Lara Díaz", "933333333", date(2000, 1, 1))
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la clase Paciente rechaza el DNI de 7 dígitos", obtenido, ERROR_DNI)

    print("DNI de Luz cambiado después del registro:")
    try:
        luz.dni = "11111111"
        obtenido = "sin error"
    except AttributeError:
        obtenido = "solo lectura"
        print(f">> Error: el DNI es de solo lectura. Sigue siendo {luz.dni}.")
    verificar("el DNI no se puede cambiar", obtenido, "solo lectura")
    verificar("el DNI de Luz sigue igual", luz.dni, "48888888")
