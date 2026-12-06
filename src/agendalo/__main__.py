import sys

from agendalo.clinica import Clinica
from agendalo.hu01 import datos_ejemplo as datos_hu01
from agendalo.hu01.pantalla import pantalla_registrar_paciente
from agendalo.hu02 import datos_ejemplo as datos_hu02
from agendalo.hu02.pantalla import pantalla_registrar_medico
from agendalo.hu03 import datos_ejemplo as datos_hu03
from agendalo.hu03.pantalla import pantalla_reservar_cita
from agendalo.hu04 import datos_ejemplo as datos_hu04
from agendalo.hu04.pantalla import pantalla_reprogramar_cita
from agendalo.hu05 import datos_ejemplo as datos_hu05
from agendalo.hu05.pantalla import pantalla_cancelar_cita
from agendalo.hu06 import datos_ejemplo as datos_hu06
from agendalo.hu06.pantalla import pantalla_historial_paciente
from agendalo.pruebas_de_citas import mostrar_pruebas as mostrar_pruebas_de_citas
from agendalo.reportable import Reportable

ERROR_OPCION_MENU = ">> Error: opción no válida. Elija un número del menú."

TEXTO_INICIO = """===== AGÉNDALO =====
1. Admisión
2. Médico
3. Administrador
0. Salir"""

TEXTO_MENU_ADMISION = """===== MENÚ ADMISIÓN =====
1. Registrar paciente
3. Reservar cita
4. Reprogramar cita
5. Cancelar cita
0. Volver al inicio"""

TEXTO_MENU_MEDICO = """===== MENÚ MÉDICO =====
6. Consultar historial del paciente
0. Volver al inicio"""

TEXTO_MENU_ADMINISTRADOR = """===== MENÚ ADMINISTRADOR =====
2. Registrar médico
0. Volver al inicio"""

MENU_ADMISION = {
    "1": pantalla_registrar_paciente,
    "3": pantalla_reservar_cita,
    "4": pantalla_reprogramar_cita,
    "5": pantalla_cancelar_cita,
}

MENU_MEDICO = {
    "6": pantalla_historial_paciente,
}

MENU_ADMINISTRADOR = {
    "2": pantalla_registrar_medico,
}


def mostrar_menu(texto_del_menu, menu, clinica):
    """Muestra el menú de un rol y abre la pantalla elegida, hasta que el usuario elija 0."""
    while True:
        print(texto_del_menu)
        opcion = input("Elija una opción: ").strip()

        if opcion == "0":
            return

        if opcion in menu:
            pantalla = menu[opcion]
            pantalla(clinica)
        else:
            print(ERROR_OPCION_MENU)


def cargar_datos_ejemplo(clinica):
    """Registra los datos de ejemplo de cada historia, en orden, sin mostrar nada en pantalla."""
    datos_hu02.cargar_datos_ejemplo(clinica)
    datos_hu03.cargar_datos_ejemplo(clinica)
    datos_hu04.cargar_datos_ejemplo(clinica)
    datos_hu05.cargar_datos_ejemplo(clinica)
    datos_hu06.cargar_datos_ejemplo(clinica)


def mostrar_pruebas(clinica):
    """Muestra la prueba automática de cada historia, en orden."""
    print("Prueba automática del sistema.")
    datos_hu01.mostrar_pruebas(clinica)
    datos_hu02.mostrar_pruebas(clinica)
    datos_hu03.mostrar_pruebas(clinica)
    datos_hu04.mostrar_pruebas(clinica)
    datos_hu05.mostrar_pruebas(clinica)
    datos_hu06.mostrar_pruebas(clinica)
    mostrar_pruebas_de_citas(clinica)
    mostrar_personas(clinica)
    mostrar_reportes(clinica.medicos + clinica.citas)
    mostrar_interfaz_sin_objetos()


