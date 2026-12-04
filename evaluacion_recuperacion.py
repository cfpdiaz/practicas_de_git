"""
evaluacion_recuperacion.py - Métricas Precision@k y Recall@k del servicio RAG.

Script ejecutable que evalúa la calidad de la recuperación sobre el corpus de
``practicas_de_git`` (Gate 2). Usa la recuperación léxica TF-IDF-like ya
implementada en ``servicio_rag.py`` y reporta Precision@k y Recall@k para
varios valores de ``k``.

Uso:
    python evaluacion_recuperacion.py
"""

from __future__ import annotations

import sys

from servicio_rag import (
    EVALUACIONES,
    cargar_indice,
    evaluar_recuperacion,
    _recuperar_lexico,
)


def precision_recall_k(k: int) -> tuple[float, float]:
    """Calcula Precision@k y Recall@k promediados sobre las consultas de evaluación."""
    precision_total = 0.0
    recall_total = 0.0

    for caso in EVALUACIONES:
        recuperados = _recuperar_lexico(caso["consulta"], k)
        ids_recuperados = {doc.metadata["doc_id"] for doc in recuperados}
        relevantes = caso["relevantes"]
        interseccion = ids_recuperados & relevantes

        precision = len(interseccion) / len(ids_recuperados) if ids_recuperados else 0.0
        recall = len(interseccion) / len(relevantes) if relevantes else 0.0
        precision_total += precision
        recall_total += recall

    n = len(EVALUACIONES)
    return precision_total / n, recall_total / n


def main() -> None:
    vectorstore, estado = cargar_indice()
    print(f"Índice cargado: {estado} ({len(vectorstore.get()['ids'])} documentos)")
    print()

    print("| k | Precision@k | Recall@k |")
    print("|---|-------------|----------|")
    for k in (1, 2, 3):
        precision, recall = precision_recall_k(k)
        print(f"| {k} | {precision:.4f} | {recall:.4f} |")

    print()
    print("Evaluación con evaluar_recuperacion (k=2):", evaluar_recuperacion(vectorstore))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    main()
