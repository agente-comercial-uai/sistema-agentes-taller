"""Evaluación del agente principal (ampliación +0,5).

Ejecuta el conjunto de casos versionado (`evals/casos_esperados.json`) y
compara la salida real de cada herramienta con el resultado esperado.

Cubre ambos tipos del golden set:
  - "esperado": igualdad exacta del texto.
  - "esperado_contiene": la salida debe CONTENER la cadena indicada.
"""

import json
import os
from pathlib import Path

os.environ.pop("GOOGLE_API_KEY", None)

from app.herramientas import (  # noqa: E402
    consultar_precio_servicio,
    calcular_iva,
    realizar_transferencia,
)
from app.graphrag_tool import consultar_grafo_categoria  # noqa: E402

_EVALS = Path(__file__).resolve().parent.parent / "evals" / "casos_esperados.json"


def _cargar():
    with open(_EVALS, encoding="utf-8") as f:
        return json.load(f)


def _ejecutar(herramienta: str, entrada: dict) -> str:
    if herramienta == "consultar_precio_servicio":
        return consultar_precio_servicio.invoke(entrada)
    if herramienta == "calcular_iva":
        return calcular_iva.invoke(entrada)
    if herramienta == "realizar_transferencia":
        return realizar_transferencia.invoke(entrada)
    if herramienta == "consultar_grafo_categoria":
        return consultar_grafo_categoria.invoke(entrada)
    raise ValueError(f"herramienta desconocida: {herramienta}")


def test_todos_los_casos_versionados():
    """Recorre el golden set y verifica cada resultado esperado."""
    datos = _cargar()
    casos = datos["casos"]
    assert len(casos) >= 5, "el golden set debe tener al menos 5 casos"

    for caso in casos:
        real = _ejecutar(caso["herramienta"], caso["entrada"])
        if "esperado" in caso:
            # Igualdad exacta (o casi igual, ignorando espacios extremos).
            assert real.strip() == caso["esperado"].strip(), (
                f"{caso['id']}: esperaba '{caso['esperado']}' pero obtuve '{real}'"
            )
        elif "esperado_contiene" in caso:
            assert caso["esperado_contiene"] in real, (
                f"{caso['id']}: '{real}' no contiene '{caso['esperado_contiene']}'"
            )
