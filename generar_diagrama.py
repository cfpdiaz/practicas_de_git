"""
generar_diagrama.py - Genera el diagrama de arquitectura del asistente de beneficios.

Dibuja ``docs/diagrama_arquitectura.png`` mostrando los componentes
(``Usuario``, ``FastAPI``, ``Orquestacion``, ``Chroma``, ``Modelo`` y ``.env``),
la frontera del contenedor ``Docker`` (agrupando FastAPI + Orquestacion + Chroma,
con volumen persistido) y las flechas etiquetadas del flujo de datos.

Uso:
    python generar_diagrama.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

RAIZ = Path(__file__).resolve().parent
DESTINO = RAIZ / "docs" / "diagrama_arquitectura.png"

# Colores por componente
COLOR_USUARIO = "#dbeafe"
COLOR_FASTAPI = "#d1fae5"
COLOR_ORQUESTACION = "#fef3c7"
COLOR_CHROMA = "#ede9fe"
COLOR_MODELO = "#ffedd5"
COLOR_ENV = "#e5e7eb"
COLOR_DOCKER = "#64748b"


def _caja(ax, x, y, w, h, texto, color, fontsize=11, fontweight="bold") -> None:
    """Dibuja una caja redondeada centrada en (x, y) con su etiqueta."""
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.18",
            linewidth=1.4,
            edgecolor="#334155",
            facecolor=color,
            zorder=3,
        )
    )
    ax.text(x, y, texto, ha="center", va="center", fontsize=fontsize, fontweight=fontweight, zorder=4)


def _flecha(ax, x1, y1, x2, y2, texto, lx, ly, ha="center", va="center", dashed=False) -> None:
    """Dibuja una flecha etiquetada y coloca la etiqueta en (lx, ly)."""
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>" if not dashed else "-|>",
            lw=1.5,
            color="#1e293b",
            linestyle="--" if dashed else "-",
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=2,
    )
    ax.text(lx, ly, texto, ha=ha, va=va, fontsize=9, color="#0f172a", zorder=5)


def _generar() -> None:
    fig, ax = plt.subplots(figsize=(15, 9.5), dpi=130)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.set_aspect("auto")

    # Título
    ax.text(
        8,
        10.55,
        "Arquitectura — Asistente de Beneficios Internos (Frontend / Producto)",
        ha="center",
        va="center",
        fontsize=13,
        fontweight="bold",
        color="#0f172a",
    )

    # Frontera del contenedor Docker (agrupa FastAPI + Orquestacion + Chroma)
    ax.add_patch(
        Rectangle(
            (4.2, 1.35),
            7.2,
            7.75,
            linewidth=1.8,
            edgecolor=COLOR_DOCKER,
            facecolor="none",
            linestyle=(0, (6, 4)),
            zorder=1,
        )
    )
    ax.text(4.45, 8.85, "Docker", ha="left", va="center", fontsize=11, fontweight="bold", color=COLOR_DOCKER)

    # Cajas
    _caja(ax, 1.6, 7.0, 2.7, 1.5, "Usuario", COLOR_USUARIO)
    _caja(ax, 7.8, 7.3, 3.0, 1.3, "FastAPI", COLOR_FASTAPI)
    _caja(ax, 7.8, 4.8, 3.0, 1.3, "Orquestacion", COLOR_ORQUESTACION)
    _caja(ax, 7.8, 2.3, 3.0, 1.3, "Chroma", COLOR_CHROMA)
    _caja(ax, 13.6, 4.8, 2.7, 1.5, "Modelo", COLOR_MODELO)
    _caja(ax, 7.8, 9.9, 2.4, 0.9, ".env", COLOR_ENV)

    # Volumen persistido de Chroma (dentro de Docker)
    ax.text(7.8, 1.62, "volumen persistido", ha="center", va="center", fontsize=8.5, style="italic", color="#475569")

    # Flechas del flujo de datos (con etiquetas)
    _flecha(ax, 2.95, 7.20, 6.25, 7.30, "pregunta", 4.6, 7.58, va="bottom")
    _flecha(ax, 6.25, 6.70, 2.95, 6.55, "respuesta y fuentes", 4.6, 6.28, va="top")

    _flecha(ax, 7.5, 6.65, 7.5, 5.45, "consulta", 7.0, 6.05, ha="right")
    _flecha(ax, 8.1, 5.45, 8.1, 6.65, "JSON", 8.62, 6.05, ha="left")

    _flecha(ax, 7.5, 4.15, 7.5, 2.95, "busqueda", 7.0, 3.55, ha="right")
    _flecha(ax, 8.1, 2.95, 8.1, 4.15, "fragmentos con fuente", 8.62, 3.55, ha="left")

    _flecha(ax, 9.30, 5.00, 12.25, 5.00, "prompt", 10.78, 5.22, va="bottom")
    _flecha(ax, 12.25, 4.60, 9.30, 4.60, "respuesta", 10.78, 4.34, va="top")

    # Inyección de la clave desde .env al arrancar (no va en la imagen)
    _flecha(ax, 7.8, 9.42, 7.8, 9.28, "clave, al arrancar", 9.15, 9.35, ha="left", dashed=True)

    fig.tight_layout(pad=0.5)
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(DESTINO, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Diagrama generado en: {DESTINO}")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    _generar()
