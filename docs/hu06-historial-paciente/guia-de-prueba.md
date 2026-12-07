# Guía de prueba: consultar historial del paciente

## Cómo abrir el programa

En la terminal, dentro de la carpeta `agendalo`, escribe:

```
PYTHONPATH=src python3 -m agendalo
```

En Windows (PowerShell): `$env:PYTHONPATH="src"; python -m agendalo`.

- El programa ya tiene pacientes y citas de ejemplo, aunque no los muestra al abrir:
  - **Ana María Quispe Rojas:** DNI 45678912, con dos citas.
  - **Rosa Lara Díaz:** DNI 47777777, sin citas.
- Para llegar a "Consultar historial del paciente":
  1. escribe `2` y Enter (Médico);
  2. escribe `6` y Enter (Consultar historial del paciente).
- Las fechas de las citas cambian según el día en que pruebes: siempre son el próximo martes.

## Preguntas

Cada pregunta empieza en "Consultar historial del paciente", salvo la 5 y la 6.

### 1. ¿Muestra el historial de un paciente con citas?

- En DNI o nombre del paciente escribe `45678912`.
- Deberías ver:

```
>> Paciente: Ana María Quispe Rojas — <edad> años
Fecha       Hora   Médico                   Especialidad      Estado
<martes>    09:00  Luis Fernández Soto      Cardiología       Reservada
<martes>    15:00  Ana Ríos Paredes         Pediatría         Reservada
Total de citas: 2
Resumen: 2 citas | Reservadas: 2 | Atendidas: 0 | Canceladas: 0
Tasa de cancelación: 0.0 %
```

### 2. ¿Rechaza un DNI mal escrito?

- En DNI o nombre del paciente escribe `123`.
- Deberías ver:
  - `>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.`
  - otra vez `DNI o nombre del paciente:`

### 3. ¿Avisa si el paciente no está registrado?

- En DNI o nombre del paciente escribe `99999999`.
- Deberías ver:
  - `>> Error: paciente no encontrado. Verifique el DNI.`
  - otra vez `DNI o nombre del paciente:`

### 4. ¿Avisa si el paciente no tiene citas?

- En DNI o nombre del paciente escribe `47777777`.
- Deberías ver:
  - `>> Paciente: Rosa Lara Díaz — <edad> años`
  - `>> El paciente no tiene citas registradas.`

### 5. ¿Solo el Médico ve "Consultar historial del paciente"?

- En la pantalla de inicio escribe `1` (Admisión): no aparece la opción 6.
- Escribe `0` y luego `3` (Administrador): tampoco aparece.
- Escribe `0` y luego `2` (Médico): aquí sí aparece `6. Consultar historial del paciente`.

### 6. ¿Muestra también las citas canceladas, en orden?

- Primero cancela una cita: vuelve al inicio, entra a `1` (Admisión), elige `5` y cancela `C0001` con `S`.
- Vuelve al inicio, entra a `2` (Médico), elige `6` y escribe `45678912`.
- Deberías ver la cita de las 09:00 con estado `Cancelada`, antes que la de las 15:00.
- Y el resumen con el cálculo (1 cancelada ÷ 2 citas × 100):

```
Resumen: 2 citas | Reservadas: 1 | Atendidas: 0 | Canceladas: 1
Tasa de cancelación: 50.0 %
```

### 7. ¿Busca por nombre con un solo resultado?

- En DNI o nombre del paciente escribe `salas`.
- Deberías ver directamente `>> Paciente: Jorge Salas Medina — <edad> años` y su historial.

### 8. ¿Deja elegir si hay varios pacientes con ese nombre?

- En DNI o nombre del paciente escribe `quispe` (en minúsculas también funciona).
- Deberías ver:

```
Pacientes encontrados:
  1. Ana María Quispe Rojas (DNI 45678912)
  2. Pedro Quispe Lara (DNI 43333333)
Elija el número del paciente:
```

- Escribe `3`: `>> Error: opción no válida. Elija un número de la lista.`
- Escribe `2`: aparece el historial de Pedro Quispe Lara.

### 9. ¿Avisa si ningún nombre coincide?

- En DNI o nombre del paciente escribe `Gómez`.
- Deberías ver:
  - `>> Error: ningún paciente coincide con ese nombre.`
  - otra vez `DNI o nombre del paciente:`
