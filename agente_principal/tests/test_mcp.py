"""Pruebas del handshake MCP (initialize -> notifications/initialized -> tools/call).

Verifican que la sesión MCP se inicia correctamente (inicio de sesión) y que la
llamada a la herramienta queda registrada en el log.
"""

import json
import logging
import os
import subprocess
import sys

os.environ.pop("GOOGLE_API_KEY", None)

from app import mcp_tool  # noqa: E402


def test_servidor_mcp_responde_initialize_y_tools_list():
    """El servidor MCP responde initialize (inicio de sesión) y lista herramientas."""
    mensajes = [
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "test", "version": "1.0"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    entrada = "\n".join(json.dumps(m) for m in mensajes) + "\n"
    proc = subprocess.run(
        [sys.executable, "-c", mcp_tool._SERVER_PY],
        input=entrada,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0
    respuestas = [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]
    assert len(respuestas) == 2  # initialize + tools/list (la notificación no responde)
    assert respuestas[0]["result"]["protocolVersion"] == "2024-11-05"
    assert respuestas[0]["result"]["serverInfo"]["name"] == "servidor-mcp-pyme"
    assert respuestas[1]["result"]["tools"][0]["name"] == "buscar_documentos"


def test_llamar_mcp_registra_inicio_de_sesion(caplog):
    """`_llamar_mcp` hace initialize + initialized antes de tools/call y lo loguea."""
    with caplog.at_level(logging.INFO, logger="agente-principal"):
        mcp_tool._llamar_mcp("buscar_documentos", {"pregunta": "protocolo"})
    texto = caplog.text
    assert "initialize_ok" in texto
    assert "notifications/initialized enviado" in texto
    assert "tools/call" in texto
