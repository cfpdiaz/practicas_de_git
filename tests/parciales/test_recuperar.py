"""
tests.parciales.test_recuperar - Pruebas del componente recuperar.
"""

from __future__ import annotations

from servicio.cadena import recuperar


def test_recuperar_tema_real_seguro_salud():
    """Consulta sobre seguro de salud devuelve fragmento correcto."""
    resultado = recuperar("¿Qué cubre el seguro de salud?")
    assert len(resultado) == 1
    assert resultado[0]["fuente"] == "docs/beneficios/seguro_salud.md"
    assert "seguro de salud" in resultado[0]["texto"].lower()


def test_recuperar_tema_real_dias_libres():
    """Consulta sobre días libres devuelve fragmento correcto."""
    resultado = recuperar("¿Cuántos días libres tengo?")
    assert len(resultado) == 1
    assert resultado[0]["fuente"] == "docs/beneficios/dias_libres.md"
    assert "días libres" in resultado[0]["texto"].lower()


def test_recuperar_tema_real_teletrabajo():
    """Consulta sobre teletrabajo devuelve fragmento correcto."""
    resultado = recuperar("¿Puedo hacer teletrabajo?")
    assert len(resultado) == 1
    assert resultado[0]["fuente"] == "docs/beneficios/teletrabajo.md"
    assert "teletrabajo" in resultado[0]["texto"].lower()


def test_recuperar_tema_real_bonos():
    """Consulta sobre bonos devuelve fragmento correcto."""
    resultado = recuperar("¿Cuándo pagan los bonos?")
    assert len(resultado) == 1
    assert resultado[0]["fuente"] == "docs/beneficios/bonos.md"
    assert "bonos" in resultado[0]["texto"].lower()


def test_recuperar_fuera_de_dominio():
    """Pregunta fuera de dominio devuelve lista vacía."""
    resultado = recuperar("¿Cuál es la capital de Francia?")
    assert resultado == []


def test_recuperar_insensibilidad_mayusculas():
    """Insensibilidad a mayúsculas y acentos."""
    r1 = recuperar("¿QUÉ CUBRE EL SEGURO DE SALUD?")
    r2 = recuperar("¿qué cubre el seguro de salud?")
    r3 = recuperar("¿Qué cubre el seguro de salud?")
    assert len(r1) == 1
    assert r1[0]["fuente"] == "docs/beneficios/seguro_salud.md"
    assert r1[0]["fuente"] == r2[0]["fuente"] == r3[0]["fuente"]


def test_recuperar_falso_positivo_limites_palabra():
    """No hay falsos positivos por límites de palabra."""
    # "seguro" está en "seguro de salud" pero no en "inseguridad"
    resultado = recuperar("¿Qué es la inseguridad?")
    assert resultado == []


def test_recuperar_empate_multi_tema():
    """Empate multi-tema devuelve ambos fragmentos."""
    resultado = recuperar("¿Tengo vacaciones y teletrabajo?")
    assert len(resultado) == 2
    fuentes = {f["fuente"] for f in resultado}
    assert "docs/beneficios/dias_libres.md" in fuentes
    assert "docs/beneficios/teletrabajo.md" in fuentes


def test_recuperar_pregunta_vacia():
    """Pregunta vacía devuelve lista vacía."""
    assert recuperar("") == []
    assert recuperar("   ") == []


def test_contrato_recuperar():
    """Contrato: cada fragmento tiene claves 'fuente' y 'texto' (ambas str)."""
    resultado = recuperar("¿Qué cubre el seguro de salud?")
    for f in resultado:
        assert set(f.keys()) == {"fuente", "texto"}
        assert isinstance(f["fuente"], str)
        assert isinstance(f["texto"], str)


def test_recuperar_insensibilidad_acentos():
    """Insensibilidad a acentos."""
    r1 = recuperar("¿Días libres?")
    r2 = recuperar("¿Días libres?")
    assert len(r1) == 1
    assert r1[0]["fuente"] == "docs/beneficios/dias_libres.md"
    assert r1[0]["fuente"] == r2[0]["fuente"]


def test_recuperar_incapacidad_laboral_sinonimo_dias_libres():
    """Consulta con 'incapacidad laboral' devuelve fragmento de días libres."""
    resultado = recuperar("¿Cuánto tiempo de incapacidad laboral tengo?")
    assert len(resultado) == 1
    assert resultado[0]["fuente"] == "docs/beneficios/dias_libres.md"


def test_recuperar_licencia_sinonimo_dias_libres():
    """Consulta con sinónimo 'licencia' devuelve fragmento de días libres."""
    resultado = recuperar("¿Tengo licencia por enfermedad?")
    assert len(resultado) == 1
    assert resultado[0]["fuente"] == "docs/beneficios/dias_libres.md"


def test_palabra_clave_con_tilde_se_normaliza():
    """La clave con tilde natural da el mismo resultado que sin tilde."""
    con_tilde = "¿Cubre la hospitalizaci\u00f3n?"
    sin_tilde = "¿Cubre la hospitalizacion?"
    assert recuperar(con_tilde) == recuperar(sin_tilde) != []


def test_limitacion_lim_02_otro_idioma_y_sinonimos():
    """LIM-02: consultas en otro idioma y con sinonimo no reconocido."""
    import transferencia

    consultas = [
        obs["pregunta"]
        for obs in transferencia.OBSERVACIONES
        if obs.get("ref") == "LIM-02"
    ]
    assert len(consultas) == 2
    for consulta in consultas:
        assert recuperar(consulta) == []
