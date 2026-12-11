from abc import ABC, abstractmethod


class Reportable(ABC):
    """Interfaz: solo define qué métodos deben tener las clases que la usan, sin datos ni código."""

    @abstractmethod
    def generar_reporte(self):
        """Devuelve una línea de texto con el resumen del objeto."""
