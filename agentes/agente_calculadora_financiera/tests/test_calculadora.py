"""
Pruebas rápidas del Agente Calculadora Financiera (sin desplegar).
Ejecutar:  pytest agentes/agente_calculadora_financiera/tests
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Evita colisión del paquete 'app' con el del coordinador al ejecutar suites juntas.
for _m in list(sys.modules):
    if _m == "app" or _m.startswith("app."):
        del sys.modules[_m]

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
CLAVE = "clave-agente-cambiar-en-produccion"


def test_card_publico():
    r = client.get("/.well-known/agent-card.json")
    assert r.status_code == 200
    assert r.json()["name"] == "Agente Calculadora Financiera"


def test_salud_publico():
    r = client.get("/salud")
    assert r.status_code == 200


def test_send_sin_clave_rechazado():
    r = client.post("/message/send", json={"message": {"role": "user", "parts": [{"type": "text", "text": "hola"}]}})
    assert r.status_code == 401


def test_send_no_texto():
    r = client.post(
        "/message/send",
        json={"message": {"role": "user", "parts": [{"type": "image", "data": "xyz"}]}},
        headers={"X-Api-Key": CLAVE},
    )
    assert r.status_code == 200
    assert "No puedo leer" in r.json()["respuesta"]


def test_send_fuera_de_tema():
    r = client.post(
        "/message/send",
        json={"message": {"role": "user", "parts": [{"type": "text", "text": "dame un chiste"}]}},
        headers={"X-Api-Key": CLAVE},
    )
    assert r.status_code == 200
    assert "no es mi tema" in r.json()["respuesta"].lower()


def test_send_cuota_real():
    r = client.post(
        "/message/send",
        json={"message": {"role": "user", "parts": [{"type": "text", "text": "cuota de $10.000.000 a 12 meses tasa anual 12%"}]}},
        headers={"X-Api-Key": CLAVE},
    )
    assert r.status_code == 200
    cuerpo = r.json()["respuesta"]
    assert "888,487" in cuerpo  # cuota esperada ≈ 888.487 (formato $888,487.89)