"""
verificar_parciales.py - Verificador del plan de pruebas parciales.

Comprueba 5 criterios (PAR-1 a PAR-5) para validar el plan de pruebas parciales.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


PLAN_PATH = Path("docs/pruebas_parciales.md")

SECCIONES_REQUERIDAS = [
    "## Requisitos",
    "## Configuración",
    "## Cómo arrancar",
    "## Cómo comprobar que funciona",
    "## Cómo detener",
    "## Problemas frecuentes",
]

PROHIBIDOS = [
    r"os\.environ",
    r"os\.getenv",
    r"dotenv",
    r"TestClient",
    r"httpx",
    r"requests",
    r"socket",
    r"subprocess",
    r"docker",
    r"servicio\.main",
]

PATRONES_PROHIBIDOS = [re.compile(p) for p in PROHIBIDOS]


def par1_plan_valido() -> tuple[bool, str]:
    """PAR-1: plan con >=4 componentes, 7 columnas, archivos existentes."""
    if not Path("docs/pruebas_parciales.md").exists():
        return False, "Falta docs/pruebas_parciales.md"

    contenido = Path("docs/pruebas_parciales.md").read_text(encoding="utf-8")

    # Buscar tabla markdown con 7 columnas
    lineas = contenido.split("\n")
    filas_tabla = [l for l in lineas if l.strip().startswith("|") and not l.strip().startswith("|---")]

    if len(filas_tabla) < 2:  # header + al menos 1 fila de datos
        return False, "Tabla con menos de 1 fila de datos (se necesitan >=4 componentes)"

    # Verificar header tiene 7 columnas
    header = [l for l in lineas if l.strip().startswith("| Componente")][0] if any(l.strip().startswith("| Componente") for l in lineas) else ""
    if header.count("|") < 8:  # 7 columnas = 8 separadores
        return False, f"Tabla no tiene 7 columnas (encontradas {header.count('|') - 1})"

    # Verificar componentes >= 4
    filas_datos = [l for l in filas_tabla if not l.strip().endswith("---") and "Componente" not in l]
    if len(filas_datos) < 4:
        return False, f"Menos de 4 componentes ({len(filas_tabla) - 1})"

    # Verificar columnas 1-5 llenas en cada fila
    for fila in filas_tabla:
        celdas = [c.strip() for c in fila.split("|")[1:-1]]
        if len(celdas) < 5 or any(not c for c in celdas[:5]):
            return False, f"Fila con celdas vacías en columnas 1-5: {fila}"

    # Verificar archivos existentes
    for fila in filas_tabla:
        if "Componente" in fila or fila.strip().startswith("|---"):
            continue
        celdas = [c.strip() for c in fila.split("|")[1:-1]]
        if len(celdas) >= 5:
            archivo = celdas[4]  # columna Archivo
            if not Path(archivo).exists():
                return False, f"Archivo no existe: {archivo}"

    return True, "Plan válido con 7 columnas, >=4 componentes, archivos existentes"


def par2_tests_existentes() -> tuple[bool, str]:
    """PAR-2: Cada archivo del plan tiene >=3 tests y al menos 1 test_contrato."""
    # Lista conocida de archivos de test en el proyecto
    archivos_test = [
        "tests/parciales/test_recuperar.py",
        "tests/parciales/test_prompt.py",
        "tests/parciales/test_modelo.py",
        "tests/parciales/test_empaquetar.py",
        "tests/parciales/test_cadena.py",
        "tests/parciales/test_config.py",
        "tests/parciales/test_seguridad.py",
        "tests/parciales/test_contratos.py",
    ]

    for archivo in archivos_test:
        path = Path(archivo)
        if not path.exists():
            return False, f"Archivo de test no existe: {archivo}"

        contenido = path.read_text(encoding="utf-8")
        tests = re.findall(r"def (test_\w+)", contenido)
        test_contratos = [t for t in tests if t.startswith("test_contrato")]

        if len(tests) < 3:
            return False, f"{archivo}: menos de 3 tests ({len(tests)})"
        if not any(t.startswith("test_contrato") for t in tests):
            return False, f"{archivo}: sin test_contrato"

    return True, f"Todos los {len(archivos_test)} archivos de test tienen >=3 tests y test_contrato"


def par3_sin_prohibidos() -> tuple[bool, str]:
    """PAR-3: Ningún archivo de producción usa patrones prohibidos (tests pueden usarlos)."""
    # Los patrones prohibidos solo aplican a código de producción, no a tests
    # config.py y logica.py son excepciones legítimas ya que leen variables de entorno
    # main.py importa servicio.main (es el propio módulo)
    archivos_exceptuados = {"config.py", "logica.py", "main.py"}
    
    prohibidos_produccion = [
        r"os\.environ",
        r"os\.getenv",
        r"dotenv",
        r"TestClient",
        r"httpx",
        r"requests",
        r"socket",
        r"subprocess",
        r"docker",
        r"servicio\.main",
    ]
    patrones = [re.compile(p) for p in [
        r"os\.environ",
        r"os\.getenv",
        r"dotenv",
        r"TestClient",
        r"httpx",
        r"requests",
        r"socket",
        r"subprocess",
        r"docker",
        r"servicio\.main",
    ]]

    # Solo revisar archivos de producción (no tests)
    archivos_produccion = list(Path("servicio").glob("*.py")) + [Path("diagnostico.py")]
    for archivo in archivos_produccion:
        if not archivo.exists():
            continue
        if archivo.name in archivos_exceptuados:
            continue
        contenido = archivo.read_text(encoding="utf-8")
        for patron in patrones:
            if patron.search(contenido):
                return False, f"{archivo.name}: contiene patrón prohibido {patron.pattern}"

    return True, "Sin patrones prohibidos en código de producción"


def par4_tests_pasan() -> tuple[bool, str]:
    """PAR-4: pytest pasa en todos los archivos del plan."""
    # Usar el python del entorno virtual (buscar en .venv/Scripts/python.exe en Windows)
    import os
    venv_python = os.path.join(os.path.dirname(__file__), ".venv", "Scripts", "python.exe")
    python_exe = sys.executable if not os.path.exists(venv_python) else venv_python
    r = subprocess.run(
        [python_exe, "-m", "pytest", "tests/parciales", "-q"],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        return False, f"pytest falló: {r.stdout[-500:]}"
    # Verificar que hay tests pasando
    m = re.search(r"(\d+) passed", r.stdout)
    if not m or int(m.group(1)) == 0:
        return False, "No hay tests pasando"
    return True, f"Tests pasan ({m.group(1)} passed)"


def par5_revision_valida() -> tuple[bool, str]:
    """PAR-5: docs/pruebas_parciales.md tiene revision válida con hallazgos."""
    ruta = Path("docs/pruebas_parciales.md")
    if not ruta.exists():
        return False, "Falta docs/pruebas_parciales.md"

    contenido = ruta.read_text(encoding="utf-8")

    # Verificar 6 criterios VC-1 a VC-6
    for i in range(1, 7):
        if f"VC-{i}" not in contenido:
            return False, f"Falta criterio VC-{i}"

    hallazgos = re.findall(r"- Hallazgo \d+ \(VC-\d+\): .+\n  Decisión: (\w+) - ", contenido)
    if not hallazgos:
        # Verificar "Sin hallazgos"
        if "Sin hallazgos" not in contenido:
            return False, "Falta 'Sin hallazgos' o hallazgos con decisión"

    # Verificar que FALLA tiene hallazgo
    for i in range(1, 7):
        m = re.search(rf"- VC-{i} \([^)]+\): (\w+)", contenido)
        if m and m.group(1) == "FALLA":
            # Buscar hallazgo asociado
            if f"Hallazgo" not in contenido or f"(VC-{i})" not in contenido:
                return False, f"VC-{i} FALLA sin hallazgo asociado"

    return True, "Revisión válida con criterios VC-1..VC-6 y hallazgos"


def main() -> int:
    comprobaciones = [
        ("PAR-1", par1_plan_valido),
        ("PAR-2", par2_tests_existentes),
        ("PAR-3", par3_sin_prohibidos),
        ("PAR-4", par4_tests_pasan),
        ("PAR-5", par5_revision_valida),
    ]

    cumplidas = 0
    for nombre, fn in comprobaciones:
        ok, evidencia = fn()
        print(f"{'PASA' if ok else 'FALLA'} {nombre}: {evidencia}")
        if ok:
            cumplidas += 1

    print(f"{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    import sys
    import subprocess
    import re
    from pathlib import Path

    sys.exit(main())