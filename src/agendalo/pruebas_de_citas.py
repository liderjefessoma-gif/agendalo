from datetime import datetime, time

from agendalo.cita import ATENDIDA, CANCELADA
from agendalo.clinica import ERROR_HORARIO_OCUPADO, ERROR_PACIENTE_OCUPADO
from agendalo.hu03.datos_ejemplo import proximo_martes


def mostrar_pruebas(clinica):
    """Prueba las reglas de estado de las citas que no dependen de una sola historia."""
    print("===== ESTADOS DE LAS CITAS: PRUEBAS DE DOMINIO =====")
    martes = proximo_martes()
    luz = clinica.buscar_paciente("48888888")
    jorge = clinica.buscar_paciente("41234567")
    carmen = clinica.buscar_medico("072345")
    ana_rios = clinica.buscar_medico("061234")

    print("----- Una cita Atendida sigue bloqueando su horario -----")
    cita = clinica.reservar_cita(luz, carmen, datetime.combine(martes, time(17, 0)))
    cita.atender()
    print(f"{cita.codigo} de Luz con la Dra. Carmen a las 17:00, marcada como {cita.estado}.")

    print("Jorge con la Dra. Carmen a las 17:00:")
    try:
        clinica.reservar_cita(jorge, carmen, datetime.combine(martes, time(17, 0)))
    except ValueError as error:
        print(error)

    print("Luz con la Dra. Ana Ríos a las 17:00:")
    try:
        clinica.reservar_cita(luz, ana_rios, datetime.combine(martes, time(17, 0)))
    except ValueError as error:
        print(error)

    print("----- Transiciones de estado -----")
    print(f"{cita.codigo} Atendida no se puede cancelar:")
    try:
        cita.cancelar()
    except ValueError as error:
        print(error)

    print(f"{cita.codigo} Atendida no se puede reprogramar:")
    try:
        cita.reprogramar(datetime.combine(martes, time(18, 0)))
    except ValueError as error:
        print(error)

    print(f"{cita.codigo} Atendida no se puede atender otra vez:")
    try:
        cita.atender()
    except ValueError as error:
        print(error)

    cancelada = clinica.buscar_cita("C0003")
    print(f"{cancelada.codigo} {cancelada.estado} no se puede atender:")
    try:
        cancelada.atender()
    except ValueError as error:
        print(error)

    print(f"El estado de {cita.codigo} no se cambia por fuera de la clase:")
    try:
        cita.estado = CANCELADA
    except AttributeError:
        print(f">> Error: el estado es de solo lectura. Sigue siendo {cita.estado}.")

    print(f"La fecha de {cita.codigo} no se cambia por fuera de la clase:")
    try:
        cita.fecha_hora = datetime.combine(martes, time(18, 0))
    except AttributeError:
        print(f">> Error: la fecha es de solo lectura; solo cambia con reprogramar(). Sigue siendo {cita.fecha_hora.strftime('%H:%M')}.")
