from decimal import Decimal

import pytest

from facturacion.emision import Factura, LineaVenta, Venta, emitir


class GeneradorPdfDoble:
    def __init__(self, retorno):
        self.retorno = retorno
        self.llamadas = []

    def __call__(self, venta):
        self.llamadas.append(venta)
        return self.retorno


def _venta_valida() -> Venta:
    return Venta(
        id="VTA-100",
        cliente_id="CLI-200",
        lineas=[
            LineaVenta(
                producto_id="PROD-300",
                cantidad=2,
                precio_unitario=Decimal("125.50"),
            )
        ],
    )


def _obtener_pdf_visual(factura: Factura):
    for nombre in ("pdf_visual", "pdf", "contenido_pdf", "referencia_pdf"):
        if hasattr(factura, nombre):
            return getattr(factura, nombre)
    return None


def test_C1_al_emitir_una_venta_valida_la_factura_contiene_el_pdf_visual_devuelto_por_el_generador():
    venta = _venta_valida()
    pdf_esperado = b"PDF-VISUAL-DE-MUESTRA"
    generador_pdf = GeneradorPdfDoble(pdf_esperado)

    factura = emitir(venta, generador_pdf=generador_pdf)

    assert isinstance(factura, Factura)
    pdf_visual = _obtener_pdf_visual(factura)
    assert pdf_visual is not None
    assert pdf_visual == pdf_esperado
    assert pdf_visual != b""
    assert factura.venta_id == venta.id


def test_C2_al_emitir_una_venta_valida_el_generador_pdf_se_invoca_una_sola_vez_con_la_venta_procesada():
    venta = _venta_valida()
    generador_pdf = GeneradorPdfDoble(b"PDF-VISUAL-DE-MUESTRA")

    emitir(venta, generador_pdf=generador_pdf)

    assert generador_pdf.llamadas == [venta]
    assert len(generador_pdf.llamadas) == 1
