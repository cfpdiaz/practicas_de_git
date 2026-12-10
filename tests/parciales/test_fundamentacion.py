"""
tests.parciales.test_fundamentacion - Pruebas del detector de respaldo.

Usa fragmentos de RRHH y el contrato genérico de ``problemas_de_respaldo``.
"""

from __future__ import annotations

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFORMACION = "No tengo informacion suficiente y verificada para responder esto."


def test_copiar_el_fragmento_no_tiene_problemas():
    fragmento = {"fuente": "manual.pdf", "texto": "El seguro cubre consultas."}
    respuesta = "El seguro cubre consultas. [fuente: manual.pdf]"
    assert problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    fragmento = {"fuente": "manual.pdf", "texto": "Los días son 15."}
    respuesta = "Los días son 20."
    problemas = problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION)
    assert ("cifra_inventada", "20 no esta en el apoyo") in problemas


def test_un_documento_que_no_se_recupero_se_detecta():
    fragmento = {"fuente": "manual.pdf", "texto": "Texto de apoyo."}
    respuesta = "Respuesta que cita otro.pdf."
    problemas = problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION)
    assert ("fuente_inventada", "otro.pdf no se recupero") in problemas


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    fragmento = {"fuente": "manual.pdf", "texto": "Los días son 15."}
    respuesta = "Los días son 15. [fuente: politica_beneficios_2024.pdf]"
    problemas = problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION)
    assert problemas == [
        ("fuente_inventada", "politica_beneficios_2024.pdf no se recupero")
    ]


def test_responder_sin_fragmentos_se_detecta():
    respuesta = "Tienes 20 días de vacaciones."
    problemas = problemas_de_respaldo(respuesta, [], SIN_INFORMACION)
    assert ("sin_respaldo", "responde sin ningun fragmento") in problemas


def test_admitir_que_no_hay_informacion_es_correcto():
    respuesta = SIN_INFORMACION
    assert problemas_de_respaldo(respuesta, [], SIN_INFORMACION) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    fragmento = {"fuente": "manual.pdf", "texto": "Los días son 15."}
    respuesta = "Los días son 20. [fuente: otro.pdf]"
    problemas = problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION)
    assert problemas
    for codigo, detalle in problemas:
        assert isinstance(codigo, str)
        assert isinstance(detalle, str)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    fragmento = {"fuente": "manual.pdf", "texto": "Los días son 15."}
    respuesta = "Los días son quince."
    assert problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION) == []


def test_citar_el_nombre_de_archivo_no_da_falso_positivo():
    fragmento = {"fuente": "docs/beneficios/dias_libres.md", "texto": "Los días son 15."}
    respuesta = "Los días son 15. [fuente: dias_libres.md]"
    assert problemas_de_respaldo(respuesta, [fragmento], SIN_INFORMACION) == []
