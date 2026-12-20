from decimal import Decimal

import pytest

from facturacion.emision import LineaVenta, Venta
from facturacion.impuestos import ResumenImpuestos, calcular_impuestos


def _venta_valida() -> Venta:
    return Venta(
        id="VTA-IMP-001",
        cliente_id="CLI-IMP-001",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-001",
                cantidad=2,
                precio_unitario=Decimal("125.50"),
            ),
            LineaVenta(
                producto_id="PROD-IMP-002",
                cantidad=1,
                precio_unitario=Decimal("49.00"),
            ),
        ],
    )


def test_C1_calcula_resumen_de_impuestos_con_base_imponible_impuesto_y_total():
    venta = _venta_valida()
    tasa_impuesto = Decimal("0.16")

    resumen = calcular_impuestos(venta, tasa_impuesto=tasa_impuesto)

    assert isinstance(resumen, ResumenImpuestos)
    assert resumen.base_imponible == Decimal("300.00")
    assert resumen.tasa_impuesto == tasa_impuesto
    assert resumen.importe_impuesto == Decimal("48.00")
    assert resumen.total == Decimal("348.00")


def test_C2_rechaza_entrada_que_no_es_una_venta():
    with pytest.raises(TypeError, match="instancia de Venta"):
        calcular_impuestos(object(), tasa_impuesto=Decimal("0.16"))


def test_C2_rechaza_venta_sin_lineas():
    venta = Venta(id="VTA-IMP-002", cliente_id="CLI-IMP-001", lineas=[])

    with pytest.raises(ValueError, match="al menos una línea"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))


def test_C2_rechaza_linea_con_cantidad_no_positiva():
    venta = Venta(
        id="VTA-IMP-003",
        cliente_id="CLI-IMP-001",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-001",
                cantidad=0,
                precio_unitario=Decimal("10.00"),
            )
        ],
    )

    with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))


def test_C2_rechaza_linea_con_precio_unitario_negativo():
    venta = Venta(
        id="VTA-IMP-004",
        cliente_id="CLI-IMP-001",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-001",
                cantidad=1,
                precio_unitario=Decimal("-1.00"),
            )
        ],
    )

    with pytest.raises(ValueError, match="precio_unitario no puede ser negativo"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))
