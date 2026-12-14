"""Registro de versiones del modelo (M0) para el Paquete Técnico-científico M&S v1 (E16)."""

from dataclasses import dataclass, field
from typing import Callable, Dict


@dataclass
class ModelVersion:
    """Metadatos y función dinámica pura de una versión del modelo o referente externo."""

    id: str  # Ej: "v0", "v1", "lit-Manwell1993"
    semver: str  # Ej: "0.1.0", "1.0.0"
    rhs: Callable  # f(t, x, p) -> dx/dt (o mapa discreto)
    params: Dict[str, tuple]  # nombre -> (valor, unidad, min, max)
    ecuaciones: str  # Expresión en LaTeX o texto
    supuestos: list = field(default_factory=list)
    cambios: str = ""  # Qué cambia respecto a la versión anterior y por qué
    fuente: str = "propio"  # "propio" o cita completa APA 7 con DOI


REGISTRY: Dict[str, ModelVersion] = {}


def register(mv: ModelVersion) -> ModelVersion:
    """Registra una versión del modelo en REGISTRY por su identificador."""
    REGISTRY[mv.id] = mv
    return mv
