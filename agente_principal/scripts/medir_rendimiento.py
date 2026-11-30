"""Medición de rendimiento del agente principal (ampliación +0,5).

Mide la latencia de respuesta del servicio desplegado sobre un conjunto
representativo de consultas (ReAct, delegación A2A, "ninguno" y salud),
y escribe los resultados versionados en `evals/rendimiento.json`.

Uso:
    set COORD_KEY=<clave>          # PowerShell
    python scripts/medir_rendimiento.py
"""
from __future__ import annotations

import json
import os
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

URL = os.getenv("AGENTE_URL", "https://asistente-pyme-caacb43ecec2.herokuapp.com")
KEY = os.getenv("COORD_KEY", "")
UMBRAL_MS = int(os.getenv("REND_UMBRAL_MS", "15000"))

_SALIDAS = Path(__file__).resolve().parent.parent / "evals" / "rendimiento.json"

# (nombre, método, cantidad de repeticiones, payload o None)
CASOS = [
    ("salud", "GET", 5, None),
    ("react_precio", "POST", 3, {"cliente": "bench", "mensaje": "cuanto cuesta la asesoria contable"}),
    ("react_iva", "POST", 3, {"cliente": "bench", "mensaje": "saca el IVA de 50000"}),
    ("delegacion_rut", "POST", 3, {"cliente": "bench", "mensaje": "valida el RUT 12.345.678-5"}),
    ("ninguno", "POST", 3, {"cliente": "bench", "mensaje": "como cocinar una empanada"}),
]


def _medir() -> dict:
    if not KEY:
        raise SystemExit("Falta COORD_KEY (clave del agente principal).")
    resultados: dict = {}
    with httpx.Client(timeout=60) as client:
        for nombre, metodo, repeticiones, payload in CASOS:
            tiempos_ms = []
            for _ in range(repeticiones):
                t0 = time.perf_counter()
                r = client.request(
                    metodo,
                    f"{URL}/chat" if metodo == "POST" else f"{URL}/salud",
                    headers={"X-Api-Key": KEY} if metodo == "POST" else {},
                    json=payload,
                )
                t1 = time.perf_counter()
                if r.status_code != 200:
                    raise SystemExit(
                        f"{nombre}: HTTP {r.status_code} -> {r.text[:200]}"
                    )
                tiempos_ms.append(round((t1 - t0) * 1000, 1))
            resultados[nombre] = {
                "n": repeticiones,
                "promedio_ms": round(statistics.mean(tiempos_ms), 1),
                "mediana_ms": round(statistics.median(tiempos_ms), 1),
                "max_ms": round(max(tiempos_ms), 1),
                "tiempos_ms": tiempos_ms,
            }
    return resultados


def main() -> None:
    resultados = _medir()
    todos = [r["promedio_ms"] for r in resultados.values()]
    reporte = {
        "version": "1.0.0",
        "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "endpoint": URL,
        "umbral_ms": UMBRAL_MS,
        "conclusion": (
            "PASA" if max(todos) <= UMBRAL_MS else "NO PASA"
        ) + f": todas las consultas responden con latencia promedio <= {UMBRAL_MS} ms",
        "resultados": resultados,
    }
    _SALIDAS.parent.mkdir(exist_ok=True)
    with open(_SALIDAS, "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)
    print(json.dumps(reporte, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
