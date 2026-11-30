"""Valida el reporte de rendimiento versionado (ampliación +0,5).

Lee `evals/rendimiento.json` (generado por scripts/medir_rendimiento.py) y
verifica que el reporte concluye PASA y que cada consulta medida está por
debajo del umbral declarado.
"""

import json
from pathlib import Path

_REPORTE = Path(__file__).resolve().parent.parent / "evals" / "rendimiento.json"


def test_reporte_rendimiento_versionado_pasa():
    assert _REPORTE.exists(), "Falta evals/rendimiento.json (ejecutar scripts/medir_rendimiento.py)"
    datos = json.loads(_REPORTE.read_text(encoding="utf-8"))
    assert datos["conclusion"].startswith("PASA")
    umbral = datos["umbral_ms"]
    assert datos["resultados"], "el reporte no tiene resultados"

    for nombre, res in datos["resultados"].items():
        assert res["promedio_ms"] <= umbral, (
            f"{nombre}: promedio {res['promedio_ms']} ms supera el umbral {umbral} ms"
        )
        assert res["n"] >= 3, f"{nombre}: se esperaban >= 3 repeticiones"
