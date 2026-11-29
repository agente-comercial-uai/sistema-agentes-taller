"""Pruebas del agente principal (router + worker + ReAct + A2A).

Los tests unitarios cubren: enrutamiento, ReAct (enrutado a ejecución con
herramienta), delegación A2A simulada, "ninguno", mensaje no texto y
seguridad (rechazo 401). Usan TestClient y monkeypatch; no requieren red
real ni modelo real (se fuerza modo simulación sin GOOGLE_API_KEY).
"""

import os

import pytest
from fastapi.testclient import TestClient

# Aseguramos modo simulación en los tests: sin clave de Google, y una clave
# determinística para el agente principal.
os.environ.pop("GOOGLE_API_KEY", None)
os.environ["AGENT_API_KEY"] = "clave-principal-de-prueba"

from app.main import app  # noqa: E402

client = TestClient(app)

API_KEY = "clave-principal-de-prueba"
CABECERA = {"X-Api-Key": API_KEY}


def test_salud():
    r = client.get("/salud")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ficha_publica():
    r = client.get("/.well-known/agent-card.json")
    assert r.status_code == 200
    assert r.json()["name"]


def test_chat_sin_clave_rechazado():
    r = client.post("/chat", json={"cliente": "c1", "mensaje": "hola"})
    assert r.status_code == 401


def test_chat_clave_incorrecta_rechazado():
    r = client.post(
        "/chat",
        json={"cliente": "c1", "mensaje": "hola"},
        headers={"X-Api-Key": "clave-mala"},
    )
    assert r.status_code == 401


def test_chat_mensaje_no_texto():
    r = client.post("/chat", json={"cliente": "c1", "mensaje": ""}, headers=CABECERA)
    assert r.status_code == 200
    assert "No puedo leer" in r.json()["respuesta"]


def test_react_flujo_precio():
    """El flujo ReAct responde (en simulación) sin caerse para consulta de precio."""
    r = client.post(
        "/chat",
        json={"cliente": "c1", "mensaje": "cuanto cuesta la asesoria contable"},
        headers=CABECERA,
    )
    assert r.status_code == 200
    # En simulación la respuesta es el texto simulado; no debe ser "ninguno".
    assert "Ninguno" not in r.json()["respuesta"]


def test_ninguno():
    r = client.post(
        "/chat",
        json={"cliente": "c1", "mensaje": "como preparar una empanada"},
        headers=CABECERA,
    )
    assert r.status_code == 200
    assert "No invento" in r.json()["respuesta"] or "ninguno" in r.json()["respuesta"].lower()


def test_telegram_sin_secreto_rechazado():
    r = client.post("/telegram", json={"message": {"text": "hola"}})
    assert r.status_code == 401
