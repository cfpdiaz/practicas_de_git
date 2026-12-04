"""
evaluacion_recuperacion.py - Métricas Precision@k y Recall@k del servicio RAG.

Módulo evaluador de la calidad de recuperación del Gate 2. Calcula ``Precision@k``
y ``Recall@k`` sobre el corpus propio de ``practicas_de_git`` (recuperación léxica
TF-IDF-like, reproducible y determinista) y expone:

- ``precision_at_k(k)`` y ``recall_at_k(k)``: métricas explícitas para un ``k``.
- ``evaluar_recuperacion(vectorstore, k)``: dict con las claves nuevas
  (``precision_at_k`` / ``recall_at_k``) y las alias compatibles
  (``precision`` / ``exhaustividad``).

Uso:
    python evaluacion_recuperacion.py
"""

from __future__ import annotations

import sys
from typing import Any, Dict

from servicio_rag import EVALUACIONES, _recuperar_lexico, cargar_indice


def _validar_k(k: Any) -> int:
    """Valida que ``k`` sea un entero >= 1; en caso contrario lanza ValueError."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError(f"k debe ser un entero >= 1; se recibió {k!r}")
    return k


def precision_at_k(k: int = 2) -> float:
    """Calcula Precision@k promedio sobre las consultas de evaluación."""
    k = _validar_k(k)
    total = 0.0
    for caso in EVALUACIONES:
        ids_recuperados = {doc.metadata["doc_id"] for doc in _recuperar_lexico(caso["consulta"], k)}
        relevantes = caso["relevantes"]
        interseccion = ids_recuperados & relevantes
        total += len(interseccion) / len(ids_recuperados) if ids_recuperados else 0.0
    return total / len(EVALUACIONES)


def recall_at_k(k: int = 2) -> float:
    """Calcula Recall@k (exhaustividad) promedio sobre las consultas de evaluación."""
    k = _validar_k(k)
    total = 0.0
    for caso in EVALUACIONES:
        ids_recuperados = {doc.metadata["doc_id"] for doc in _recuperar_lexico(caso["consulta"], k)}
        relevantes = caso["relevantes"]
        interseccion = ids_recuperados & relevantes
        total += len(interseccion) / len(relevantes) if relevantes else 0.0
    return total / len(EVALUACIONES)


def evaluar_recuperacion(vectorstore: Any, k: int = 2) -> Dict[str, Any]:
    """Evalúa la recuperación y devuelve Precision@k y Recall@k (con alias compatibles)."""
    k = _validar_k(k)

    if not vectorstore.get()["ids"]:
        return {
            "precision": 0.0,
            "precision_at_k": 0.0,
            "exhaustividad": 0.0,
            "recall_at_k": 0.0,
            "consultas": 0,
            "k": k,
        }

    precision = round(precision_at_k(k), 4)
    recall = round(recall_at_k(k), 4)
    return {
        "precision": precision,
        "precision_at_k": precision,
        "exhaustividad": recall,
        "recall_at_k": recall,
        "consultas": len(EVALUACIONES),
        "k": k,
    }


def main() -> None:
    vectorstore, estado = cargar_indice()
    print(f"Índice cargado: {estado} ({len(vectorstore.get()['ids'])} documentos)")
    print()

    print("| k | Precision@k | Recall@k |")
    print("|---|-------------|----------|")
    for k in (1, 2, 3):
        print(f"| {k} | {precision_at_k(k):.4f} | {recall_at_k(k):.4f} |")

    print()
    print("Resultado agregado (k=2):", evaluar_recuperacion(vectorstore, k=2))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
