from agendalo.clinica import ERROR_DNI_REPETIDO
from agendalo.excepciones import DatoInvalidoError, RegistroDuplicadoError
from agendalo.paciente import Paciente
from agendalo.validaciones import validar_dni, validar_fecha_nacimiento, validar_nombre, validar_telefono


def pantalla_registrar_paciente(clinica):
    """Pide los datos del paciente, uno por uno, y lo registra en la clínica."""
    print("===== REGISTRAR PACIENTE =====")

    while True:
        try:
            dni = validar_dni(input("DNI (8 dígitos): "))
            if clinica.buscar_paciente(dni) is not None:
                raise RegistroDuplicadoError(ERROR_DNI_REPETIDO)
            break
        except DatoInvalidoError as error:
            print(error)
        except RegistroDuplicadoError as error:
            print(error)

    while True:
        try:
            nombres = validar_nombre(input("Nombres: "))
            break
        except ValueError as error:
            print(error)

    while True:
        try:
            apellidos = validar_nombre(input("Apellidos: "))
            break
        except ValueError as error:
            print(error)

    while True:
        try:
            telefono = validar_telefono(input("Teléfono (9 dígitos): "))
            break
        except ValueError as error:
            print(error)

    while True:
        try:
            fecha_nacimiento = validar_fecha_nacimiento(input("Fecha de nacimiento (DD/MM/AAAA): "))
            break
        except ValueError as error:
            print(error)

    try:
        paciente = Paciente(dni, nombres, apellidos, telefono, fecha_nacimiento)
        clinica.registrar_paciente(paciente)
    except DatoInvalidoError as error:
        print(error)
    except RegistroDuplicadoError as error:
        print(error)
    else:
        print(f">> Paciente registrado: {paciente.describir()}")
    finally:
        input("Presione Enter para volver al menú.")
