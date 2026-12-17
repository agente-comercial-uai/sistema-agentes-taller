"""Herramienta MCP del agente principal (ampliación +0,5).

Implementa un servidor MCP local autocontenido (JSON-RPC 2.0 sobre stdio) y un
cliente que abre una SESIÓN MCP completa antes de invocar la herramienta:

    1) initialize                    -> inicio de sesión (protocolo, capabilities, serverInfo)
    2) notifications/initialized     -> el cliente confirma la sesión
    3) tools/call                    -> invocación de `buscar_documentos`

El handshake `initialize` + `notifications/initialized` es obligatorio en MCP
antes de `tools/call`; aquí se registra en el log para poder evidenciarlo.
"""

from __future__ import annotations

import json
import logging
import subprocess
import textwrap

from langchain_core.tools import tool

logger = logging.getLogger("agente-principal")

_PROTOCOL_VERSION = "2024-11-05"

# Servidor MCP local: proceso Python que habla JSON-RPC 2.0 por stdio y atiende
# initialize, notifications/initialized, tools/list y tools/call.
_SERVER_PY = textwrap.dedent(
    """
    import sys, json

    def _send(obj):
        print(json.dumps(obj), flush=True)

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        method = req.get("method")
        rid = req.get("id")

        if method == "initialize":
            _send({
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "servidor-mcp-pyme", "version": "1.0.0"},
                },
            })
        elif method == "notifications/initialized":
            pass  # notificación: no lleva respuesta
        elif method == "tools/list":
            _send({
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "tools": [{
                        "name": "buscar_documentos",
                        "description": "Busca fragmentos relevantes en los documentos de la PyME.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"pregunta": {"type": "string"}},
                            "required": ["pregunta"],
                        },
                    }]
                },
            })
        elif method == "tools/call":
            nombre = req["params"]["name"]
            args = req["params"].get("arguments", {})
            if nombre == "buscar_documentos":
                try:
                    from app.rag import buscar_documentos
                    texto = buscar_documentos(args.get("pregunta", ""))
                except Exception as e:
                    texto = "ERROR_MCP: " + type(e).__name__
                _send({
                    "jsonrpc": "2.0",
                    "id": rid,
                    "result": {"content": [{"type": "text", "text": texto}]},
                })
            else:
                _send({
                    "jsonrpc": "2.0",
                    "id": rid,
                    "error": {"code": -32601, "message": "tool no encontrada"},
                })
        else:
            _send({
                "jsonrpc": "2.0",
                "id": rid,
                "error": {"code": -32601, "message": "metodo no soportado"},
            })
    """
)


def _llamar_mcp(nombre: str, argumentos: dict) -> str:
    """Abre una sesión MCP (initialize -> initialized) y llama a la herramienta."""
    initialize = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": _PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "asistente-pyme", "version": "1.0.0"},
        },
    }
    initialized = {"jsonrpc": "2.0", "method": "notifications/initialized"}
    tools_call = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": nombre, "arguments": argumentos},
    }
    entrada = "\n".join(json.dumps(m) for m in (initialize, initialized, tools_call)) + "\n"
    python = __import__("sys").executable
    try:
        proc = subprocess.run(
            [python, "-c", _SERVER_PY],
            input=entrada,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(__import__("pathlib").Path(__file__).resolve().parent.parent),
        )
        if proc.returncode != 0:
            return f"ERROR_MCP: el servidor devolvió código {proc.returncode}"

        respuestas = [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]
        if not respuestas:
            return "ERROR_MCP: respuesta vacía"

        # 1) Respuesta al initialize (inicio de sesión MCP)
        init_resp = respuestas[0]
        if "error" in init_resp:
            return f"ERROR_MCP: initialize falló: {init_resp['error'].get('message', 'desconocido')}"
        res_init = init_resp.get("result", {})
        server_info = res_init.get("serverInfo", {})
        logger.info(
            "mcp | sesion | initialize_ok | protocolo=%s | servidor=%s | capabilities=%s",
            res_init.get("protocolVersion"),
            server_info.get("name"),
            res_init.get("capabilities"),
        )
        logger.info("mcp | sesion | notifications/initialized enviado")

        # 2) Respuesta al tools/call
        resp = respuestas[-1]
        logger.info("mcp | tools/call | herramienta=%s | id=%s", nombre, resp.get("id"))
        if "error" in resp:
            return f"ERROR_MCP: {resp['error'].get('message', 'desconocido')}"
        for c in resp.get("result", {}).get("content", []):
            if c.get("type") == "text":
                return c["text"]
        return "ERROR_MCP: respuesta sin contenido"
    except Exception as exc:  # falla bien: no se rompe el flujo
        return f"ERROR_MCP: {type(exc).__name__}"


@tool
def buscar_documentos_via_mcp(pregunta: str) -> str:
    """Busca en los documentos de la empresa mediante el servidor MCP.

    Devuelve los fragmentos relevantes con su fuente. Úsala cuando la consulta
    requiera consultar políticas, protocolos o el catálogo documental.
    """
    return _llamar_mcp("buscar_documentos", {"pregunta": pregunta})


HERRAMIENTAS_MCP = [buscar_documentos_via_mcp]
