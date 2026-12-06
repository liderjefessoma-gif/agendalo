# HU06 Consultar historial del paciente: reglas de negocio

## Para qué sirve

- El médico ve todas las citas de un paciente antes de atenderlo, para tener contexto.

## Quién puede hacerlo

- **Médico:** ve la opción "6. Consultar historial del paciente".
- **Admisión y Administrador:** no ven esa opción. El historial es un dato de salud sensible (Ley 29733).

## Cómo se consulta

1. En la pantalla de inicio, la persona elige "2. Médico".
2. Elige "6. Consultar historial del paciente".
3. El programa pide el DNI del paciente.
4. Si el DNI está mal escrito o no está registrado:
   - el programa dice qué está mal;
   - pide el DNI otra vez.
5. Con un DNI registrado, muestra:
   - el nombre completo y la edad del paciente;
   - una tabla con sus citas, o un aviso si no tiene ninguna;
   - el total de citas;
   - un resumen con las citas por estado y la tasa de cancelación.
6. Espera Enter para volver al menú.

### Ejemplo de lo que ve el médico

```
===== HISTORIAL DEL PACIENTE =====
DNI del paciente: 45678912
>> Paciente: Ana María Quispe Rojas — 36 años
Fecha       Hora   Médico                   Especialidad      Estado
08/12/2026  09:00  Luis Fernández Soto      Cardiología       Reservada
08/12/2026  15:00  Ana Ríos Paredes         Pediatría         Reservada
Total de citas: 2
Resumen: 2 citas | Reservadas: 2 | Atendidas: 0 | Canceladas: 0
Tasa de cancelación: 0.0 %
Presione Enter para volver al menú.
```

## Reglas

### DNI

- **Regla:** exactamente 8 números.
  - Mensaje si no se cumple: `>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.`
- **Regla:** el paciente debe estar registrado.
  - Mensaje si no se cumple: `>> Error: paciente no encontrado. Verifique el DNI.`

### Citas que se muestran

- **Regla:** se muestran las citas de todos los estados: Reservada, Cancelada y Atendida.
- **Regla:** se ordenan por fecha y hora, de la más antigua a la más reciente.
- **Regla:** cada fila muestra fecha, hora, médico, especialidad y estado.
- **Regla:** no se muestran diagnósticos ni otros datos clínicos (Ley 29733, protección de datos personales).
- Si el paciente no tiene citas: `>> El paciente no tiene citas registradas.`

### Resumen y tasa de cancelación

- Cuenta las citas del paciente por estado: Reservadas, Atendidas y Canceladas.
- **Fórmula:** tasa de cancelación = citas canceladas ÷ total de citas × 100, con un decimal.
- **Ejemplo:** 4 citas, de las que 1 está cancelada → 1 ÷ 4 × 100 = 25.0 %.

```
Resumen: 4 citas | Reservadas: 2 | Atendidas: 1 | Canceladas: 1
Tasa de cancelación: 25.0 %
```

- Mide al paciente, no la agenda del médico: sirve para ver si un paciente suele cancelar.
- Si el paciente no tiene citas, no se calcula: se muestra el aviso de que no tiene citas.

### Edad

- Son los años cumplidos a la fecha de hoy, calculados con la fecha de nacimiento.
- Si el paciente todavía no cumple años este año, se le resta uno.

## Pacientes de ejemplo

- **Ana María Quispe Rojas** (DNI 45678912): tiene citas.
- **Jorge Salas Medina** (DNI 41234567): tiene citas.
- **Rosa Lara Díaz** (DNI 47777777): no tiene citas; sirve para ver el aviso.
- Los datos se pierden al cerrar el programa.

## Límite conocido

- Las citas "Atendida" no aparecen en los datos de ejemplo, porque todavía no hay una opción para marcar una cita como atendida. Queda como mejora junto con HU08.

## Criterios de aceptación

- Busca al paciente por DNI. Si no existe, muestra el error.
- Lista las citas ordenadas por fecha, con médico, especialidad y estado.
- Muestra un resumen por estado y la tasa de cancelación del paciente.
- Solo el rol Médico ve esta opción.
