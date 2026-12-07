class AgendaloError(ValueError):
    """Error base del sistema. Hereda de ValueError para que los except ValueError que ya existen lo sigan capturando."""


class DatoInvalidoError(AgendaloError):
    """Un dato ingresado no cumple su formato o su regla."""


class RegistroDuplicadoError(AgendaloError):
    """Se intenta registrar algo que ya existe, por ejemplo un CMP o un DNI repetido."""
