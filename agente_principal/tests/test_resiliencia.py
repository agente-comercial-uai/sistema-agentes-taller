"""Pruebas de resiliencia del agente principal (fallar bien).

Provocan fallos controlados (timeout y conexión rechazada) y verifican que
el flujo responde con un mensaje claro, SIN inventar resultados ni caerse.
"""

import os

import httpx
import pytest

os.environ.pop("GOOGLE_API_KEY", None)

from app import grafo  # noqa: E402


@pytest.fixture
def agente_configurado(monkeypatch):
    """Configura un especialista ficticio al que delegar."""
    grafo.AGENT_CARDS["Especialista de Prueba"] = {
        "name": "Especialista de Prueba",
        "skill": "financiera",
        "descripcion": "cálculo financiero de prueba",
        "url": "http://127.0.0.1:9",  # puerto cerrado -> fallo de conexión
    }
    monkeypatch.setitem(grafo.AGENTES_KEYS, "Especialista de Prueba", "clave-test")
    yield
    grafo.AGENT_CARDS.clear()


def test_delegacion_timeout_falla_bien(monkeypatch, agente_configurado):
    """Si el especialista tarda, se informa con mensaje claro y no se inventa."""

    def _post_timeout(*args, **kwargs):
        raise httpx.TimeoutException("timeout simulado")

    monkeypatch.setattr(httpx.Client, "post", _post_timeout)
    nombre, respuesta = grafo._delegar("calcular cuota de 1000000")
    assert nombre == "Especialista de Prueba"
    assert "no respondió a tiempo" in respuesta
    assert "No invento" in respuesta


def test_delegacion_conexion_rechazada_falla_bien(monkeypatch, agente_configurado):
    """Si no se puede conectar, avisa que puede estar apagado y sigue."""

    def _post_connect_error(*args, **kwargs):
        raise httpx.ConnectError("conexión rechazada simulada")

    monkeypatch.setattr(httpx.Client, "post", _post_connect_error)
    nombre, respuesta = grafo._delegar("calcular cuota de 1000000")
    assert nombre == "Especialista de Prueba"
    assert "No pude conectarme" in respuesta


def test_delegacion_error_http_falla_bien(monkeypatch, agente_configurado):
    """Si el especialista responde >200, se informa el código HTTP."""

    class _Respuesta:
        status_code = 500

    def _post_error(*args, **kwargs):
        return _Respuesta()

    monkeypatch.setattr(httpx.Client, "post", _post_error)
    nombre, respuesta = grafo._delegar("calcular cuota de 1000000")
    assert nombre == "Especialista de Prueba"
    assert "HTTP 500" in respuesta


def test_no_reintenta_indefinidamente(monkeypatch):
    """El flujo no hace retries: una sola llamada y termina con mensaje."""
    llamadas = {"n": 0}

    def _post_contador(*args, **kwargs):
        llamadas["n"] += 1
        raise httpx.TimeoutException("timeout")

    monkeypatch.setattr(httpx.Client, "post", _post_contador)
    # Sin especialista configurado no entra a delegar; configuramos uno.
    grafo.AGENT_CARDS["X"] = {"name": "X", "skill": "financiera", "url": "http://x"}
    monkeypatch.setitem(grafo.AGENTES_KEYS, "X", "k")
    try:
        grafo._delegar("financiera")
        grafo._delegar("financiera")
    finally:
        grafo.AGENT_CARDS.clear()
    assert llamadas["n"] == 2  # una por llamada, sin reintentos internos
