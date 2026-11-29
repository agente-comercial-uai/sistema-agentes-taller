"""Herramienta GraphRAG: consulta el grafo de conocimiento de la PyME.

Expone la herramienta `consultar_grafo_categoria` que el agente llama para
responder preguntas que requieren conectar datos (categoría -> servicios).
"""

from __future__ import annotations

from langchain_core.tools import tool

from .grafo_conocimiento import servicios_de_categoria, recorrido


@tool
def consultar_grafo_categoria(categoria: str) -> str:
    """Consulta el grafo de conocimiento: devuelve los servicios de una categoría.

    `categoria` puede ser 'Contable', 'Tributaria' u 'Operativa'. Devuelve los
    servicios, sus precios reales, si requieren trámite, y el recorrido de
    relaciones utilizado. Si la categoría no existe, lo indica sin inventar.
    """
    servicios = servicios_de_categoria(categoria)
    ruta = recorrido(categoria)

    if not servicios:
        return f"No hay servicios para la categoría '{categoria}' en el grafo."

    lineas = [f"Recorrido: {ruta}", ""]
    for s in servicios:
        lineas.append(
            f"- {s['servicio']}: ${s['precio']:,} CLP (trámite: {s['tramite']}) "
            f"[categoría: {s['categoria']}]"
        )
    return "\n".join(lineas)


GRAPH_HERRAMIENTAS = [consultar_grafo_categoria]
