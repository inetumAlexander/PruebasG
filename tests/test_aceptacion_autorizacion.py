import pytest

from seguridad.autorizacion import AccessDeniedError, Identidad, Usuario, verificar_acceso


def test_C1_deniega_acceso_cuando_la_accion_no_esta_en_los_permisos_del_usuario():
    usuario = Usuario(
        id="usr-001",
        identidad=Identidad(valor="usuario@empresa.com", tipo="corporativa"),
        rol="analista",
        permisos=frozenset({"leer_reporte", "exportar_reporte"}),
    )

    with pytest.raises(AccessDeniedError):
        verificar_acceso(usuario, "eliminar_reporte")


def test_C2_autoriza_acceso_cuando_la_accion_esta_en_los_permisos_del_usuario():
    usuario = Usuario(
        id="usr-002",
        identidad=Identidad(valor="usuario@empresa.com", tipo="corporativa"),
        rol="analista",
        permisos=frozenset({"leer_reporte", "exportar_reporte"}),
    )

    resultado = verificar_acceso(usuario, "leer_reporte")

    assert resultado is None


def test_C3_rechaza_acceso_para_identidad_que_no_es_corporativa_ni_entra_id_aunque_la_accion_este_permitida():
    usuario = Usuario(
        id="usr-003",
        identidad=Identidad(valor="usuario@gmail.com", tipo="personal"),
        rol="analista",
        permisos=frozenset({"leer_reporte"}),
    )

    with pytest.raises(AccessDeniedError):
        verificar_acceso(usuario, "leer_reporte")
