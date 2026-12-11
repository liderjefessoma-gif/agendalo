from dataclasses import dataclass
from datetime import datetime, date, timedelta
from typing import List, Iterable


# HU07 - Calcular ocupacion de agenda por medico
# Clinica Divino Nino Jesus
# Cada cita dura 30 minutos (0.5 horas).

DIAS = {
    "L": 0, "M": 1, "X": 2, "J": 3, "V": 4, "S": 5, "D": 6
}
ESTADOS_QUE_OCUPAN = {"reservada", "atendida"}


@dataclass
class Medico:
    cmp: str
    nombres: str
    apellidos: str
    especialidad: str
    dias_atencion: List[str]   # Ejemplo: ["L", "M", "X", "J", "V"]
    hora_inicio: str           # Formato HH:MM
    hora_fin: str              # Formato HH:MM

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"


@dataclass
class Cita:
    codigo: str
    cmp_medico: str
    fecha: date
    estado: str                # Reservada, Atendida o Cancelada


def convertir_fecha(fecha_texto: str) -> date:
    """Convierte una fecha DD/MM/AAAA en date y valida el formato."""
    try:
        return datetime.strptime(fecha_texto, "%d/%m/%Y").date()
    except ValueError:
        raise ValueError("Fecha no valida. Use el formato DD/MM/AAAA.")


def horas_de_atencion(medico: Medico) -> float:
    """Calcula las horas de atencion diaria del medico."""
    try:
        inicio = datetime.strptime(medico.hora_inicio, "%H:%M")
        fin = datetime.strptime(medico.hora_fin, "%H:%M")
    except ValueError:
        raise ValueError(
            f"Horario no valido para el medico {medico.nombre_completo}."
        )

    minutos = (fin - inicio).total_seconds() / 60
    if minutos <= 0:
        raise ValueError(
            f"La hora de inicio debe ser menor que la hora de fin: "
            f"{medico.nombre_completo}."
        )
    return minutos / 60


def dias_laborables_en_rango(medico: Medico, fecha_inicio: date,
                              fecha_fin: date) -> int:
    """Cuenta los dias de atencion del medico dentro del rango, inclusive."""
    dias_medico = set()
    for dia in medico.dias_atencion:
        dia = dia.strip().upper()
        if dia not in DIAS:
            raise ValueError(
                f"Dia '{dia}' no valido para {medico.nombre_completo}. "
                "Use L, M, X, J, V, S o D."
            )
        dias_medico.add(DIAS[dia])

    cantidad = 0
    dia_actual = fecha_inicio
    while dia_actual <= fecha_fin:
        if dia_actual.weekday() in dias_medico:
            cantidad += 1
        dia_actual += timedelta(days=1)
    return cantidad


def calcular_ocupacion(medicos: Iterable[Medico], citas: Iterable[Cita],
                       fecha_inicio: date, fecha_fin: date) -> list:
    """
    Devuelve los calculos HU07 por medico y el total de la clinica.

    Horas disponibles = horas de atencion diaria x dias de atencion.
    Horas reservadas = citas Reservadas o Atendidas x 0.5.
    Ocupacion = horas reservadas / horas disponibles x 100.
    Las citas Canceladas no se contabilizan.
    """
    resultados = []
    total_disponibles = 0.0
    total_reservadas = 0.0

    for medico in medicos:
        horas_diarias = horas_de_atencion(medico)
        dias_trabajo = dias_laborables_en_rango(
            medico, fecha_inicio, fecha_fin
        )
        disponibles = horas_diarias * dias_trabajo

        cantidad_citas = 0
        for cita in citas:
            fecha_cita = cita.fecha
            if isinstance(fecha_cita, str):
                fecha_cita = convertir_fecha(fecha_cita)

            estado = str(cita.estado).strip().casefold()
            if (
                str(cita.cmp_medico) == str(medico.cmp)
                and fecha_inicio <= fecha_cita <= fecha_fin
                and estado in ESTADOS_QUE_OCUPAN
            ):
                cantidad_citas += 1

        reservadas = cantidad_citas * 0.5
        ocupacion = (reservadas / disponibles * 100) if disponibles > 0 else None

        resultados.append({
            "medico": medico,
            "disponibles": disponibles,
            "reservadas": reservadas,
            "ocupacion": ocupacion
        })

        total_disponibles += disponibles
        total_reservadas += reservadas

    ocupacion_total = (
        total_reservadas / total_disponibles * 100
        if total_disponibles > 0 else None
    )

    return resultados, total_disponibles, total_reservadas, ocupacion_total


