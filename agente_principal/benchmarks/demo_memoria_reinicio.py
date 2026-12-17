# -*- coding: utf-8 -*-
"""Demo: memoria persistente tras un reinicio REAL del servicio (local).

Procedimiento:
 1) Levanta uvicorn (proceso 1) con un SQLite local (MEMORIA_SQLITE).
 2) Envia el turno 1 del cliente "memoria-demo".
 3) Mata el proceso (reinicio).
 4) Levanta uvicorn de nuevo (proceso 2) sobre el mismo SQLite.
 5) Envia el turno 2 del mismo cliente: debe usar el dato del turno 1.

Uso:        python benchmarks/demo_memoria_reinicio.py
Requisitos: .env en agente_principal con GOOGLE_API_KEY y AGENT_API_KEY.
"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

PORT = 8011
DB = os.path.join(tempfile.gettempdir(), "memoria_demo_reinicio.db")
if os.path.exists(DB):
    os.remove(DB)

env = os.environ.copy()
env["MEMORIA_SQLITE"] = DB
env["URLS_AGENTES"] = ""
env["AGENTES_KEYS"] = "{}"

API_KEY = os.getenv("AGENT_API_KEY", "clave-principal-de-prueba")
HDR = {"X-Api-Key": API_KEY}
CMD = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(PORT)]


def start():
    p = subprocess.Popen(CMD, cwd=str(BASE), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(90):
        try:
            r = httpx.get(f"http://127.0.0.1:{PORT}/salud", timeout=2)
            if r.status_code == 200:
                return p
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("uvicorn no arranco")


def stop(p):
    p.terminate()
    try:
        p.wait(timeout=15)
    except subprocess.TimeoutExpired:
        p.kill()


def chat(mensaje, cliente="memoria-demo"):
    r = httpx.post(f"http://127.0.0.1:{PORT}/chat", headers=HDR,
                   json={"cliente": cliente, "mensaje": mensaje}, timeout=120)
    r.raise_for_status()
    return r.json().get("respuesta", "")


print("DB usada:", DB)
print("\n=== PROCESO 1: turno 1 ===")
p1 = start()
print("PREGUNTA 1: cuanto cuesta la asesoria contable")
print("RESPUESTA 1:", chat("cuanto cuesta la asesoria contable"))
stop(p1)
print("\n[proceso 1 detenido -> reinicio]")

print("\n=== PROCESO 2 (tras reinicio): turno 2 (mismo cliente) ===")
p2 = start()
print("PREGUNTA 2: saca el IVA de ese monto")
print("RESPUESTA 2:", chat("saca el IVA de ese monto"))
stop(p2)

print("\nCLAVE: la respuesta 2 debe usar el monto del turno 1 (120.000) -> IVA 22.800 / total 142.800")
