"""
Pruebas rápidas del coordinador (sin desplegar).
Ejecutar:  pytest coordinator/tests
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
CLAVE = "clave-coordinador-cambiar-en-produccion"


def test_salud_publico():
    r = client.get("/salud")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_chat_sin_clave_rechazado():
    r = client.post("/chat", json={"cliente": "c1", "mensaje": "hola"})
    assert r.status_code == 401


def test_canal_sin_secreto_rechazado():
    r = client.post("/telegram", json={"message": {"text": "hola", "chat": {"id": 1}}})
    assert r.status_code == 401


def test_mensaje_no_texto_vacio():
    r = client.post("/chat", json={"cliente": "c1", "mensaje": ""}, headers={"X-API-Key": CLAVE})
    assert r.status_code == 200
    assert "No puedo leer" in r.json()["respuesta"]


def test_nadie_sabe_no_inventa():
    r = client.post(
        "/chat",
        json={"cliente": "c2", "mensaje": "dame la receta de pastel de chocolate"},
        headers={"X-API-Key": CLAVE},
    )
    assert r.status_code == 200
    assert "Ninguno" in r.json()["respuesta"] or "agente" in r.json()["respuesta"].lower()