def mostrar_personas(clinica):
    """Polimorfismo: recorre médicos y pacientes en una sola lista y llama al mismo método describir()."""
    print("===== PERSONAS DE LA CLÍNICA (POLIMORFISMO) =====")
    for persona in clinica.listar_personas():
        print(f"- {persona.describir()}")


def mostrar_reportes(lista):
    """Polimorfismo por interfaz: recorre médicos y citas en una sola lista y llama al mismo método generar_reporte()."""
    print("===== REPORTES DE MÉDICOS Y CITAS (INTERFAZ REPORTABLE) =====")
    for objeto in lista:
        print(f"- {objeto.generar_reporte()}")


def mostrar_interfaz_sin_objetos():
    """Muestra que no se puede crear un objeto de la interfaz Reportable, porque solo tiene métodos abstractos."""
    print("Crear un objeto Reportable directamente:")
    try:
        Reportable()
    except TypeError:
        print(">> Error: Reportable es una interfaz; no se pueden crear objetos de ella.")


def principal():
    """Carga los datos de ejemplo y muestra la pantalla de inicio. Con --pruebas, solo muestra la prueba automática."""
    clinica = Clinica()
    cargar_datos_ejemplo(clinica)

    if "--pruebas" in sys.argv:
        mostrar_pruebas(clinica)
        return

    while True:
        print(TEXTO_INICIO)
        opcion = input("Elija su rol: ").strip()

        if opcion == "0":
            return
        elif opcion == "1":
            mostrar_menu(TEXTO_MENU_ADMISION, MENU_ADMISION, clinica)
        elif opcion == "2":
            mostrar_menu(TEXTO_MENU_MEDICO, MENU_MEDICO, clinica)
        elif opcion == "3":
            mostrar_menu(TEXTO_MENU_ADMINISTRADOR, MENU_ADMINISTRADOR, clinica)
        else:
            print(ERROR_OPCION_MENU)


if __name__ == "__main__":
    principal()






