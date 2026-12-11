from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from itertools import count
from typing import Callable, List, Optional


_factura_seq = count(1)


@dataclass(frozen=True)
class LineaVenta:
    producto_id: str
    cantidad: int
    precio_unitario: Decimal


@dataclass(frozen=True)
class Venta:
    id: str
    cliente_id: str
    lineas: List[LineaVenta]


@dataclass(frozen=True)
class Factura:
    id: str
    venta_id: str
    estado: str
    pdf_visual: Optional[bytes] = None


GeneradorPdf = Callable[[Venta], bytes]


def _validar_venta(venta: Venta) -> None:
    if not isinstance(venta, Venta):
        raise TypeError("venta debe ser una instancia de Venta")
    if not venta.id:
        raise ValueError("la venta debe tener un identificador")
    if not venta.cliente_id:
        raise ValueError("la venta debe tener un cliente_id")
    if not venta.lineas:
        raise ValueError("la venta debe incluir al menos una línea")
    for linea in venta.lineas:
        if not isinstance(linea, LineaVenta):
            raise TypeError("cada línea debe ser una instancia de LineaVenta")
        if not linea.producto_id:
            raise ValueError("cada línea debe tener un producto_id")
        if linea.cantidad <= 0:
            raise ValueError("la cantidad debe ser mayor que cero")
        if linea.precio_unitario < Decimal("0"):
            raise ValueError("el precio_unitario no puede ser negativo")


def _generar_pdf_visual(venta: Venta, generador_pdf: Optional[GeneradorPdf]) -> Optional[bytes]:
    if generador_pdf is None:
        return None
    if not callable(generador_pdf):
        raise TypeError("generador_pdf debe ser invocable")
    pdf_visual = generador_pdf(venta)
    if pdf_visual is None:
        raise ValueError("el generador_pdf debe devolver contenido PDF")
    if not isinstance(pdf_visual, (bytes, bytearray)):
        raise TypeError("el contenido PDF debe ser bytes")
    pdf_visual = bytes(pdf_visual)
    if not pdf_visual:
        raise ValueError("el contenido PDF no puede estar vacío")
    return pdf_visual


def emitir(venta: Venta, *, generador_pdf=None) -> Factura:
    _validar_venta(venta)
    pdf_visual = _generar_pdf_visual(venta, generador_pdf)
    factura_id = f"FAC-{next(_factura_seq):06d}"
    return Factura(
        id=factura_id,
        venta_id=venta.id,
        estado="timbrada",
        pdf_visual=pdf_visual,
    )
