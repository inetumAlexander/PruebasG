from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from facturacion.emision import LineaVenta, Venta


@dataclass(frozen=True)
class ResumenImpuestos:
    base_imponible: Decimal
    tasa_impuesto: Decimal
    importe_impuesto: Decimal
    total: Decimal


def _validar_tasa_impuesto(tasa_impuesto: Decimal) -> None:
    if not isinstance(tasa_impuesto, Decimal):
        raise TypeError("tasa_impuesto debe ser una instancia de Decimal")
    if tasa_impuesto < Decimal("0"):
        raise ValueError("tasa_impuesto no puede ser negativa")


def _validar_venta_para_impuestos(venta: Venta) -> None:
    if not isinstance(venta, Venta):
        raise TypeError("venta debe ser una instancia de Venta")
    if not venta.lineas:
        raise ValueError("la venta debe incluir al menos una línea")
    for linea in venta.lineas:
        if not isinstance(linea, LineaVenta):
            raise TypeError("cada línea debe ser una instancia de LineaVenta")
        if linea.cantidad <= 0:
            raise ValueError("la cantidad debe ser mayor que cero")
        if linea.precio_unitario < Decimal("0"):
            raise ValueError("el precio_unitario no puede ser negativo")


def calcular_impuestos(venta: Venta, *, tasa_impuesto: Decimal) -> ResumenImpuestos:
    _validar_venta_para_impuestos(venta)
    _validar_tasa_impuesto(tasa_impuesto)

    base_imponible = sum(
        (linea.precio_unitario * Decimal(linea.cantidad) for linea in venta.lineas),
        Decimal("0"),
    )
    importe_impuesto = base_imponible * tasa_impuesto
    total = base_imponible + importe_impuesto

    return ResumenImpuestos(
        base_imponible=base_imponible,
        tasa_impuesto=tasa_impuesto,
        importe_impuesto=importe_impuesto,
        total=total,
    )