'''
ZONA DE PRUEBAS
Prueba automática del sistema.
===== HU01 REGISTRAR PACIENTE: DATOS DE EJEMPLO =====
----- Registro válido -----
>> Paciente registrado: Luz Paredes Ríos (DNI 48888888)
----- Casos rechazados -----
DNI con 4 dígitos:
>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.
Nombres vacíos:
>> Error: ingrese nombres y apellidos.
Teléfono con 6 dígitos:
>> Error: el teléfono debe tener 9 dígitos numéricos.
Fecha de nacimiento 1995-05-05:
>> Error: la fecha debe tener el formato DD/MM/AAAA.
Fecha de nacimiento 01/01/2099:
>> Error: la fecha de nacimiento no puede ser futura.
DNI 45678912, ya registrado:
>> Error: el DNI ya está registrado. Ingrese otro DNI.
Paciente creado sin pasar por la pantalla, con DNI de 7 dígitos:
>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.
===== HU02 REGISTRAR MÉDICO: DATOS DE EJEMPLO =====
Médicos de ejemplo registrados:
- Dr. Luis Fernández Soto — Cardiología (CMP 054321) — 25.0 h por semana
- Dr. Ana Ríos Paredes — Pediatría (CMP 061234) — 13.5 h por semana
- Dr. Carmen Ruiz Paz — Medicina general (CMP 072345) — 25.0 h por semana
----- Casos rechazados -----
CMP con 5 dígitos:
>> Error: el CMP debe tener 6 dígitos numéricos. Intente de nuevo.
CMP ya registrado:
>> Error: el CMP ya está registrado. Ingrese otro CMP.
Nombres vacíos:
>> Error: ingrese nombres y apellidos.
Especialidad 4:
>> Error: opción no válida. Elija un número de la lista.
Días con la letra D:
>> Error: ingrese al menos un día (L M X J V S).
Hora 08:15:
>> Error: la hora debe tener el formato HH:MM, en :00 o :30.
Hora de fin 07:00 con inicio 08:00:
>> Error: la hora de inicio debe ser menor que la hora de fin.
Médico creado sin pasar por la pantalla, con hora de fin antes del inicio:
>> Error: la hora de inicio debe ser menor que la hora de fin.
CMP 054321 cambiado después del registro:
>> Error: el CMP es de solo lectura. Sigue siendo 054321.
===== HU03 RESERVAR CITA: DATOS DE EJEMPLO =====
Pacientes de ejemplo registrados:
- Ana María Quispe Rojas (DNI 45678912)
- Jorge Salas Medina (DNI 41234567)
- Rosa Lara Díaz (DNI 47777777)
- Luz Paredes Ríos (DNI 48888888)
Citas de ejemplo:
- C0001: 08/12/2026 09:00 — Dr. Luis Fernández Soto — Ana María Quispe Rojas (Reservada)
- C0002: 08/12/2026 10:00 — Dr. Luis Fernández Soto — Jorge Salas Medina (Reservada)
- C0003: 08/12/2026 14:00 — Dr. Ana Ríos Paredes — Jorge Salas Medina (Cancelada)
- C0004: 08/12/2026 15:00 — Dr. Ana Ríos Paredes — Ana María Quispe Rojas (Reservada)
----- Reserva válida -----
>> Cita reservada. Código: C0005
   08/12/2026 16:00 — Dr. Carmen Ruiz Paz
----- Casos rechazados -----
DNI con 4 dígitos:
>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.
DNI no registrado (99999999):
>> Error: paciente no encontrado. Verifique el DNI.
Fecha 2026-11-25:
>> Error: la fecha debe tener el formato DD/MM/AAAA.
Fecha 01/01/2020:
>> Error: la fecha ya pasó.
Dr. Luis un sábado:
>> Error: el médico no atiende ese día.
Dr. Luis a las 15:00:
>> Error: la hora está fuera del horario del médico (08:00 a 13:00).
Dr. Luis a las 09:00, ya ocupado por C0001:
>> Error: horario ocupado. Elija uno de los horarios libres.
Ana María con la Dra. Carmen a las 15:00, pero ya tiene C0004 a esa hora:
>> Error: el paciente ya tiene una cita a esa hora.
===== HU04 REPROGRAMAR CITA: DATOS DE EJEMPLO =====
----- Reprogramación válida -----
C0002 de 08/12/2026 10:00 a 08/12/2026 11:00:
>> Cita C0002 reprogramada.
----- Casos rechazados -----
Código C9999:
>> Error: cita no encontrada.
C0003, que está Cancelada:
>> Error: solo se reprograman citas en estado "Reservada".
C0001 a las 11:00, ya ocupado por C0002:
>> Error: horario ocupado. Elija uno de los horarios libres.
Citas después de reprogramar:
- C0001: 08/12/2026 09:00 — Dr. Luis Fernández Soto — Ana María Quispe Rojas (Reservada)
- C0002: 08/12/2026 11:00 — Dr. Luis Fernández Soto — Jorge Salas Medina (Reservada)
- C0003: 08/12/2026 14:00 — Dr. Ana Ríos Paredes — Jorge Salas Medina (Cancelada)
- C0004: 08/12/2026 15:00 — Dr. Ana Ríos Paredes — Ana María Quispe Rojas (Reservada)
- C0005: 08/12/2026 16:00 — Dr. Carmen Ruiz Paz — Jorge Salas Medina (Reservada)
===== HU05 CANCELAR CITA: DATOS DE EJEMPLO =====
----- Cancelación válida -----
>> Cita C0001 cancelada. El horario quedó libre.
El horario de C0001 se puede reservar otra vez:
>> Cita reservada. Código: C0006
   08/12/2026 09:00 — Dr. Luis Fernández Soto
----- Casos rechazados -----
Código C9999:
>> Error: cita no encontrada.
C0001 otra vez, que ya está Cancelada:
>> Error: solo se cancelan citas en estado "Reservada".
Citas después de cancelar:
- C0001: 08/12/2026 09:00 — Dr. Luis Fernández Soto — Ana María Quispe Rojas (Cancelada)
- C0002: 08/12/2026 11:00 — Dr. Luis Fernández Soto — Jorge Salas Medina (Reservada)
- C0003: 08/12/2026 14:00 — Dr. Ana Ríos Paredes — Jorge Salas Medina (Cancelada)
- C0004: 08/12/2026 15:00 — Dr. Ana Ríos Paredes — Ana María Quispe Rojas (Reservada)
- C0005: 08/12/2026 16:00 — Dr. Carmen Ruiz Paz — Jorge Salas Medina (Reservada)
- C0006: 08/12/2026 09:00 — Dr. Luis Fernández Soto — Jorge Salas Medina (Reservada)
===== HU06 CONSULTAR HISTORIAL DEL PACIENTE: DATOS DE EJEMPLO =====
----- Historial válido -----
Se reserva C0007 a las 08:00, después de las otras citas; el historial la muestra primero.
DNI 45678912:
>> Paciente: Ana María Quispe Rojas — 36 años
Fecha       Hora   Médico                   Especialidad      Estado
08/12/2026  08:00  Luis Fernández Soto      Cardiología       Reservada
08/12/2026  09:00  Luis Fernández Soto      Cardiología       Cancelada
08/12/2026  15:00  Ana Ríos Paredes         Pediatría         Reservada
Total de citas: 3
Resumen: 3 citas | Reservadas: 2 | Atendidas: 0 | Canceladas: 1
Tasa de cancelación: 33.3 %
----- Casos rechazados -----
DNI con 4 dígitos:
>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.
DNI no registrado (99999999):
>> Error: paciente no encontrado. Verifique el DNI.
DNI 47777777, paciente sin citas:
>> Paciente: Rosa Lara Díaz — 25 años
>> El paciente no tiene citas registradas.
===== PERSONAS DE LA CLÍNICA (POLIMORFISMO) =====
- Dr. Luis Fernández Soto — Cardiología
- Dr. Ana Ríos Paredes — Pediatría
- Dr. Carmen Ruiz Paz — Medicina general
- Ana María Quispe Rojas (DNI 45678912)
- Jorge Salas Medina (DNI 41234567)
- Rosa Lara Díaz (DNI 47777777)
- Luz Paredes Ríos (DNI 48888888)
===== REPORTES DE MÉDICOS Y CITAS (INTERFAZ REPORTABLE) =====
- Médico Luis Fernández Soto | Cardiología | 25.0 h por semana
- Médico Ana Ríos Paredes | Pediatría | 13.5 h por semana
- Médico Carmen Ruiz Paz | Medicina general | 25.0 h por semana
- Cita C0001 | 08/12/2026 09:00 | Ana María Quispe Rojas | Dr. Luis Fernández Soto | Cancelada
- Cita C0002 | 08/12/2026 11:00 | Jorge Salas Medina | Dr. Luis Fernández Soto | Reservada
- Cita C0003 | 08/12/2026 14:00 | Jorge Salas Medina | Dr. Ana Ríos Paredes | Cancelada
- Cita C0004 | 08/12/2026 15:00 | Ana María Quispe Rojas | Dr. Ana Ríos Paredes | Reservada
- Cita C0005 | 08/12/2026 16:00 | Jorge Salas Medina | Dr. Carmen Ruiz Paz | Reservada
- Cita C0006 | 08/12/2026 09:00 | Jorge Salas Medina | Dr. Luis Fernández Soto | Reservada
- Cita C0007 | 08/12/2026 08:00 | Ana María Quispe Rojas | Dr. Luis Fernández Soto | Reservada
Crear un objeto Reportable directamente:
>> Error: Reportable es una interfaz; no se pueden crear objetos de ella.
'''
