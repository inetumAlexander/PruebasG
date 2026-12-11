from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet


@dataclass(frozen=True)
class Identidad:
    valor: str
    tipo: str


@dataclass(frozen=True)
class Usuario:
    id: str
    identidad: Identidad
    rol: str
    permisos: FrozenSet[str]


class AccessDeniedError(Exception):
    """Se lanza cuando una acción no está autorizada para el usuario."""


_IDENTIDADES_ADMITIDAS = {"corporativa", "entra_id"}


def verificar_acceso(usuario: Usuario, accion: str) -> None:
    if not isinstance(usuario, Usuario):
        raise TypeError("usuario debe ser una instancia de Usuario")
    if not isinstance(usuario.identidad, Identidad):
        raise TypeError("usuario.identidad debe ser una instancia de Identidad")
    if not isinstance(accion, str) or not accion:
        raise ValueError("accion debe ser una cadena no vacía")

    if usuario.identidad.tipo not in _IDENTIDADES_ADMITIDAS:
        raise AccessDeniedError("la identidad no está autorizada")

    if accion not in usuario.permisos:
        raise AccessDeniedError("la acción no está permitida para el usuario")

    return None
