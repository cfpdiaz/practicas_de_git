"""
tests.parciales.test_readme - Pruebas unitarias de verificar_readme.
"""

from __future__ import annotations

from verificar_readme import (
    comandos_validos,
    normal,
    rutas_validas,
    secciones_presentes,
    sin_secretos,
)


def test_secciones_completas_pasan():
    """README-1 pasa cuando están presentes las 10 secciones requeridas."""
    texto = "\n\n".join(
        [
            "## Requisitos",
            "## Instalación para desarrollo",
            "## Configuración",
            "## Cómo arrancar",
            "## Cómo comprobar que funciona",
            "## Pruebas",
            "## Decisiones técnicas",
            "## Limitaciones conocidas",
            "## Estructura del repositorio",
            "## Problemas frecuentes",
        ]
    )
    ok, detalle = secciones_presentes(texto)
    assert ok is True
    assert "10" in detalle


def test_secciones_dice_cuales_faltan():
    """README-1 falla e indica el nombre de cada sección ausente."""
    texto = "## Requisitos\n\n## Pruebas\n"
    ok, detalle = secciones_presentes(texto)
    assert ok is False
    for esperada in (
        "instalacion",
        "configuracion",
        "arrancar",
        "comprobar",
        "decisiones",
        "limitaciones",
        "estructura",
        "problemas",
    ):
        assert esperada in detalle


def test_normal_ignora_tildes_y_mayusculas():
    """normal() unifica mayúsculas y tildes en minúsculas ASCII."""
    assert normal("Instalación") == "instalacion"
    assert normal("CÓMO ARRANCAR") == "como arrancar"
    assert normal("Configuración y Límites") == "configuracion y limites"


def test_ruta_inexistente_se_nombra():
    """README-4 falla y menciona explícitamente la ruta inexistente."""
    ruta_falsa = "servicio/no_existe_tal_archivo.py"
    ok, detalle = rutas_validas(f"Consulta `{ruta_falsa}`.")
    assert ok is False
    assert ruta_falsa in detalle


def test_sin_rutas_no_pasa_en_vacio():
    """README-4 no aprueba en vacío si no hay rutas citadas en el texto."""
    ok, _ = rutas_validas("Documento sin rutas citadas en comillas.")
    assert ok is False


def test_comando_a_archivo_inexistente_falla():
    """README-3 falla cuando un comando python apunta a un .py ausente."""
    texto = "```bash\npython archivo_fantasma_123.py\n```"
    ok, detalle = comandos_validos(texto)
    assert ok is False
    assert "archivo_fantasma_123.py" in detalle


def test_secreto_en_el_readme_se_detecta():
    """README-6 detecta secretos expuestos en líneas del documento."""
    secreto_falso = "GEMINI_API_KEY" + "=abcdefgh1234"
    ok, detalle = sin_secretos(f"## Configuracion\n{secreto_falso}\n")
    assert ok is False
    assert "abc***" in detalle