def mostrar_reporte_hu07(medicos: Iterable[Medico], citas: Iterable[Cita],
                         fecha_inicio: date, fecha_fin: date) -> None:
    resultados, total_disp, total_res, total_ocup = calcular_ocupacion(
        medicos, citas, fecha_inicio, fecha_fin
    )

    print("\n===== CLINICA DIVINO NINO JESUS =====")
    print("       OCUPACION DE AGENDA POR MEDICO")
    print(f"Periodo: {fecha_inicio:%d/%m/%Y} al {fecha_fin:%d/%m/%Y}\n")
    print(f"{'Medico':<31}{'Disponibles':>13}{'Reservadas':>13}{'Ocupacion':>13}")
    print("-" * 70)

    for item in resultados:
        medico = item["medico"]
        disponibles = item["disponibles"]
        reservadas = item["reservadas"]
        ocupacion = item["ocupacion"]

        nombre = f"{medico.nombres} {medico.apellidos}"
        if disponibles == 0:
            ocupacion_texto = "Sin agenda"
        else:
            ocupacion_texto = f"{ocupacion:.1f} %"

        print(
            f"{nombre:<31}{disponibles:>10.1f} h"
            f"{reservadas:>10.1f} h{ocupacion_texto:>13}"
        )

    print("-" * 70)
    if total_disp == 0:
        total_texto = "Sin agenda"
    else:
        total_texto = f"{total_ocup:.1f} %"

    print(
        f"{'TOTAL CLINICA':<31}{total_disp:>10.1f} h"
        f"{total_res:>10.1f} h{total_texto:>13}"
    )

    for item in resultados:
        if item["disponibles"] == 0:
            print(
                f"\nAviso: {item['medico'].nombre_completo} "
                "no tiene horas disponibles en el periodo seleccionado."
            )


def ejecutar_hu07(medicos: Iterable[Medico], citas: Iterable[Cita],
                  rol: str) -> None:
    """Punto de entrada para el menu: HU07 solo corresponde al Administrador."""
    if str(rol).strip().casefold() != "administrador":
        print("Acceso denegado: esta opcion es solo para el Administrador.")
        return

    print("\n===== OCUPACION DE AGENDA POR MEDICO =====")
    while True:
        try:
            inicio_texto = input("Fecha de inicio (DD/MM/AAAA): ").strip()
            fecha_inicio = convertir_fecha(inicio_texto)
            fin_texto = input("Fecha de fin (DD/MM/AAAA): ").strip()
            fecha_fin = convertir_fecha(fin_texto)

            if fecha_inicio > fecha_fin:
                print("Error: la fecha inicial debe ser menor o igual que la fecha final.")
                continue

            mostrar_reporte_hu07(medicos, citas, fecha_inicio, fecha_fin)
            break
        except ValueError as error:
            print(f"Error: {error} Intente nuevamente.")


# ---------------------------------------------------------------------
# DATOS DE PRUEBA DEL DOCUMENTO (pantalla P07, paginas 14 a 16 y 22)
# El periodo del ejemplo es del 23/11/2026 al 29/11/2026.
# Estos datos permiten comprobar el resultado mostrado en el documento:
# Luis: 25 h disponibles, 15 h reservadas, 60.0 %.
# Carmen: 12 h disponibles, 10 h reservadas, 83.3 %.
# Clinica: 37 h disponibles, 25 h reservadas, 67.6 %.
# ---------------------------------------------------------------------

def crear_datos_prueba():
    medicos = [
        Medico(
            cmp="054321",
            nombres="Luis",
            apellidos="Fernandez Soto",
            especialidad="Cardiologia",
            dias_atencion=["L", "M", "X", "J", "V"],
            hora_inicio="08:00",
            hora_fin="13:00"
        ),
        Medico(
            cmp="065432",
            nombres="Carmen",
            apellidos="Ruiz Paz",
            especialidad="Medicina general",
            dias_atencion=["L", "M", "X"],
            hora_inicio="14:00",
            hora_fin="18:00"
        )
    ]

    citas = []
    # 30 citas activas para Luis = 15 horas.
    for numero in range(30):
        dia = date(2026, 11, 23) + timedelta(days=numero % 5)
        citas.append(Cita(
            codigo=f"L{numero + 1:03}",
            cmp_medico="054321",
            fecha=dia,
            estado="Reservada"
        ))

    # 20 citas activas para Carmen = 10 horas.
    for numero in range(20):
        dia = date(2026, 11, 23) + timedelta(days=numero % 3)
        citas.append(Cita(
            codigo=f"C{numero + 1:03}",
            cmp_medico="065432",
            fecha=dia,
            estado="Atendida" if numero % 2 == 0 else "Reservada"
        ))

    # Una cita cancelada de prueba: no debe aumentar las horas reservadas.
    citas.append(Cita(
        codigo="CANCELADA01",
        cmp_medico="054321",
        fecha=date(2026, 11, 24),
        estado="Cancelada"
    ))

    return medicos, citas


if __name__ == "__main__":
    medicos_sistema, citas_sistema = crear_datos_prueba()

    # Para probar el reporte con los datos de ejemplo del documento:
    mostrar_reporte_hu07(
        medicos_sistema,
        citas_sistema,
        date(2026, 11, 23),
        date(2026, 11, 29)
    )

    # Para integrarlo al menu principal del proyecto, use:
    # ejecutar_hu07(lista_medicos, lista_citas, rol_actual)

