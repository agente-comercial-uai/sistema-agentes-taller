"""Medición de RENDIMIENTO del agente principal (ampliación opcional +0.5).

Mide la latencia de `GET /salud` y `POST /chat` contra el servicio desplegado,
separando la primera petición (arranque en frío) del estado estable.

Uso:
    set CHAT_URL=https://asistente-pyme-....herokuapp.com
    set AGENT_API_KEY=coord-uai-2026-prueba
    python medir_rendimiento.py 10

No contiene claves: se pasan por variables de entorno (nunca en el repo).
"""

from __future__ import annotations

import os
import statistics
import sys
import time

import httpx

URL = os.getenv("CHAT_URL", "").rstrip("/")
KEY = os.getenv("AGENT_API_KEY", "")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10

# Consultas representativas de cada flujo del router.
QUERIES = [
    ("ninguno", "como cocinar una empanada"),
    ("react_precio", "cuanto cuesta la asesoria contable"),
    ("react_iva", "saca el IVA de 50000"),
    ("delegacion_rut", "valida el RUT 12.345.678-5"),
]


def _medir(method: str, url: str, headers: dict, json: dict | None = None) -> tuple[float, int]:
    t0 = time.perf_counter()
    with httpx.Client(timeout=60) as client:
        r = client.get(url, headers=headers) if method == "GET" else client.post(url, headers=headers, json=json)
    return (time.perf_counter() - t0) * 1000, r.status_code


def _reporte(nombre: str, latencias: list[float], estados: list[int]) -> dict:
    lat = sorted(l for l in latencias if l is not None)
    if not lat:
        print(f"{nombre}: sin datos")
        return {}
    errores = sum(1 for e in estados if e != 200)

    def p(pct: float) -> float:
        i = min(len(lat) - 1, int(round(pct * (len(lat) - 1))))
        return lat[i]

    res = {
        "n": len(lat), "media": round(statistics.mean(lat)), "min": round(min(lat)),
        "max": round(max(lat)), "p50": round(p(0.50)), "p90": round(p(0.90)), "errores": errores,
    }
    print(
        f"{nombre}: n={res['n']} media={res['media']} ms | min={res['min']} max={res['max']} "
        f"p50={res['p50']} p90={res['p90']} | errores={errores}"
    )
    return res


def main() -> None:
    if not URL or not KEY:
        print("Falta CHAT_URL o AGENT_API_KEY (se pasan por variables de entorno).")
        sys.exit(1)

    hdr = {"X-Api-Key": KEY}

    # Arranque en frío: la primera petición (el dyno puede estar dormido).
    cold_ms, cold_st = _medir("GET", f"{URL}/salud", {})
    print(f"Primera peticion (arranque en frio): {cold_ms:.0f} ms (HTTP {cold_st})")

    # Warm-up
    _medir("GET", f"{URL}/salud", {})

    salud_lat, salud_st = [], []
    chat_lat, chat_st = [], []

    for _ in range(N):
        ms, st = _medir("GET", f"{URL}/salud", {})
        salud_lat.append(ms)
        salud_st.append(st)

    for _ in range(N):
        for _, q in QUERIES:
            ms, st = _medir("POST", f"{URL}/chat", hdr, {"cliente": "bench", "mensaje": q})
            chat_lat.append(ms)
            chat_st.append(st)

    res_salud = _reporte("GET  /salud (estado estable) ", salud_lat, salud_st)
    res_chat = _reporte("POST /chat  (estado estable) ", chat_lat, chat_st)

    total_ms = sum(chat_lat)
    if total_ms > 0:
        print(f"Throughput /chat (secuencial aprox.): {len(chat_lat) / (total_ms / 1000):.2f} req/s")

    # Resumen en JSON por si se quiere guardar/versionar mecánicamente.
    import json

    print("\nRESUMEN_JSON=" + json.dumps({"salud": res_salud, "chat": res_chat}, ensure_ascii=False))


if __name__ == "__main__":
    main()
