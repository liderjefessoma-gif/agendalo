from agendalo.clinica import ERROR_PACIENTE_NO_ENCONTRADO, ERROR_SIN_CITAS, ERROR_SIN_COINCIDENCIAS
from agendalo.hu03.pantalla import ERROR_OPCION_LISTA
from agendalo.validaciones import validar_dni, validar_nombre


def mostrar_historial(clinica, paciente):
    """Muestra el nombre y la edad del paciente, sus citas de la más antigua a la más reciente y el resumen."""
    print(f">> Paciente: {paciente.nombre_completo()} — {paciente.edad()} años")

    historial = clinica.historial_del_paciente(paciente)
    if len(historial) == 0:
        print(ERROR_SIN_CITAS)
        return

    print(f"{'Fecha':<12}{'Hora':<7}{'Médico':<25}{'Especialidad':<18}Estado")
    for cita in historial:
        fecha = cita.fecha_hora.strftime("%d/%m/%Y")
        hora = cita.fecha_hora.strftime("%H:%M")
        medico = cita.medico.nombre_completo()
        print(f"{fecha:<12}{hora:<7}{medico:<25}{cita.medico.especialidad:<18}{cita.estado}")

    print(f"Total de citas: {len(historial)}")

    resumen = clinica.resumen_del_historial(paciente)
    print(
        f"Resumen: {resumen['total']} citas | Reservadas: {resumen['reservadas']} | "
        f"Atendidas: {resumen['atendidas']} | Canceladas: {resumen['canceladas']}"
    )
    print(f"Tasa de cancelación: {resumen['tasa_cancelacion']:.1f} %")


def elegir_paciente(pacientes):
    """Muestra los pacientes encontrados, numerados, y devuelve el que el usuario elija."""
    print("Pacientes encontrados:")
    numero = 1
    for paciente in pacientes:
        print(f"  {numero}. {paciente.describir()}")
        numero = numero + 1

    while True:
        texto = input("Elija el número del paciente: ").strip()
        if texto.isdigit() and int(texto) >= 1 and int(texto) <= len(pacientes):
            return pacientes[int(texto) - 1]
        print(ERROR_OPCION_LISTA)


def pedir_paciente(clinica):
    """Pide el DNI (8 dígitos) o parte del nombre del paciente, hasta encontrar uno, y lo devuelve."""
    while True:
        try:
            texto = input("DNI o nombre del paciente: ").strip()
            if texto.isdigit():
                paciente = clinica.buscar_paciente(validar_dni(texto))
                if paciente is not None:
                    return paciente
                print(ERROR_PACIENTE_NO_ENCONTRADO)
            else:
                encontrados = clinica.buscar_pacientes_por_nombre(validar_nombre(texto))
                if len(encontrados) == 1:
                    return encontrados[0]
                if len(encontrados) > 1:
                    return elegir_paciente(encontrados)
                print(ERROR_SIN_COINCIDENCIAS)
        except ValueError as error:
            print(error)


def pantalla_historial_paciente(clinica):
    """Pide el DNI o el nombre de un paciente y muestra su historial de citas. Solo está en el menú del médico."""
    print("===== HISTORIAL DEL PACIENTE =====")

    paciente = pedir_paciente(clinica)
    mostrar_historial(clinica, paciente)
    input("Presione Enter para volver al menú.")
