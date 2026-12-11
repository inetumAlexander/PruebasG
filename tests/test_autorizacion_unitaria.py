import pytest

from seguridad.autorizacion import AccessDeniedError, Identidad, Usuario, verificar_acceso


def _usuario_base(*, tipo_identidad: str = "corporativa", permisos=None, rol: str = "analista") -> Usuario:
    return Usuario(
        id="usr-100",
        identidad=Identidad(valor="usuario@empresa.com", tipo=tipo_identidad),
        rol=rol,
        permisos=frozenset(permisos or {"leer_reporte", "exportar_reporte"}),
    )


def test_verificar_acceso_autoriza_una_accion_incluida_en_los_permisos():
    usuario = _usuario_base()

    resultado = verificar_acceso(usuario, "leer_reporte")

    assert resultado is None


def test_verificar_acceso_rechaza_una_accion_no_incluida_en_los_permisos():
    usuario = _usuario_base(permisos={"leer_reporte"})

    with pytest.raises(AccessDeniedError, match="no está permitida"):
        verificar_acceso(usuario, "eliminar_reporte")


def test_verificar_acceso_rechaza_identidad_no_admitida_aunque_la_accion_este_permitida():
    usuario = _usuario_base(tipo_identidad="personal", permisos={"leer_reporte"})

    with pytest.raises(AccessDeniedError, match="identidad no está autorizada"):
        verificar_acceso(usuario, "leer_reporte")


def test_verificar_acceso_rechaza_accion_vacia():
    usuario = _usuario_base()

    with pytest.raises(ValueError, match="cadena no vacía"):
        verificar_acceso(usuario, "")


def test_verificar_acceso_rechaza_accion_no_string():
    usuario = _usuario_base()

    with pytest.raises(ValueError, match="cadena no vacía"):
        verificar_acceso(usuario, None)


def test_verificar_acceso_rechaza_usuario_que_no_es_instancia_de_usuario():
    with pytest.raises(TypeError, match="instancia de Usuario"):
        verificar_acceso(object(), "leer_reporte")


def test_verificar_acceso_rechaza_usuario_con_identidad_invalida():
    usuario = Usuario(
        id="usr-101",
        identidad="no-es-identidad",
        rol="analista",
        permisos=frozenset({"leer_reporte"}),
    )

    with pytest.raises(TypeError, match="usuario\.identidad debe ser una instancia de Identidad"):
        verificar_acceso(usuario, "leer_reporte")


def test_verificar_acceso_permite_identidad_entra_id_con_accion_autorizada():
    usuario = _usuario_base(tipo_identidad="entra_id", permisos={"exportar_reporte"})

    resultado = verificar_acceso(usuario, "exportar_reporte")

    assert resultado is None
