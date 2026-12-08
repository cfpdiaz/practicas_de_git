"""
verificar_defectos.py - Verificador de detección de defectos en componentes.

Uso: python verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA

Ejemplo:
    python verificar_defectos.py servicio/cadena.py '"texto": b["texto"]' '"contenido": b["texto"]' "tests/parciales/test_recuperar.py"
"""

from __future__ import annotations

import sys
import shutil
import subprocess
import tempfile
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 5:
        print(
            "Uso: python verificar_defectos.py ARCHIVO \"TEXTO_ACTUAL\" \"TEXTO_NUEVO\" PRUEBA",
            file=sys.stderr,
        )
        return 2

    archivo = sys.argv[1]
    texto_actual = sys.argv[2]
    texto_nuevo = sys.argv[3]
    prueba = sys.argv[4]

    archivo_path = Path(archivo)
    if not archivo_path.exists():
        print(f"ERROR: Archivo {archivo} no existe", file=sys.stderr)
        return 2

    # Leer contenido original
    contenido_original = Path(archivo).read_text(encoding="utf-8")

    # Verificar que TEXTO_ACTUAL aparece exactamente 1 vez
    conteo = contenido_original.count(texto_actual)
    if conteo != 1:
        print(
            f"ERROR: TEXTO_ACTUAL aparece {conteo} veces (se espera exactamente 1)",
            file=sys.stderr,
        )
        return 2

    # Crear directorio temporal
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)

        # Copiar todo el proyecto ignorando directorios excluidos
        excluidos = {".git", ".venv", "__pycache__", ".pytest_cache", ".venv"}

        def copiar_arbol(origen: Path, destino: Path):
            for item in origen.iterdir():
                if item.name in excluidos:
                    continue
                if item.is_dir():
                    shutil.copytree(item, destino / item.name, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, destino / item.name)

        copiar_arbol(Path("."), Path(tmpdir))

        # Modificar el archivo en la copia temporal
        archivo_temp = Path(tmpdir) / archivo
        contenido = Path(archivo_temp).read_text(encoding="utf-8")
        contenido_modificado = contenido.replace(texto_actual, texto_nuevo, 1)
        Path(archivo_temp).write_text(contenido_modificado, encoding="utf-8")

        # Ejecutar pytest en la prueba especificada
        prueba_path = prueba
        if not Path(prueba_path).is_absolute():
            prueba_path = str(Path(tmpdir) / prueba)

        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", prueba, "-q", "--tb=no"],
            capture_output=True,
            text=True,
            cwd=tmpdir,
        )

        if resultado.returncode != 0:
            # Al menos una prueba falló -> DETECTADO
            print("DETECTADO")
            # Mostrar qué pruebas fallaron
            for linea in resultado.stdout.splitlines():
                if "FAILED" in linea or "ERROR" in linea:
                    print(f"  {linea.strip()}")
            return 0
        else:
            print("NO DETECTADO")
            return 1


if __name__ == "__main__":
    import sys
    import shutil
    import tempfile
    from pathlib import Path
    import subprocess

    sys.exit(main())