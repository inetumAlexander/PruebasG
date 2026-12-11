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


def venta_valida() -> Venta:
    return Venta(
        id="VTA-PDF-001",
        cliente_id="CLI-PDF-001",
        lineas=[
            LineaVenta(
                producto_id="PROD-PDF-001",
                cantidad=1,
                precio_unitario=Decimal("10.00"),
            )
        ],
    )


def test_emitir_con_generador_pdf_asocia_bytes_no_vacios_a_la_factura():
    venta = venta_valida()
    generador_pdf = GeneradorPdfDoble(b"PDF-VISUAL")

    factura = emitir(venta, generador_pdf=generador_pdf)

    assert isinstance(factura, Factura)
    assert factura.venta_id == venta.id
    assert factura.pdf_visual == b"PDF-VISUAL"
    assert factura.pdf_visual is not None
    assert factura.pdf_visual != b""
    assert generador_pdf.llamadas == [venta]


def test_emitir_sin_generador_pdf_deja_pdf_visual_en_none():
    factura = emitir(venta_valida())

    assert factura.pdf_visual is None


def test_emitir_rechaza_generador_pdf_no_invocable():
    with pytest.raises(TypeError, match="generador_pdf debe ser invocable"):
        emitir(venta_valida(), generador_pdf=123)


def test_emitir_rechaza_generador_pdf_que_devuelve_none():
    def generador_pdf(venta):
        return None

    with pytest.raises(ValueError, match="devolver contenido PDF"):
        emitir(venta_valida(), generador_pdf=generador_pdf)


def test_emitir_rechaza_generador_pdf_que_devuelve_texto():
    def generador_pdf(venta):
        return "no-bytes"

    with pytest.raises(TypeError, match="contenido PDF debe ser bytes"):
        emitir(venta_valida(), generador_pdf=generador_pdf)


def test_emitir_rechaza_generador_pdf_que_devuelve_bytes_vacios():
    def generador_pdf(venta):
        return b""

    with pytest.raises(ValueError, match="no puede estar vacío"):
        emitir(venta_valida(), generador_pdf=generador_pdf)


def test_emitir_convierte_bytearray_a_bytes_en_la_factura():
    def generador_pdf(venta):
        return bytearray(b"PDF-BYTEARRAY")

    factura = emitir(venta_valida(), generador_pdf=generador_pdf)

    assert factura.pdf_visual == b"PDF-BYTEARRAY"
    assert isinstance(factura.pdf_visual, bytes)
