from datetime import time

from agendalo.clinica import ERROR_CMP_REPETIDO
from agendalo.excepciones import AgendaloError
from agendalo.medico import Medico
from agendalo.validaciones import (
    validar_cmp,
    validar_dias,
    validar_especialidad,
    validar_hora,
    validar_nombre,
)
from agendalo.verificacion import verificar


def crear_medico_ejemplo(cmp, nombres, apellidos, especialidad, dias, hora_inicio, hora_fin):
    """Valida los datos de un médico de ejemplo y devuelve el médico creado."""
    cmp_valido = validar_cmp(cmp)
    nombres_validos = validar_nombre(nombres)
    apellidos_validos = validar_nombre(apellidos)
    especialidad_valida = validar_especialidad(especialidad)
    dias_validos = validar_dias(dias)
    hora_inicio_valida = validar_hora(hora_inicio)
    hora_fin_valida = validar_hora(hora_fin, hora_inicio_valida)

    return Medico(
        cmp_valido,
        nombres_validos,
        apellidos_validos,
        especialidad_valida,
        dias_validos,
        hora_inicio_valida,
        hora_fin_valida,
    )


def cargar_datos_ejemplo(clinica):
    """Registra los médicos de ejemplo en la clínica, sin mostrar nada en pantalla."""
    luis = crear_medico_ejemplo("054321", "Luis", "Fernández Soto", "2", "L M X J V", "08:00", "13:00")
    clinica.registrar_medico(luis)

    ana = crear_medico_ejemplo("061234", "Ana", "Ríos Paredes", "3", "M J S", "14:00", "18:30")
    clinica.registrar_medico(ana)


ERROR_DIAS = ">> Error: ingrese al menos un día (L M X J V S)."
ERROR_HORAS = ">> Error: la hora de inicio debe ser menor que la hora de fin."


def mostrar_pruebas(clinica):
    """Muestra los médicos de ejemplo registrados y un caso rechazado por cada validación de HU02, con verificaciones."""
    print("===== HU02 REGISTRAR MÉDICO: DATOS DE EJEMPLO =====")
    print("Médicos de ejemplo registrados:")
    horas = []
    for medico in clinica.medicos:
        print(f"- {medico.describir()} (CMP {medico.cmp}) — {medico.horas_semanales():.1f} h por semana")
        horas.append(medico.horas_semanales())
    verificar("hay 3 médicos registrados", len(clinica.medicos), 3)
    verificar("las horas por semana son 25, 13.5 y 25", horas, [25.0, 13.5, 25.0])

    print("----- Casos rechazados -----")

    print("CMP con 5 dígitos:")
    try:
        validar_cmp("12345")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("el CMP de 5 dígitos se rechaza", obtenido, ">> Error: el CMP debe tener 6 dígitos numéricos. Intente de nuevo.")

    print("CMP ya registrado:")
    medicos_antes = len(clinica.medicos)
    try:
        carla = crear_medico_ejemplo("054321", "Carla", "Mendoza Ruiz", "1", "L", "08:00", "12:00")
        clinica.registrar_medico(carla)
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("el CMP repetido se rechaza", obtenido, ERROR_CMP_REPETIDO)
    verificar("el CMP repetido no agrega médicos", len(clinica.medicos), medicos_antes)

    print("Nombres vacíos:")
    try:
        validar_nombre("")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("los nombres vacíos se rechazan", obtenido, ">> Error: ingrese nombres y apellidos.")

    print("Especialidad 4:")
    try:
        validar_especialidad("4")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la especialidad 4 se rechaza", obtenido, ">> Error: opción no válida. Elija un número de la lista.")

    print("Días con la letra D:")
    try:
        validar_dias("L D")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("el día D se rechaza", obtenido, ERROR_DIAS)

    print("Hora 08:15:")
    try:
        validar_hora("08:15")
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la hora 08:15 se rechaza", obtenido, ">> Error: la hora debe tener el formato HH:MM, en :00 o :30.")

    print("Hora de fin 07:00 con inicio 08:00:")
    try:
        validar_hora("07:00", time(8, 0))
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la hora de fin antes del inicio se rechaza", obtenido, ERROR_HORAS)

    print("Médico creado sin pasar por la pantalla, con hora de fin antes del inicio:")
    try:
        Medico("080808", "Rosa", "Quispe Lara", "Pediatría", ["L"], time(12, 0), time(8, 0))
        obtenido = "sin error"
    except AgendaloError as error:
        obtenido = str(error)
        print(error)
    verificar("la clase Medico rechaza la hora de fin antes del inicio", obtenido, ERROR_HORAS)

    print("CMP 054321 cambiado después del registro:")
    luis = clinica.buscar_medico("054321")
    try:
        luis.cmp = "111111"
        obtenido = "sin error"
    except AttributeError:
        obtenido = "solo lectura"
        print(f">> Error: el CMP es de solo lectura. Sigue siendo {luis.cmp}.")
    verificar("el CMP no se puede cambiar", obtenido, "solo lectura")
    verificar("el CMP de Luis sigue igual", luis.cmp, "054321")
