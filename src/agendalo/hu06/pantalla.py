from agendalo.clinica import ERROR_PACIENTE_NO_ENCONTRADO, ERROR_SIN_CITAS
from agendalo.validaciones import validar_dni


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


def pantalla_historial_paciente(clinica):
    """Pide el DNI de un paciente y muestra su historial de citas. Solo está en el menú del médico."""
    print("===== HISTORIAL DEL PACIENTE =====")

    while True:
        try:
            dni = validar_dni(input("DNI del paciente: "))
            paciente = clinica.buscar_paciente(dni)
            if paciente is not None:
                break
            print(ERROR_PACIENTE_NO_ENCONTRADO)
        except ValueError as error:
            print(error)

    mostrar_historial(clinica, paciente)
    input("Presione Enter para volver al menú.")
