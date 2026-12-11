from decimal import Decimal

import pytest

from facturacion import Factura, LineaVenta, Venta, emitir


def _venta_valida() -> Venta:
    return Venta(
        id="VTA-001",
        cliente_id="CLI-123",
        lineas=[
            LineaVenta(
                producto_id="PROD-001",
                cantidad=2,
                precio_unitario=Decimal("125.50"),
            )
        ],
    )


def test_emitir_devuelve_factura_timbrada_asociada_a_la_venta():
    venta = _venta_valida()

    factura = emitir(venta)

    assert isinstance(factura, Factura)
    assert factura.venta_id == venta.id
    assert factura.estado in {"timbrada", "emitida y timbrada"}
    assert factura.id.startswith("FAC-")


def test_emitir_asigna_identificadores_distintos_en_invocaciones_consecutivas():
    venta = _venta_valida()

    factura_1 = emitir(venta)
    factura_2 = emitir(venta)

    assert factura_1.id != factura_2.id
    assert factura_1.venta_id == factura_2.venta_id == venta.id


def test_emitir_rechaza_venta_sin_lineas():
    venta = Venta(id="VTA-002", cliente_id="CLI-123", lineas=[])

    with pytest.raises(ValueError, match="al menos una línea"):
        emitir(venta)


def test_emitir_rechaza_linea_con_cantidad_cero():
    venta = Venta(
        id="VTA-003",
        cliente_id="CLI-123",
        lineas=[
            LineaVenta(
                producto_id="PROD-001",
                cantidad=0,
                precio_unitario=Decimal("10.00"),
            )
        ],
    )

    with pytest.raises(ValueError, match="cantidad debe ser mayor que cero"):
        emitir(venta)


def test_emitir_rechaza_linea_con_precio_negativo():
    venta = Venta(
        id="VTA-004",
        cliente_id="CLI-123",
        lineas=[
            LineaVenta(
                producto_id="PROD-001",
                cantidad=1,
                precio_unitario=Decimal("-1.00"),
            )
        ],
    )

    with pytest.raises(ValueError, match="precio_unitario no puede ser negativo"):
        emitir(venta)


def test_emitir_rechaza_objeto_que_no_es_venta():
    with pytest.raises(TypeError, match="instancia de Venta"):
        emitir("no-es-una-venta")
