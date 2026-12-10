# -*- coding: utf-8 -*-
"""Sistema de Gestión de Citas - Clínica Divino Niño Jesús.

Prototipo de consola basado en el TB1 del Grupo 06.
HU01 a HU07. Python 3.10+; no requiere instalar librerías externas.

IMPORTANTE: prototipo académico. Los datos se mantienen en memoria y se pierden
al cerrar el programa, tal como indica el alcance del TB1. No usar con datos
reales de pacientes ni como sistema clínico de producción.

Ejecución:
    python sistema_gestion_clinica.py
Pruebas automáticas:
    python sistema_gestion_clinica.py --pruebas
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Iterable, Optional
import sys
import unittest

NOMBRE_CLINICA = "CLÍNICA DIVINO NIÑO JESÚS"
DURACION_CITA_MIN = 30
DIAS = {"L": 0, "M": 1, "X": 2, "J": 3, "V": 4, "S": 5, "D": 6}
ESTADOS_VALIDOS = {"Reservada", "Atendida", "Cancelada"}
ESTADOS_QUE_OCUPAN = {"reservada", "atendida"}


# =============================== MODELO ===================================
@dataclass
class Paciente:
    dni: str
    nombres: str
    apellidos: str
    telefono: str
    fecha_nacimiento: date

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}"


@dataclass
class Medico:
    cmp: str
    nombres: str
    apellidos: str
    especialidad: str
    dias_atencion: list[str]
    hora_inicio: time
    hora_fin: time

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombres} {self.apellidos}"

    @property
    def nombre_tratamiento(self) -> str:
        return f"Dr./Dra. {self.nombre_completo}"

    @property
    def horas_diarias(self) -> float:
        minutos = (self.hora_fin.hour * 60 + self.hora_fin.minute) - (
            self.hora_inicio.hour * 60 + self.hora_inicio.minute
        )
        return minutos / 60


@dataclass
class Cita:
    codigo: str
    dni_paciente: str
    cmp_medico: str
    fecha: date
    hora: time
    estado: str = "Reservada"


# ============================ VALIDACIONES ================================
def texto_obligatorio(valor: str, campo: str) -> str:
    valor = str(valor).strip()
    if not valor:
        raise ValueError(f"El campo {campo} es obligatorio.")
    return valor


def validar_dni(dni: str) -> str:
    dni = str(dni).strip()
    if len(dni) != 8 or not dni.isdigit():
        raise ValueError("El DNI debe tener 8 dígitos numéricos.")
    return dni


def validar_telefono(telefono: str) -> str:
    telefono = str(telefono).strip()
    if len(telefono) != 9 or not telefono.isdigit():
        raise ValueError("El teléfono debe tener 9 dígitos numéricos.")
    return telefono


def convertir_fecha(valor: str) -> date:
    try:
        return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
    except (ValueError, AttributeError):
        raise ValueError("Fecha no válida. Use el formato DD/MM/AAAA.")


def convertir_hora(valor: str) -> time:
    try:
        return datetime.strptime(valor.strip(), "%H:%M").time()
    except (ValueError, AttributeError):
        raise ValueError("Hora no válida. Use el formato HH:MM (24 horas).")


def validar_bloque(hora: time) -> None:
    if hora.minute not in (0, 30) or hora.second != 0:
        raise ValueError("Las citas deben iniciar en bloques de 30 minutos (:00 o :30).")


def normalizar_dias(valor: Iterable[str] | str) -> list[str]:
    if isinstance(valor, str):
        partes = valor.upper().replace(",", " ").split()
    else:
        partes = [str(x).strip().upper() for x in valor]
    resultado = []
    for dia in partes:
        if dia not in DIAS:
            raise ValueError("Día no válido. Use L, M, X, J, V, S o D.")
        if dia not in resultado:
            resultado.append(dia)
    if not resultado:
        raise ValueError("Debe ingresar al menos un día de atención.")
    return resultado


def fecha_hora_a_datetime(fecha: date, hora: time) -> datetime:
    return datetime.combine(fecha, hora)


# =========================== LÓGICA DEL SISTEMA ===========================
class SistemaClinica:
    def __init__(self) -> None:
        self.pacientes: dict[str, Paciente] = {}
        self.medicos: dict[str, Medico] = {}
        self.citas: dict[str, Cita] = {}
        self._siguiente_cita = 1

    # HU01: Registrar paciente
    def registrar_paciente(self, dni: str, nombres: str, apellidos: str,
                           telefono: str, nacimiento: str | date) -> Paciente:
        dni = validar_dni(dni)
        if dni in self.pacientes:
            raise ValueError("El DNI ya está registrado.")
        nombres = texto_obligatorio(nombres, "nombres")
        apellidos = texto_obligatorio(apellidos, "apellidos")
        telefono = validar_telefono(telefono)
        fecha_nac = convertir_fecha(nacimiento) if isinstance(nacimiento, str) else nacimiento
        if fecha_nac > date.today():
            raise ValueError("La fecha de nacimiento no puede ser futura.")
        paciente = Paciente(dni, nombres, apellidos, telefono, fecha_nac)
        self.pacientes[dni] = paciente
        return paciente

    def buscar_pacientes(self, criterio: str) -> list[Paciente]:
        criterio = criterio.strip().casefold()
        if not criterio:
            return []
        if criterio in self.pacientes:
            return [self.pacientes[criterio]]
        return [p for p in self.pacientes.values()
                if criterio in p.nombre_completo.casefold()]

    # HU02: Registrar médico
    def registrar_medico(self, cmp: str, nombres: str, apellidos: str,
                         especialidad: str, dias: Iterable[str] | str,
                         inicio: str | time, fin: str | time) -> Medico:
        cmp = texto_obligatorio(cmp, "CMP")
        if cmp in self.medicos:
            raise ValueError("El CMP ya está registrado.")
        nombres = texto_obligatorio(nombres, "nombres")
        apellidos = texto_obligatorio(apellidos, "apellidos")
        especialidad = texto_obligatorio(especialidad, "especialidad")
        dias_ok = normalizar_dias(dias)
        hora_inicio = convertir_hora(inicio) if isinstance(inicio, str) else inicio
        hora_fin = convertir_hora(fin) if isinstance(fin, str) else fin
        if hora_inicio >= hora_fin:
            raise ValueError("La hora de inicio debe ser menor que la hora de fin.")
        # Para mantener bloques fijos de media hora, ambos extremos deben caer
        # en :00 o :30. El fin puede coincidir con el cierre de la jornada.
        if hora_inicio.minute not in (0, 30) or hora_fin.minute not in (0, 30):
            raise ValueError("El horario debe usar bloques de 30 minutos (:00 o :30).")
        medico = Medico(cmp, nombres, apellidos, especialidad, dias_ok,
                        hora_inicio, hora_fin)
        self.medicos[cmp] = medico
        return medico

    def medico_atiende(self, medico: Medico, fecha: date) -> bool:
        letra = next((k for k, v in DIAS.items() if v == fecha.weekday()), None)
        return letra in medico.dias_atencion

    def horarios_libres(self, cmp: str, fecha: date,
                        excluir_codigo: Optional[str] = None,
                        dni_paciente: Optional[str] = None) -> list[time]:
        if cmp not in self.medicos:
            raise ValueError("Médico no encontrado.")
        medico = self.medicos[cmp]
        if fecha < date.today():
            raise ValueError("La fecha ya pasó.")
        if not self.medico_atiende(medico, fecha):
            return []
        ocupados_medico = set()
        ocupados_paciente = set()
        for cita in self.citas.values():
            if cita.codigo == excluir_codigo or cita.estado == "Cancelada":
                continue
            if cita.fecha == fecha:
                if cita.cmp_medico == cmp:
                    ocupados_medico.add(cita.hora)
                if dni_paciente and cita.dni_paciente == dni_paciente:
                    ocupados_paciente.add(cita.hora)
        libres = []
        actual = datetime.combine(fecha, medico.hora_inicio)
        fin = datetime.combine(fecha, medico.hora_fin)
        while actual + timedelta(minutes=DURACION_CITA_MIN) <= fin:
            hora = actual.time()
            if hora not in ocupados_medico and hora not in ocupados_paciente:
                libres.append(hora)
            actual += timedelta(minutes=DURACION_CITA_MIN)
        return libres

    def validar_disponibilidad(self, dni: str, cmp: str, fecha: date,
                               hora: time, excluir_codigo: Optional[str] = None) -> None:
        if dni not in self.pacientes:
            raise ValueError("Paciente no encontrado.")
        if cmp not in self.medicos:
            raise ValueError("Médico no encontrado.")
        if fecha < date.today():
            raise ValueError("La fecha ya pasó.")
        validar_bloque(hora)
        medico = self.medicos[cmp]
        if not self.medico_atiende(medico, fecha):
            raise ValueError("El médico no atiende ese día.")
        inicio = fecha_hora_a_datetime(fecha, hora)
        fin_cita = inicio + timedelta(minutes=DURACION_CITA_MIN)
        jornada_inicio = fecha_hora_a_datetime(fecha, medico.hora_inicio)
        jornada_fin = fecha_hora_a_datetime(fecha, medico.hora_fin)
        if inicio < jornada_inicio or fin_cita > jornada_fin:
            raise ValueError(
                f"La hora está fuera del horario del médico "
                f"({medico.hora_inicio:%H:%M} a {medico.hora_fin:%H:%M})."
            )
        for cita in self.citas.values():
            if cita.codigo == excluir_codigo or cita.estado == "Cancelada" or cita.fecha != fecha:
                continue
            if cita.cmp_medico == cmp and cita.hora == hora:
                raise ValueError("Horario ocupado para el médico.")
            if cita.dni_paciente == dni and cita.hora == hora:
                raise ValueError("El paciente ya tiene una cita en esa fecha y hora.")

    # HU03: Reservar cita
    def reservar_cita(self, dni: str, cmp: str, fecha: str | date,
                      hora: str | time) -> Cita:
        fecha_ok = convertir_fecha(fecha) if isinstance(fecha, str) else fecha
        hora_ok = convertir_hora(hora) if isinstance(hora, str) else hora
        self.validar_disponibilidad(dni, cmp, fecha_ok, hora_ok)
        codigo = f"C{self._siguiente_cita:04d}"
        self._siguiente_cita += 1
        cita = Cita(codigo, dni, cmp, fecha_ok, hora_ok, "Reservada")
        self.citas[codigo] = cita
        return cita

    def obtener_cita(self, codigo: str) -> Cita:
        cita = self.citas.get(codigo.strip().upper())
        if cita is None:
            raise ValueError("Cita no encontrada.")
        return cita

    # HU04: Reprogramar cita
    def reprogramar_cita(self, codigo: str, nueva_fecha: str | date,
                         nueva_hora: str | time, confirmar: bool = True) -> Cita:
        cita = self.obtener_cita(codigo)
        if cita.estado != "Reservada":
            raise ValueError('Solo se reprograman citas en estado "Reservada".')
        fecha_ok = convertir_fecha(nueva_fecha) if isinstance(nueva_fecha, str) else nueva_fecha
        hora_ok = convertir_hora(nueva_hora) if isinstance(nueva_hora, str) else nueva_hora
        self.validar_disponibilidad(cita.dni_paciente, cita.cmp_medico,
                                    fecha_ok, hora_ok, excluir_codigo=cita.codigo)
        if not confirmar:
            return cita
        cita.fecha = fecha_ok
        cita.hora = hora_ok
        return cita

    # HU05: Cancelar cita (se conserva el registro)
    def cancelar_cita(self, codigo: str, confirmar: bool = True) -> Cita:
        cita = self.obtener_cita(codigo)
        if cita.estado != "Reservada":
            raise ValueError("Solo se pueden cancelar citas en estado Reservada.")
        if confirmar:
            cita.estado = "Cancelada"
        return cita

    # Función de apoyo para registrar la atención y que HU06/HU07 contemplen Atendida.
    # No forma parte de las siete historias solicitadas ni registra datos clínicos.
    def marcar_atendida(self, codigo: str) -> Cita:
        cita = self.obtener_cita(codigo)
        if cita.estado != "Reservada":
            raise ValueError("Solo una cita Reservada puede pasar a Atendida.")
        cita.estado = "Atendida"
        return cita

    # HU06: Historial de citas, acceso restringido por rol
    def consultar_historial(self, criterio: str, rol: str) -> tuple[Paciente, list[Cita], dict]:
        if rol.strip().casefold() != "médico" and rol.strip().casefold() != "medico":
            raise PermissionError("Acceso denegado: solo el rol Médico puede consultar el historial.")
        encontrados = self.buscar_pacientes(criterio)
        if not encontrados:
            raise ValueError("Paciente no encontrado.")
        if len(encontrados) > 1:
            raise ValueError("Hay varios pacientes con ese nombre; refine la búsqueda.")
        paciente = encontrados[0]
        historial = sorted(
            [c for c in self.citas.values() if c.dni_paciente == paciente.dni],
            key=lambda c: (c.fecha, c.hora)
        )
        resumen = {estado: sum(1 for c in historial if c.estado == estado)
                   for estado in ESTADOS_VALIDOS}
        total = len(historial)
        resumen["Total"] = total
        resumen["Tasa_cancelacion"] = (resumen["Cancelada"] / total * 100) if total else 0.0
        return paciente, historial, resumen

    # HU07: Ocupación por médico y total de la clínica
    def calcular_ocupacion(self, fecha_inicio: date, fecha_fin: date) -> tuple[list[dict], float, float, Optional[float]]:
        if fecha_inicio > fecha_fin:
            raise ValueError("La fecha inicial debe ser menor o igual que la fecha final.")
        resultados = []
        total_disponibles = 0.0
        total_reservadas = 0.0
        for medico in self.medicos.values():
            dias = 0
            actual = fecha_inicio
            while actual <= fecha_fin:
                if self.medico_atiende(medico, actual):
                    dias += 1
                actual += timedelta(days=1)
            disponibles = medico.horas_diarias * dias
            cantidad = sum(
                1 for c in self.citas.values()
                if c.cmp_medico == medico.cmp
                and fecha_inicio <= c.fecha <= fecha_fin
                and c.estado.casefold() in ESTADOS_QUE_OCUPAN
            )
            reservadas = cantidad * 0.5
            ocupacion = reservadas / disponibles * 100 if disponibles else None
            resultados.append({"medico": medico, "disponibles": disponibles,
                                "reservadas": reservadas, "ocupacion": ocupacion})
            total_disponibles += disponibles
            total_reservadas += reservadas
        total_ocupacion = total_reservadas / total_disponibles * 100 if total_disponibles else None
        return resultados, total_disponibles, total_reservadas, total_ocupacion


# ================================ CONSOLA =================================
def pedir(mensaje: str) -> str:
    return input(mensaje).strip()


def pedir_fecha(mensaje: str) -> date:
    return convertir_fecha(pedir(mensaje))


def pedir_hora(mensaje: str) -> time:
    return convertir_hora(pedir(mensaje))


def pausa() -> None:
    input("\nPresione Enter para volver al menú...")


def mostrar_medicos(sistema: SistemaClinica) -> list[Medico]:
    medicos = list(sistema.medicos.values())
    if not medicos:
        print("No hay médicos registrados.")
        return []
    print("\nMÉDICOS REGISTRADOS:")
    for i, m in enumerate(medicos, 1):
        dias = " ".join(m.dias_atencion)
        print(f"{i}. {m.nombre_tratamiento} — {m.especialidad} — {dias} "
              f"— {m.hora_inicio:%H:%M} a {m.hora_fin:%H:%M}")
    return medicos


def pantalla_hu01(s: SistemaClinica) -> None:
    print("\n===== REGISTRAR PACIENTE (HU01) =====")
    p = s.registrar_paciente(
        pedir("DNI (8 dígitos): "), pedir("Nombres: "), pedir("Apellidos: "),
        pedir("Teléfono (9 dígitos): "), pedir("Fecha de nacimiento (DD/MM/AAAA): ")
    )
    print(f">> Paciente registrado: {p.nombre_completo} (DNI {p.dni})")


def pantalla_hu02(s: SistemaClinica) -> None:
    print("\n===== REGISTRAR MÉDICO (HU02) =====")
    m = s.registrar_medico(
        pedir("CMP: "), pedir("Nombres: "), pedir("Apellidos: "),
        pedir("Especialidad: "), pedir("Días de atención (L M X J V S D): "),
        pedir("Hora de inicio (HH:MM): "), pedir("Hora de fin (HH:MM): ")
    )
    print(f">> Médico registrado: {m.nombre_tratamiento} — {m.especialidad}")


def pantalla_hu03(s: SistemaClinica) -> None:
    print("\n===== RESERVAR CITA (HU03) =====")
    dni = validar_dni(pedir("DNI del paciente: "))
    if dni not in s.pacientes:
        raise ValueError("Paciente no encontrado.")
    print(f">> Paciente: {s.pacientes[dni].nombre_completo}")
    medicos = mostrar_medicos(s)
    if not medicos:
        return
    opcion = int(pedir("Elija el médico (número): "))
    if opcion < 1 or opcion > len(medicos):
        raise ValueError("Opción de médico no válida.")
    medico = medicos[opcion - 1]
    fecha = pedir_fecha("Fecha (DD/MM/AAAA): ")
    libres = s.horarios_libres(medico.cmp, fecha, dni_paciente=dni)
    if not libres:
        print("No hay horarios disponibles para esa fecha.")
        return
    print("Horarios libres: " + "   ".join(h.strftime("%H:%M") for h in libres))
    hora = pedir_hora("Hora (HH:MM): ")
    cita = s.reservar_cita(dni, medico.cmp, fecha, hora)
    print(f">> Cita reservada. Código: {cita.codigo}")
    print(f"   {cita.fecha:%d/%m/%Y} {cita.hora:%H:%M} — {medico.nombre_tratamiento}")


def pantalla_hu04(s: SistemaClinica) -> None:
    print("\n===== REPROGRAMAR CITA (HU04) =====")
    cita = s.obtener_cita(pedir("Código de cita: ").upper())
    if cita.estado != "Reservada":
        raise ValueError('Solo se reprograman citas en estado "Reservada".')
    medico = s.medicos[cita.cmp_medico]
    print(f">> Cita actual: {cita.fecha:%d/%m/%Y} {cita.hora:%H:%M} — {medico.nombre_completo}")
    nueva_fecha = pedir_fecha("Nueva fecha (DD/MM/AAAA): ")
    libres = s.horarios_libres(cita.cmp_medico, nueva_fecha,
                               excluir_codigo=cita.codigo, dni_paciente=cita.dni_paciente)
    if not libres:
        print("No hay horarios disponibles para esa fecha.")
        return
    print("Horarios libres: " + "   ".join(h.strftime("%H:%M") for h in libres))
    nueva_hora = pedir_hora("Nueva hora (HH:MM): ")
    print(f"Cambiar de {cita.fecha:%d/%m/%Y} {cita.hora:%H:%M} a "
          f"{nueva_fecha:%d/%m/%Y} {nueva_hora:%H:%M}.")
    if pedir("¿Confirmar? (S/N): ").upper() == "S":
        s.reprogramar_cita(cita.codigo, nueva_fecha, nueva_hora)
        print(f">> Cita {cita.codigo} reprogramada.")
    else:
        print("Operación cancelada. No se realizaron cambios.")


def pantalla_hu05(s: SistemaClinica) -> None:
    print("\n===== CANCELAR CITA (HU05) =====")
    cita = s.obtener_cita(pedir("Código de cita: ").upper())
    medico = s.medicos[cita.cmp_medico]
    paciente = s.pacientes[cita.dni_paciente]
    print(f">> Cita: {cita.fecha:%d/%m/%Y} {cita.hora:%H:%M} — {medico.nombre_completo}")
    print(f"   Paciente: {paciente.nombre_completo}")
    if pedir("¿Seguro que desea cancelar esta cita? (S/N): ").upper() == "S":
        s.cancelar_cita(cita.codigo)
        print(f">> Cita {cita.codigo} cancelada. El horario quedó libre.")
    else:
        print("Operación cancelada. La cita continúa reservada.")


def pantalla_hu06(s: SistemaClinica) -> None:
    print("\n===== HISTORIAL DEL PACIENTE (HU06) =====")
    criterio = pedir("DNI o nombre del paciente: ")
    encontrados = s.buscar_pacientes(criterio)
    if not encontrados:
        raise ValueError("Paciente no encontrado.")
    if len(encontrados) > 1:
        print("Hay varios pacientes. Seleccione uno:")
        for i, p in enumerate(encontrados, 1):
            print(f"{i}. {p.nombre_completo} — DNI {p.dni}")
        indice = int(pedir("Número de paciente: "))
        if indice < 1 or indice > len(encontrados):
            raise ValueError("Selección no válida.")
        criterio = encontrados[indice - 1].dni
    paciente, citas, resumen = s.consultar_historial(criterio, "Médico")
    print(f">> Paciente: {paciente.nombre_completo} — DNI {paciente.dni}")
    print(f"{'Fecha':<12}{'Hora':<8}{'Médico':<28}{'Especialidad':<22}{'Estado'}")
    print("-" * 90)
    for c in citas:
        m = s.medicos[c.cmp_medico]
        print(f"{c.fecha:%d/%m/%Y}  {c.hora:%H:%M}   {m.nombre_completo:<25} "
              f"{m.especialidad:<22} {c.estado}")
    print(f"\nTotal de citas: {resumen['Total']}")
    print(f"Reservadas: {resumen['Reservada']} | Atendidas: {resumen['Atendida']} | "
          f"Canceladas: {resumen['Cancelada']}")
    print(f"Tasa de cancelación: {resumen['Tasa_cancelacion']:.1f} %")


def pantalla_hu07(s: SistemaClinica) -> None:
    print("\n===== OCUPACIÓN DE AGENDA POR MÉDICO (HU07) =====")
    inicio = pedir_fecha("Fecha de inicio (DD/MM/AAAA): ")
    fin = pedir_fecha("Fecha de fin (DD/MM/AAAA): ")
    resultados, total_disp, total_res, total_ocup = s.calcular_ocupacion(inicio, fin)
    print(f"\nPeriodo: {inicio:%d/%m/%Y} al {fin:%d/%m/%Y}")
    print(f"{'Médico':<31}{'Disponibles':>13}{'Reservadas':>13}{'Ocupación':>13}")
    print("-" * 70)
    for item in resultados:
        m = item["medico"]
        ocup = "Sin agenda" if item["ocupacion"] is None else f"{item['ocupacion']:.1f} %"
        print(f"{m.nombre_completo:<31}{item['disponibles']:>10.1f} h"
              f"{item['reservadas']:>10.1f} h{ocup:>13}")
        if item["disponibles"] == 0:
            print(f"  Aviso: {m.nombre_completo} no tiene horas disponibles en el periodo.")
    print("-" * 70)
    ocup_total = "Sin agenda" if total_ocup is None else f"{total_ocup:.1f} %"
    print(f"{'TOTAL CLÍNICA':<31}{total_disp:>10.1f} h{total_res:>10.1f} h{ocup_total:>13}")


def menu_rol(s: SistemaClinica, rol: str) -> None:
    opciones = {
        "Admisión": [("1", "Registrar paciente (HU01)", pantalla_hu01),
                     ("2", "Reservar cita (HU03)", pantalla_hu03),
                     ("3", "Reprogramar cita (HU04)", pantalla_hu04),
                     ("4", "Cancelar cita (HU05)", pantalla_hu05)],
        "Médico": [("1", "Consultar historial del paciente (HU06)", pantalla_hu06)],
        "Administrador": [("1", "Registrar médico (HU02)", pantalla_hu02),
                           ("2", "Calcular ocupación de agenda (HU07)", pantalla_hu07)]
    }
    while True:
        print(f"\n===== MENÚ {rol.upper()} =====")
        for clave, nombre, _ in opciones[rol]:
            print(f"{clave}. {nombre}")
        print("0. Volver al inicio")
        op = pedir("Elija una opción: ")
        if op == "0":
            return
        accion = next((x[2] for x in opciones[rol] if x[0] == op), None)
        if accion is None:
            print("Error: opción no válida. Elija un número del menú.")
            continue
        try:
            accion(s)
        except (ValueError, PermissionError) as error:
            print(f">> Error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nOperación interrumpida.")
            return
        pausa()


def ejecutar() -> None:
    sistema = SistemaClinica()
    print(f"\n===== {NOMBRE_CLINICA} — SISTEMA DE GESTIÓN DE CITAS =====")
    while True:
        print("\n===== INICIO (P00) =====")
        print("Seleccione su rol:")
        print("1. Admisión\n2. Médico\n3. Administrador\n0. Salir")
        opcion = pedir("Opción: ")
        if opcion == "0":
            print("Gracias por utilizar el sistema.")
            break
        roles = {"1": "Admisión", "2": "Médico", "3": "Administrador"}
        if opcion not in roles:
            print("Error: opción no válida. Elija un número del menú.")
            continue
        menu_rol(sistema, roles[opcion])


# =========================== PRUEBAS AUTOMÁTICAS ===========================
class PruebasSistemaClinica(unittest.TestCase):
    def setUp(self):
        self.s = SistemaClinica()
        self.s.registrar_paciente("12345678", "Ana María", "Quispe Rojas",
                                  "956123478", "22/07/1988")
        self.s.registrar_medico("054321", "Luis", "Fernández Soto", "Cardiología",
                                "L M X J V", "08:00", "13:00")
        # 10/12/2026 es jueves; la fecha se calcula relativamente para no usar
        # una fecha pasada al ejecutar las pruebas en otro momento.
        self.fecha_laboral = date.today() + timedelta(days=(3 - date.today().weekday()) % 7)
        if self.fecha_laboral < date.today():
            self.fecha_laboral += timedelta(days=7)

    def test_hu01_registro_y_dni_duplicado(self):
        self.assertIn("12345678", self.s.pacientes)
        with self.assertRaisesRegex(ValueError, "ya está registrado"):
            self.s.registrar_paciente("12345678", "Otro", "Paciente", "987654321", "01/01/1990")

    def test_hu02_registro_medico_y_cmp_duplicado(self):
        self.assertIn("054321", self.s.medicos)
        with self.assertRaisesRegex(ValueError, "CMP ya está registrado"):
            self.s.registrar_medico("054321", "Otro", "Médico", "Pediatría", "L", "09:00", "12:00")

    def test_hu03_reserva_y_bloqueo_de_cruce(self):
        cita = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        self.assertEqual(cita.estado, "Reservada")
        with self.assertRaisesRegex(ValueError, "Horario ocupado"):
            self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")

    def test_hu04_reprogramacion(self):
        cita = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        nueva = self.fecha_laboral + timedelta(days=1)
        # Buscar siguiente día de atención (viernes).
        if not self.s.medico_atiende(self.s.medicos["054321"], nueva):
            nueva += timedelta(days=1)
        self.s.reprogramar_cita(cita.codigo, nueva, "10:00")
        self.assertEqual(cita.fecha, nueva)
        self.assertEqual(cita.hora, time(10, 0))

    def test_hu05_cancelacion_libera_horario(self):
        cita = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        self.s.cancelar_cita(cita.codigo)
        self.assertEqual(cita.estado, "Cancelada")
        # La cita queda almacenada, pero su bloque puede reservarse de nuevo.
        otra = self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        self.assertNotEqual(cita.codigo, otra.codigo)

    def test_hu06_historial_solo_medico(self):
        self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        paciente, citas, resumen = self.s.consultar_historial("12345678", "Médico")
        self.assertEqual(paciente.dni, "12345678")
        self.assertEqual(resumen["Total"], 1)
        with self.assertRaises(PermissionError):
            self.s.consultar_historial("12345678", "Admisión")

    def test_hu07_ocupacion(self):
        # Agenda de 5 h en cada día laborable del periodo, y una cita de 0.5 h.
        self.s.reservar_cita("12345678", "054321", self.fecha_laboral, "09:00")
        resultados, disponibles, reservadas, ocupacion = self.s.calcular_ocupacion(
            self.fecha_laboral, self.fecha_laboral
        )
        self.assertAlmostEqual(disponibles, 5.0)
        self.assertAlmostEqual(reservadas, 0.5)
        self.assertAlmostEqual(ocupacion, 10.0)
        self.assertEqual(len(resultados), 1)

    def test_hu07_resultado_de_referencia_del_tb1(self):
        # Reproduce los datos de ejemplo de P07 (TB1, págs. 14-16 y 22).
        demo = SistemaClinica()
        demo.registrar_medico("054321", "Luis", "Fernández Soto", "Cardiología",
                              "L M X J V", "08:00", "13:00")
        demo.registrar_medico("065432", "Carmen", "Ruiz Paz", "Medicina general",
                              "L M X", "14:00", "18:00")
        inicio = date(2026, 11, 23)
        for n in range(30):
            dia = inicio + timedelta(days=n % 5)
            demo.citas[f"L{n:03d}"] = Cita(f"L{n:03d}", "12345678", "054321",
                                             dia, time(8, 0), "Reservada")
        for n in range(20):
            dia = inicio + timedelta(days=n % 3)
            estado = "Atendida" if n % 2 == 0 else "Reservada"
            demo.citas[f"C{n:03d}"] = Cita(f"C{n:03d}", "12345678", "065432",
                                             dia, time(14, 0), estado)
        demo.citas["CANCELADA"] = Cita("CANCELADA", "12345678", "054321",
                                      date(2026, 11, 24), time(8, 0), "Cancelada")
        filas, disp, res, ocup = demo.calcular_ocupacion(
            inicio, date(2026, 11, 29)
        )
        self.assertAlmostEqual(filas[0]["disponibles"], 25.0)
        self.assertAlmostEqual(filas[0]["reservadas"], 15.0)
        self.assertAlmostEqual(filas[0]["ocupacion"], 60.0)
        self.assertAlmostEqual(filas[1]["disponibles"], 12.0)
        self.assertAlmostEqual(filas[1]["reservadas"], 10.0)
        self.assertAlmostEqual(filas[1]["ocupacion"], 100 * 10 / 12)
        self.assertAlmostEqual(disp, 37.0)
        self.assertAlmostEqual(res, 25.0)
        self.assertAlmostEqual(ocup, 100 * 25 / 37)

    def test_no_permite_fecha_pasada(self):
        ayer = date.today() - timedelta(days=1)
        with self.assertRaisesRegex(ValueError, "fecha ya pasó"):
            self.s.reservar_cita("12345678", "054321", ayer, "09:00")


def ejecutar_pruebas() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(PruebasSistemaClinica)
    resultado = unittest.TextTestRunner(verbosity=2).run(suite)
    if not resultado.wasSuccessful():
        raise SystemExit(1)


if __name__ == "__main__":
    if "--pruebas" in sys.argv:
        ejecutar_pruebas()
    else:
        ejecutar()
