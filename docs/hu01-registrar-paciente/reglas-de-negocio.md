# HU01 Registrar paciente: reglas de negocio

## Para qué sirve

- Admisión registra a un paciente con sus datos, para tenerlos en un solo lugar y no depender del cuaderno.

## Quién puede hacerlo

- **Admisión:** ve la opción "1. Registrar paciente".
- **Médico y Administrador:** no ven esa opción.

## Cómo se registra un paciente

1. En la pantalla de inicio, la persona elige "1. Admisión".
2. Elige "1. Registrar paciente".
3. El programa pide los datos, uno por uno, en este orden:
   - DNI
   - nombres
   - apellidos
   - teléfono
   - fecha de nacimiento
4. Si un dato está mal:
   - el programa dice qué está mal;
   - pide ese mismo dato otra vez;
   - los datos ya escritos se conservan.
5. Al terminar, muestra el paciente registrado y espera Enter para volver al menú.

### Ejemplo de lo que ve Admisión

```
===== REGISTRAR PACIENTE =====
DNI (8 dígitos): 46666666
Nombres: Ana
Apellidos: Torres Vega
Teléfono (9 dígitos): 987654321
Fecha de nacimiento (DD/MM/AAAA): 14/03/1990
>> Paciente registrado: Ana Torres Vega (DNI 46666666)
Presione Enter para volver al menú.
```

## Reglas de cada dato

### DNI

- **Regla:** exactamente 8 números.
  - Mensaje si no se cumple: `>> Error: el DNI debe tener 8 dígitos numéricos. Intente de nuevo.`
- **Regla:** cada paciente tiene un DNI distinto. Un DNI ya registrado no se acepta.
  - Mensaje si no se cumple: `>> Error: el DNI ya está registrado. Ingrese otro DNI.`

### Nombres y apellidos

- **Regla:** se escriben los dos; ninguno queda en blanco.
  - Mensaje si no se cumple: `>> Error: ingrese nombres y apellidos.`

### Teléfono

- **Regla:** exactamente 9 números.
  - Mensaje si no se cumple: `>> Error: el teléfono debe tener 9 dígitos numéricos.`

### Fecha de nacimiento

- **Regla:** formato DD/MM/AAAA.
  - Mensaje si no se cumple: `>> Error: la fecha debe tener el formato DD/MM/AAAA.`
- **Regla:** no puede ser una fecha futura.
  - Mensaje si no se cumple: `>> Error: la fecha de nacimiento no puede ser futura.`

## Reglas dentro de la clase

- `Paciente` revisa el DNI y la fecha de nacimiento al crearse (`validar()`), aunque no se cree desde la pantalla.
- El DNI, el teléfono y la fecha de nacimiento son de solo lectura: no se cambian después del registro.

## Búsqueda del paciente

- Al consultar el historial (HU06), el paciente se busca por DNI o por parte de su nombre. Ver `docs/hu06-historial-paciente/`.

## Pacientes de ejemplo

- El programa empieza con cuatro pacientes ficticios:
  - **Ana María Quispe Rojas:** DNI 45678912
  - **Jorge Salas Medina:** DNI 41234567
  - **Rosa Lara Díaz:** DNI 47777777
  - **Pedro Quispe Lara:** DNI 43333333
- Sus DNI ya están ocupados: sirven para ver el rechazo de un DNI repetido.
- Los pacientes registrados se pierden al cerrar el programa.

## Criterios de aceptación

- Pide DNI, nombres, apellidos, teléfono y fecha de nacimiento.
- El DNI tiene 8 dígitos numéricos.
- No permite un DNI ya registrado: muestra "El DNI ya está registrado".
- No permite campos vacíos.
- Al terminar, muestra "Paciente registrado".
