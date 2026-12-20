from decimal import Decimal

import pytest

from facturacion.emision import LineaVenta, Venta
from facturacion.impuestos import ResumenImpuestos, calcular_impuestos


def _venta_con_dos_lineas() -> Venta:
    return Venta(
        id="VTA-IMP-100",
        cliente_id="CLI-IMP-100",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-100",
                cantidad=2,
                precio_unitario=Decimal("125.50"),
            ),
            LineaVenta(
                producto_id="PROD-IMP-200",
                cantidad=1,
                precio_unitario=Decimal("49.00"),
            ),
        ],
    )


def test_calcular_impuestos_devuelve_resumen_con_base_imponible_impuesto_y_total_correctos():
    venta = _venta_con_dos_lineas()

    resumen = calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))

    assert isinstance(resumen, ResumenImpuestos)
    assert resumen.base_imponible == Decimal("300.00")
    assert resumen.tasa_impuesto == Decimal("0.16")
    assert resumen.importe_impuesto == Decimal("48.0000")
    assert resumen.total == Decimal("348.0000")


def test_calcular_impuestos_maneja_una_sola_linea_y_tasa_cero():
    venta = Venta(
        id="VTA-IMP-101",
        cliente_id="CLI-IMP-101",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-101",
                cantidad=1,
                precio_unitario=Decimal("10.00"),
            )
        ],
    )

    resumen = calcular_impuestos(venta, tasa_impuesto=Decimal("0"))

    assert resumen.base_imponible == Decimal("10.00")
    assert resumen.importe_impuesto == Decimal("0.00")
    assert resumen.total == Decimal("10.00")


def test_calcular_impuestos_rechaza_entrada_que_no_es_una_venta():
    with pytest.raises(TypeError, match="instancia de Venta"):
        calcular_impuestos(object(), tasa_impuesto=Decimal("0.16"))


def test_calcular_impuestos_rechaza_venta_sin_lineas():
    venta = Venta(id="VTA-IMP-102", cliente_id="CLI-IMP-102", lineas=[])

    with pytest.raises(ValueError, match="al menos una línea"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))


def test_calcular_impuestos_rechaza_linea_que_no_es_linea_venta():
    venta = Venta(
        id="VTA-IMP-103",
        cliente_id="CLI-IMP-103",
        lineas=["no-es-una-linea"],
    )

    with pytest.raises(TypeError, match="instancia de LineaVenta"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))


def test_calcular_impuestos_rechaza_linea_con_cantidad_cero():
    venta = Venta(
        id="VTA-IMP-104",
        cliente_id="CLI-IMP-104",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-104",
                cantidad=0,
                precio_unitario=Decimal("10.00"),
            )
        ],
    )

    with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))


def test_calcular_impuestos_rechaza_linea_con_precio_unitario_negativo():
    venta = Venta(
        id="VTA-IMP-105",
        cliente_id="CLI-IMP-105",
        lineas=[
            LineaVenta(
                producto_id="PROD-IMP-105",
                cantidad=1,
                precio_unitario=Decimal("-1.00"),
            )
        ],
    )

    with pytest.raises(ValueError, match="precio_unitario no puede ser negativo"):
        calcular_impuestos(venta, tasa_impuesto=Decimal("0.16"))


def test_calcular_impuestos_rechaza_tasa_impuesto_no_decimal():
    with pytest.raises(TypeError, match="tasa_impuesto debe ser una instancia de Decimal"):
        calcular_impuestos(_venta_con_dos_lineas(), tasa_impuesto=0.16)


def test_calcular_impuestos_rechaza_tasa_impuesto_negativa():
    with pytest.raises(ValueError, match="tasa_impuesto no puede ser negativa"):
        calcular_impuestos(_venta_con_dos_lineas(), tasa_impuesto=Decimal("-0.01"))
