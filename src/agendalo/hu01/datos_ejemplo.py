from datetime import date

from agendalo.excepciones import AgendaloError
from agendalo.paciente import Paciente
from agendalo.validaciones import validar_dni, validar_fecha_nacimiento, validar_nombre, validar_telefono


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
    """Muestra un registro válido de paciente y un caso rechazado por cada validación de HU01."""
    print("===== HU01 REGISTRAR PACIENTE: DATOS DE EJEMPLO =====")

    print("----- Registro válido -----")
    luz = crear_paciente_ejemplo("48888888", "Luz", "Paredes Ríos", "944444444", "21/07/1998")
    clinica.registrar_paciente(luz)
    print(f">> Paciente registrado: {luz.describir()}")

    print("----- Casos rechazados -----")

    print("DNI con 4 dígitos:")
    try:
        validar_dni("4567")
    except AgendaloError as error:
        print(error)

    print("Nombres vacíos:")
    try:
        validar_nombre("")
    except AgendaloError as error:
        print(error)

    print("Teléfono con 6 dígitos:")
    try:
        validar_telefono("987654")
    except AgendaloError as error:
        print(error)

    print("Fecha de nacimiento 1995-05-05:")
    try:
        validar_fecha_nacimiento("1995-05-05")
    except AgendaloError as error:
        print(error)

    print("Fecha de nacimiento 01/01/2099:")
    try:
        validar_fecha_nacimiento("01/01/2099")
    except AgendaloError as error:
        print(error)

    print("DNI 45678912, ya registrado:")
    try:
        repetido = crear_paciente_ejemplo("45678912", "Ana", "Quispe Rojas", "987654321", "14/03/1990")
        clinica.registrar_paciente(repetido)
    except AgendaloError as error:
        print(error)

    print("Paciente creado sin pasar por la pantalla, con DNI de 7 dígitos:")
    try:
        Paciente("4567891", "Pedro", "Lara Díaz", "933333333", date(2000, 1, 1))
    except AgendaloError as error:
        print(error)

    print("DNI de Luz cambiado después del registro:")
    try:
        luz.dni = "11111111"
    except AttributeError:
        print(f">> Error: el DNI es de solo lectura. Sigue siendo {luz.dni}.")
