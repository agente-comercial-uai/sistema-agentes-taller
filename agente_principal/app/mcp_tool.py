"""Herramienta MCP del agente principal (ampliación +0,5).

Implementa un MCP mínimo autocontenido: el agente principal actúa como
consumidor de un servidor MCP local (JSON-RPC sobre stdio) que expone una
herramienta útil para la PyME: `buscar_documentos`.

Nota de diseño: aquí el "servidor MCP" es un proceso local ligero, para no
depender de `npx` ni de una red externa durante el despliegue. El agente
llama a la herramienta "mediante MCP" (transporte stdio + JSON-RPC 2.0), y
esa llamada produce un efecto en la ejecución (recupera documentos).

El patrón completo con `langchain-mcp-adapters` y un servidor de archivos
externo está documentado en `../proyecto-mcp-archivos` (taller anterior).
"""

from __future__ import annotations

import json
import subprocess
import textwrap

from langchain_core.tools import tool

# Nombre del "servidor MCP" local: un subproceso Python que responde a una
# petición JSON-RPC "tools/call" con la herramienta buscar_documentos.
_SERVER_PY = textwrap.dedent(
    """
    import sys, json
    line = sys.stdin.readline()
    req = json.loads(line)
    if req.get("method") == "tools/call":
        nombre = req["params"]["name"]
        args = req["params"].get("arguments", {})
        if nombre == "buscar_documentos":
            try:
                from app.rag import buscar_documentos
                texto = buscar_documentos(args.get("pregunta", ""))
            except Exception as e:
                texto = "ERROR_MCP: " + type(e).__name__
            out = {"jsonrpc": "2.0", "result": {"content": [{"type": "text", "text": texto}]}, "id": req.get("id")}
        else:
            out = {"jsonrpc": "2.0", "error": {"code": -32601, "message": "tool no encontrada"}, "id": req.get("id")}
        print(json.dumps(out))
    """
)


def _llamar_mcp(nombre: str, argumentos: dict) -> str:
    """Llama a la herramienta `nombre` a través del MCP (transporte stdio)."""
    payload = {
        "jsonrpc": "2.0",
        "method": "tools/call",
        "params": {"name": nombre, "arguments": argumentos},
        "id": 1,
    }
    python = __import__("sys").executable
    try:
        proc = subprocess.run(
            [python, "-c", _SERVER_PY],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(__import__("pathlib").Path(__file__).resolve().parent.parent),
        )
        if proc.returncode != 0:
            return f"ERROR_MCP: el servidor devolvió código {proc.returncode}"
        resp = json.loads(proc.stdout)
        if "error" in resp:
            return f"ERROR_MCP: {resp['error'].get('message', 'desconocido')}"
        for c in resp["result"]["content"]:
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
