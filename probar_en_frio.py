"""
probar_en_frio.py - Prueba el proyecto en un clon limpio siguiendo README.md.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from verificar_readme import README, cuerpo_de

WINDOWS = os.name == "nt"
PUERTO = 8000
PREGUNTA = "¿Qué cubre el seguro de salud?"
FUENTE_ESPERADA = "docs/beneficios/seguro_salud.md"

_PATRON_BLOQUE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)


def lineas_de_codigo(cuerpo: str) -> list[str]:
    """Extrae líneas ejecutables de bloques ```...``` de una sección."""
    lineas: list[str] = []
    for bloque in _PATRON_BLOQUE.findall(cuerpo):
        for linea in bloque.splitlines():
            limpia = re.sub(r"\s+#.*$", "", linea).strip()
            if limpia and not limpia.startswith("#"):
                lineas.append(limpia)
    return lineas


def ejecutar(
    cmd: list[str], cwd: Path, env: dict[str, str] | None = None
) -> subprocess.CompletedProcess:
    """Ejecuta un comando síncrono en ``cwd`` y devuelve el resultado."""
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        capture_output=True,
        text=True,
    )


def carpeta_scripts(venv: Path) -> Path:
    """Devuelve la carpeta de ejecutables del entorno virtual según SO."""
    return venv / ("Scripts" if WINDOWS else "bin")


def detener(proc: subprocess.Popen | None) -> None:
    """Detiene un proceso y su árbol de hijos en Windows o Unix."""
    if proc is None or proc.poll() is not None:
        return
    if WINDOWS:
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            capture_output=True,
            text=True,
        )
    else:
        proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


def puerto_libre(puerto: int = PUERTO) -> bool:
    """True si el puerto TCP local no tiene ningún servicio escuchando."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", puerto)) != 0


