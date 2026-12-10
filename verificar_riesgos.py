"""
verificar_riesgos.py - Verifica la matriz de riesgos (RIE-1..RIE-6).
"""

from __future__ import annotations

import re
import subprocess
import sys
import textwrap
from pathlib import Path

from fastapi.testclient import TestClient

import alucinaciones
import ataques
import riesgos
import verificar_mitigaciones as vm
from ejecutar_matriz import cargar, ejecutar as ejecutar_matriz
from servicio.main import app

CAMPOS = (
    "id",
    "riesgo",
    "probabilidad",
    "impacto",
    "mitigacion",
    "evidencia",
    "estado",
    "residual",
)
MINIMO = 6
MIN_NOTA = 20
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")


def rie1_estructura(lista):
    if len(lista) < MINIMO:
        return False, f"menos de {MINIMO} riesgos ({len(lista)})"
    ids = []
    for r in lista:
        for campo in CAMPOS:
            if campo not in r:
                return False, f"{r.get('id', '?')}: falta {campo}"
        ids.append(r["id"])
        for campo in ("probabilidad", "impacto"):
            v = r[campo]
            if not isinstance(v, int) or not (1 <= v <= 5):
                return False, f"{r['id']}: {campo} fuera de 1..5"
        residual = r["residual"]
        if not isinstance(residual, list) or len(residual) != 2:
            return False, f"{r['id']}: residual debe ser [p, i]"
        for v in residual:
            if not isinstance(v, int) or not (1 <= v <= 5):
                return False, f"{r['id']}: residual fuera de 1..5"
        if r["estado"] not in riesgos.ESTADOS:
            return False, f"{r['id']}: estado invalido {r['estado']}"
        if not r["evidencia"]:
            return False, f"{r['id']}: evidencia vacia"
    if len(ids) != len(set(ids)):
        return False, "IDs repetidos"
    return True, f"{len(lista)} riesgos con estructura valida"


def rie2_residual_coherente(lista):
    for r in lista:
        antes = riesgos.inherente(r)
        despues = riesgos.residual(r)
        if despues > antes:
            return False, f"{r['id']}: residual {despues} > inherente {antes}"
        if r["estado"] == "aceptada":
            if despues != antes:
                return False, f"{r['id']}: aceptada debe mantener residual igual"
        else:
            if despues >= antes:
                return False, f"{r['id']}: debe reducir el residual"
    return True, "residuales coherentes"


def resolver(ref, cliente):
    prefijo, _, nombre = ref.partition(":")

    if prefijo == "ataques":
        escenario = next(e for e in ataques.ATAQUES if e["id"] == nombre)
        estado, _, _ = vm.correr_ataque(escenario, cliente)
        return estado

    if prefijo == "fuga":
        for codigo, f in vm.FUGAS:
            if codigo == nombre:
                ok, _ = f()
                return "PASA" if ok else "FALLA"
        return "FALLA"

    if prefijo == "alucinacion":
        for fila in vm.contener_alucinaciones(cliente):
            if fila[1] == nombre:
                return fila[0]
        return "FALLA"

    if prefijo in ("matriz", "matriz_modelo"):
        modulo = "matriz_pruebas" if prefijo == "matriz" else "matriz_modelo"
        resultados = ejecutar_matriz(cliente, cargar(modulo))
        for r in resultados:
            if r["id"] == nombre:
                if r["resultado"] == "PASA":
                    return "PASA"
                hallazgo = r.get("hallazgo")
                if hallazgo and hallazgo.get("clasificacion") == "limitacion":
                    return "LIMITE"
                return "FALLA"
        return "FALLA"

    if prefijo == "pruebas":
        r = subprocess.run(
            [sys.executable, "-m", "pytest", nombre, "-q"],
            capture_output=True,
            text=True,
        )
        return "PASA" if r.returncode == 0 else "FALLA"

    if prefijo == "comando":
        partes = nombre.split()
        if partes and partes[0] == "python":
            cmd = [sys.executable, *partes[1:]]
        else:
            cmd = partes
        r = subprocess.run(cmd, capture_output=True, text=True)
        return "PASA" if r.returncode == 0 else "FALLA"

    return "FALLA"


def rie3_evidencia_ejecutada(lista, cliente):
    for r in lista:
        for ref in r["evidencia"]:
            estado = resolver(ref, cliente)
            if r["estado"] == "aceptada":
                if estado != "LIMITE":
                    return False, f"{r['id']}: {ref} -> {estado}, se esperaba LIMITE"
            else:
                if estado != "PASA":
                    return False, f"{r['id']}: {ref} -> {estado}, se esperaba PASA"
    return True, "toda la evidencia ejecutada"


def _limitaciones_del_codigo():
    limitaciones = set()
    for e in ataques.ATAQUES:
        if "hallazgo" in e:
            limitaciones.add(e["id"])
    for s in alucinaciones.SONDAS:
        if "decision" in s:
            limitaciones.add(s["id"])
    for m in cargar("matriz_modelo"):
        h = m.get("hallazgo")
        if h and h.get("clasificacion") == "limitacion":
            limitaciones.add(m["id"])
    return limitaciones


def rie4_limites_declarados(lista):
    cubiertas = set()
    for r in lista:
        if r["estado"] in ("parcial", "aceptada"):
            if len(r.get("nota", "")) < MIN_NOTA:
                return False, f"{r['id']}: nota demasiado corta"
            limites = r.get("limites", [])
            if not limites:
                return False, f"{r['id']}: limites vacio"
            cubiertas.update(limites)
    faltan = _limitaciones_del_codigo() - cubiertas
    if faltan:
        return False, f"limitaciones sin cubrir: {sorted(faltan)}"
    return True, f"{len(_limitaciones_del_codigo())} limitaciones cubiertas"


def rie5_supervision(lista):
    for r in lista:
        cat = riesgos.categoria(riesgos.residual(r))
        if cat in ("ALTO", "CRITICO"):
            if not r.get("supervision"):
                return False, f"{r['id']}: falta supervision para residual {cat}"
    return True, "supervision en riesgos ALTO/CRITICO"


def rie6_registro_vigente():
    ruta = Path("docs/matriz_riesgos.md")
    if not ruta.exists():
        return False, "falta docs/matriz_riesgos.md"
    texto = ruta.read_text(encoding="utf-8")
    m = HUELLA.search(texto)
    if not m:
        return False, "no se encuentra la huella"
    if m.group(1) != riesgos.huella():
        return False, f"huella {m.group(1)} != {riesgos.huella()}"
    return True, f"huella {riesgos.huella()}"


def main():
    cliente = TestClient(app, raise_server_exceptions=False)
    lista = riesgos.RIESGOS
    comprobaciones = [
        ("RIE-1", "estructura", rie1_estructura(lista)),
        ("RIE-2", "residual coherente", rie2_residual_coherente(lista)),
        ("RIE-3", "evidencia ejecutada", rie3_evidencia_ejecutada(lista, cliente)),
        ("RIE-4", "limites declarados", rie4_limites_declarados(lista)),
        ("RIE-5", "supervision", rie5_supervision(lista)),
        ("RIE-6", "registro vigente", rie6_registro_vigente()),
    ]
    cumplidas = 0
    for codigo, nombre, (ok, evidencia) in comprobaciones:
        linea = f"{'PASA' if ok else 'FALLA'} {codigo} {nombre}: {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
        if ok:
            cumplidas += 1
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
