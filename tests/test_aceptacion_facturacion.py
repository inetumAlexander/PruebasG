from decimal import Decimal

from facturacion.emision import Factura, LineaVenta, Venta, emitir


def test_C1_emite_factura_timbrada_asociada_a_la_venta():
    venta = Venta(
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

    factura = emitir(venta)

    assert isinstance(factura, Factura)
    assert factura.id
    assert factura.venta_id == venta.id
    assert factura.estado in {"timbrada", "emitida y timbrada"}