def pedir(
    ruta: str, datos: dict | None = None, puerto: int = PUERTO
) -> dict:
    """Envía una petición HTTP GET o POST JSON y devuelve el JSON."""
    url = f"http://127.0.0.1:{puerto}{ruta}"
    cuerpo = None
    cabeceras: dict[str, str] = {}
    metodo = "GET"
    if datos is not None:
        cuerpo = json.dumps(datos).encode("utf-8")
        cabeceras["Content-Type"] = "application/json"
        metodo = "POST"
    req = urllib.request.Request(
        url, data=cuerpo, headers=cabeceras, method=metodo
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def esperar_salud(
    proc: subprocess.Popen, puerto: int = PUERTO, segundos: float = 15.0
) -> dict:
    """Espera a que GET /salud responda o el proceso termine antes."""
    limite = time.monotonic() + segundos
    ultimo_error: Exception | None = None
    while time.monotonic() < limite:
        if proc.poll() is not None:
            err = proc.stderr.read() if proc.stderr else ""
            raise RuntimeError(
                f"uvicorn salio con codigo {proc.returncode}: {err.strip()}"
            )
        try:
            return pedir("/salud", puerto=puerto)
        except (
            urllib.error.URLError,
            OSError,
            json.JSONDecodeError,
        ) as exc:
            ultimo_error = exc
            time.sleep(0.2)
    raise TimeoutError(
        f"sin respuesta en /salud tras {segundos}s: {ultimo_error}"
    )


def paso(codigo: str, nombre: str, ok: bool, detalle: str) -> bool:
    """Imprime el estado de un paso FRIO y devuelve ``ok``."""
    etiqueta = "PASA" if ok else "FALLA"
    print(f"{etiqueta} {codigo} {nombre}: {detalle}")
    return ok


def recorrido() -> list[tuple[str, str, bool, str]]:
    """Ejecuta el recorrido completo en frío FRIO-1..FRIO-5."""
    resultados: list[tuple[str, str, bool, str]] = []
    raiz_tmp = Path(tempfile.mkdtemp(prefix="frio_rrhh_"))
    destino = raiz_tmp / "repo"
    proc: subprocess.Popen | None = None

    try:
        r_clon = ejecutar(
            ["git", "clone", "--quiet", str(Path.cwd()), str(destino)],
            Path.cwd(),
        )
        if r_clon.returncode != 0:
            err = (r_clon.stderr or r_clon.stdout).strip()
            resultados.append(("FRIO-1", "clon limpio", False, err))
            return resultados
        resultados.append(
            ("FRIO-1", "clon limpio", True, "clonado desde HEAD")
        )

        texto = (destino / README).read_text(encoding="utf-8")
        inst_lineas = lineas_de_codigo(cuerpo_de(texto, "instalacion"))
        if not inst_lineas:
            resultados.append(
                (
                    "FRIO-2",
                    "instalacion",
                    False,
                    "sin comandos ejecutables en seccion de instalacion",
                )
            )
            return resultados

        scripts_dir = carpeta_scripts(destino / ".venv")
        py_venv = str(scripts_dir / ("python.exe" if WINDOWS else "python"))
        env = os.environ.copy()
        env["VIRTUAL_ENV"] = str(destino / ".venv")
        env["PATH"] = f"{scripts_dir}{os.pathsep}{env.get('PATH', '')}"

        for linea in inst_lineas:
            tokens = shlex.split(linea)
            if not tokens:
                continue
            if tokens[0] in ("source", ".") or "activate" in linea:
                continue
            if tokens[0] in ("python", "python3"):
                cmd = [
                    sys.executable if not Path(py_venv).exists() else py_venv,
                    *tokens[1:],
                ]
            elif tokens[0] in ("pip", "pip3"):
                cmd = [py_venv, "-m", "pip", *tokens[1:]]
            else:
                cmd = tokens
            r_inst = ejecutar(cmd, destino, env=env)
            if r_inst.returncode != 0:
                err = (r_inst.stderr or r_inst.stdout).strip().splitlines()
                msg = err[-1] if err else f"codigo {r_inst.returncode}"
                resultados.append(("FRIO-2", "instalacion", False, msg))
                return resultados

        resultados.append(
            ("FRIO-2", "instalacion", True, "entorno .venv e instalacion ok")
        )

        pruebas_lineas = lineas_de_codigo(cuerpo_de(texto, "pruebas"))
        cmd_pytest = next(
            (
                shlex.split(linea)
                for linea in pruebas_lineas
                if "pytest" in linea
            ),
            None,
        )
        if not cmd_pytest:
            resultados.append(
                ("FRIO-3", "pruebas", False, "sin comando pytest en README")
            )
            return resultados
        r_test = ejecutar([py_venv, *cmd_pytest[1:]], destino, env=env)
        if r_test.returncode != 0:
            err = (r_test.stdout or r_test.stderr).strip().splitlines()
            msg = err[-1] if err else f"codigo {r_test.returncode}"
            resultados.append(("FRIO-3", "pruebas", False, msg))
            return resultados
        resumen_test = r_test.stdout.strip().splitlines()[-1]
        resultados.append(("FRIO-3", "pruebas", True, resumen_test))

        if not puerto_libre(PUERTO):
            resultados.append(
                (
                    "FRIO-4",
                    "arranque",
                    False,
                    f"puerto {PUERTO} ocupado antes de arrancar",
                )
            )
            return resultados

        arr_lineas = lineas_de_codigo(cuerpo_de(texto, "arrancar"))
        cmd_uv = next(
            (shlex.split(linea) for linea in arr_lineas if "uvicorn" in linea),
            None,
        )
        if not cmd_uv:
            resultados.append(
                ("FRIO-4", "arranque", False, "sin comando uvicorn en README")
            )
            return resultados
        uv_args = (
            cmd_uv[1:]
            if cmd_uv[0] in ("python", "python3")
            else ["-m", *cmd_uv]
        )
        proc = subprocess.Popen(
            [py_venv, *uv_args],
            cwd=str(destino),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        salud = esperar_salud(proc, puerto=PUERTO)
        ok_salud = salud.get("estado") == "ok"
        resultados.append(
            (
                "FRIO-4",
                "arranque",
                ok_salud,
                json.dumps(salud, ensure_ascii=False),
            )
        )
        if not ok_salud:
            return resultados

        resp = pedir("/consultas", {"pregunta": PREGUNTA}, puerto=PUERTO)
        fuentes = resp.get("fuentes", [])
        ok_consulta = FUENTE_ESPERADA in fuentes
        resultados.append(
            (
                "FRIO-5",
                "consulta",
                ok_consulta,
                f"fuentes={fuentes}",
            )
        )
    except Exception as exc:
        resultados.append(("FRIO-ERR", "excepcion", False, str(exc)))
    finally:
        detener(proc)
        shutil.rmtree(raiz_tmp, ignore_errors=True)

    return resultados


def main() -> int:
    """Ejecuta el recorrido en frío y devuelve 0 si pasan los 5 pasos."""
    resultados = recorrido()
    cumplidas = sum(
        1 for cod, nom, ok, det in resultados if paso(cod, nom, ok, det)
    )
    print(f"\n{cumplidas} de 5 pasos cumplidos")
    return 0 if cumplidas == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
