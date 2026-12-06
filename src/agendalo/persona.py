from abc import ABC, abstractmethod


class Persona(ABC):
    """Una persona de la clínica, con sus nombres y apellidos."""

    def __init__(self, nombres, apellidos):
        self.__nombres = nombres
        self.__apellidos = apellidos

    @property
    def nombres(self):
        """Devuelve los nombres. Son de solo lectura."""
        return self.__nombres

    @property
    def apellidos(self):
        """Devuelve los apellidos. Son de solo lectura."""
        return self.__apellidos

    def nombre_completo(self):
        """Devuelve los nombres y los apellidos juntos."""
        return f"{self.__nombres} {self.__apellidos}"

    @abstractmethod
    def describir(self):
        """Devuelve el texto con el que el programa presenta a la persona."""

    @abstractmethod
    def validar(self):
        """Revisa las reglas propias de cada tipo de persona. Lanza DatoInvalidoError si alguna falla."""
