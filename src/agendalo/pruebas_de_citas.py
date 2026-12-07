from datetime import datetime, time

from agendalo.cita import ATENDIDA, CANCELADA, ERROR_TRANSICION_NO_PERMITIDA
from agendalo.clinica import ERROR_HORARIO_OCUPADO, ERROR_PACIENTE_OCUPADO
from agendalo.hu03.datos_ejemplo import proximo_martes
from agendalo.verificacion import verificar


def probar_transicion_rechazada(descripcion, cita, transicion, fecha_hora=None):
    """Intenta una transición no permitida en la cita y verifica que se rechace sin cambiar su estado."""
    estado_antes = cita.estado
    print(f"{descripcion}:")
    try:
        if transicion == "cancelar":
            cita.cancelar()
        elif transicion == "reprogramar":
            cita.reprogramar(fecha_hora)
        else:
            cita.atender()
        obtenido = "sin error"
    except ValueError as error:
        obtenido = str(error)
        print(error)
    verificar(f"se rechaza {transicion} en una cita {estado_antes}", obtenido, ERROR_TRANSICION_NO_PERMITIDA)
    verificar(f"la cita sigue {estado_antes}", cita.estado, estado_antes)


def mostrar_pruebas(clinica):
    """Prueba las reglas de estado de las citas que no dependen de una sola historia, con verificaciones."""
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
    verificar("la cita pasó de Reservada a Atendida", cita.estado, ATENDIDA)
    citas_antes = len(clinica.citas)

    print("Jorge con la Dra. Carmen a las 17:00:")
    try:
        clinica.reservar_cita(jorge, carmen, datetime.combine(martes, time(17, 0)))
        obtenido = "sin error"
    except ValueError as error:
        obtenido = str(error)
        print(error)
    verificar("el horario de una cita Atendida sigue ocupado para el médico", obtenido, ERROR_HORARIO_OCUPADO)

    print("Luz con la Dra. Ana Ríos a las 17:00:")
    try:
        clinica.reservar_cita(luz, ana_rios, datetime.combine(martes, time(17, 0)))
        obtenido = "sin error"
    except ValueError as error:
        obtenido = str(error)
        print(error)
    verificar("el horario de una cita Atendida sigue ocupado para el paciente", obtenido, ERROR_PACIENTE_OCUPADO)
    verificar("los rechazos no agregan citas", len(clinica.citas), citas_antes)

    print("----- Transiciones de estado -----")
    probar_transicion_rechazada(f"{cita.codigo} Atendida no se puede cancelar", cita, "cancelar")
    probar_transicion_rechazada(
        f"{cita.codigo} Atendida no se puede reprogramar", cita, "reprogramar", datetime.combine(martes, time(18, 0))
    )
    probar_transicion_rechazada(f"{cita.codigo} Atendida no se puede atender otra vez", cita, "atender")
    cancelada = clinica.buscar_cita("C0003")
    probar_transicion_rechazada(f"{cancelada.codigo} Cancelada no se puede atender", cancelada, "atender")

    print(f"El estado de {cita.codigo} no se cambia por fuera de la clase:")
    try:
        cita.estado = CANCELADA
        obtenido = "sin error"
    except AttributeError:
        obtenido = "solo lectura"
        print(f">> Error: el estado es de solo lectura. Sigue siendo {cita.estado}.")
    verificar("el estado no se puede asignar directamente", obtenido, "solo lectura")

    print(f"La fecha de {cita.codigo} no se cambia por fuera de la clase:")
    try:
        cita.fecha_hora = datetime.combine(martes, time(18, 0))
        obtenido = "sin error"
    except AttributeError:
        obtenido = "solo lectura"
        print(f">> Error: la fecha es de solo lectura; solo cambia con reprogramar(). Sigue siendo {cita.fecha_hora.strftime('%H:%M')}.")
    verificar("la fecha no se puede asignar directamente", obtenido, "solo lectura")
    verificar("la cita conserva su hora", cita.fecha_hora.strftime("%H:%M"), "17:00")

    print("----- Una verificación que no se cumple detiene la prueba -----")
    try:
        verificar("la cita está Reservada", cita.estado, "Reservada")
    except AssertionError as error:
        print(error)
