"""
Pruebas rápidas del Agente Conversor de Medidas y Fechas (sin desplegar).
Ejecutar:  pytest agentes/agente_conversor_medidas/tests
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
    assert r.json()["name"] == "Agente Conversor de Medidas y Fechas"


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
        json={"message": {"role": "user", "parts": [{"type": "text", "text": "precio del dólar hoy"}]}},
        headers={"X-Api-Key": CLAVE},
    )
    assert r.status_code == 200
    assert "no es mi tema" in r.json()["respuesta"].lower()


def test_send_conversion_real():
    r = client.post(
        "/message/send",
        json={"message": {"role": "user", "parts": [{"type": "text", "text": "convierte 100 pulgadas a centímetros"}]}},
        headers={"X-Api-Key": CLAVE},
    )
    assert r.status_code == 200
    cuerpo = r.json()["respuesta"]
    assert "254" in cuerpo  # 100 pulgadas * 2.54 = 254 cm