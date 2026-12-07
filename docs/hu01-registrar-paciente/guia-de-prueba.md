# Guía de prueba: registrar paciente

## Cómo abrir el programa

En la terminal, dentro de la carpeta `agendalo`, escribe:

```
PYTHONPATH=src python3 -m agendalo
```

En Windows (PowerShell): `$env:PYTHONPATH="src"; python -m agendalo`.

- Para llegar a "Registrar paciente":
  1. escribe `1` y Enter (Admisión);
  2. escribe `1` y Enter (Registrar paciente).
- El DNI 45678912 ya está registrado (Ana María Quispe Rojas).

## Preguntas

Cada pregunta empieza en "Registrar paciente", salvo la 8.

### 1. ¿Puedo registrar un paciente con datos correctos?

| El programa pide | Escribe |
|---|---|
| DNI | `46666666` |
| Nombres | `Ana` |
| Apellidos | `Torres Vega` |
| Teléfono | `987654321` |
| Fecha de nacimiento | `14/03/1990` |

Deberías ver:

```
>> Paciente registrado: Ana Torres Vega (DNI 46666666)
```

### 2. ¿Rechaza un DNI que no tiene 8 números?

- En DNI escribe `4567`.
- Deberías ver:
  - `>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.`
  - otra vez `DNI (8 dígitos):`

### 3. ¿Rechaza un DNI ya registrado?

- En DNI escribe `45678912`.
- Deberías ver:
  - `>> Error: el DNI ya está registrado. Ingrese otro DNI.`
  - otra vez `DNI (8 dígitos):`

### 4. ¿Pide los nombres y apellidos si los dejo en blanco?

- En DNI escribe `46666666`.
- En Nombres presiona solo Enter: `>> Error: ingrese nombres y apellidos.`
- Escribe `Ana`. En Apellidos presiona solo Enter: el mismo mensaje.

### 5. ¿Rechaza un teléfono que no tiene 9 números?

- En Teléfono escribe `987654`.
- Deberías ver:
  - `>> Error: el teléfono debe tener 9 dígitos numéricos.`
  - otra vez `Teléfono (9 dígitos):`

### 6. ¿Rechaza una fecha mal escrita?

- En Fecha de nacimiento escribe `1995-05-05`.
- Deberías ver:
  - `>> Error: la fecha debe tener el formato DD/MM/AAAA.`
  - otra vez `Fecha de nacimiento (DD/MM/AAAA):`

### 7. ¿Rechaza una fecha futura?

- En Fecha de nacimiento escribe `01/01/2099`.
- Deberías ver:
  - `>> Error: la fecha de nacimiento no puede ser futura.`
  - otra vez `Fecha de nacimiento (DD/MM/AAAA):`

### 8. ¿Solo Admisión ve "Registrar paciente"?

- En la pantalla de inicio escribe `1` (Admisión): aparece `1. Registrar paciente`.
- Escribe `0` y luego `2` (Médico): no aparece.
- Escribe `0` y luego `3` (Administrador): no aparece.

### 9. ¿Encuentro al paciente nuevo en el historial?

- Termina la pregunta 1 y vuelve al inicio.
- Entra a `2` (Médico), elige `6` y escribe `torres`.
- Deberías ver `>> Paciente: Ana Torres Vega — <edad> años` y `>> El paciente no tiene citas registradas.`
