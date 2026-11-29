"""
Agente A2A: Calculadora de IVA, Descuentos y Precios Finales — Taller Curso 2 Sesión 3.

Público:   GET /.well-known/agent-card.json , GET /salud
Protegido: POST /message/send  (cabecera X-Api-Key)
"""
import os
from typing import Any, Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

from .skill import ejecutar_skill, es_de_mi_tema, DESCRIPCION, SKILL, NO_HACE, EJEMPLO

AGENT_NAME = os.getenv("AGENT_NAME", "Agente Calculadora de IVA y Descuentos")
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "clave-agente-cambiar-en-produccion")
URL_PUBLICA = os.getenv("URL_PUBLICA", "https://agente-impuestos-descuentos.tudominio.com")

app = FastAPI(title=AGENT_NAME, version="1.0.0")

CARD = {
    "name": AGENT_NAME,
    "version": "1.0.0",
    "descripcion": DESCRIPCION,
    "skill": SKILL,
    "no_hace": NO_HACE,
    "url_publica": URL_PUBLICA,
    "endpoint": "/message/send",
    "auth_required": True,
    "ejemplo": EJEMPLO,
}


@app.get("/.well-known/agent-card.json")
def agent_card():
    return JSONResponse(CARD)


@app.get("/salud")
def salud():
    return {"status": "ok", "agente": AGENT_NAME}


def _extraer_texto(body: Any) -> Optional[str]:
    """Extrae texto de un mensaje A2A message/send o de cuerpo plano."""
    if isinstance(body, dict):
        msg = body.get("message", {})
        partes = msg.get("parts", [])
        if isinstance(partes, list):
            for p in partes:
                if isinstance(p, dict) and p.get("type") == "text" and p.get("text"):
                    return p["text"]
        for clave in ("text", "mensaje", "contenido"):
            if isinstance(body.get(clave), str):
                return body[clave]
    return None


@app.post("/message/send")
async def message_send(request: Request, x_api_key: Optional[str] = Header(None)):
    if x_api_key != AGENT_API_KEY:
        raise HTTPException(status_code=401, detail="Clave del agente requerida")
    body = await request.json()
    texto = _extraer_texto(body)
    if not texto or not isinstance(texto, str) or not texto.strip():
        return {"respuesta": "No puedo leer ese tipo de mensaje. Envíame texto.", "agente": AGENT_NAME}
    if not es_de_mi_tema(texto):
        return {
            "respuesta": (
                f"Amablemente, soy {AGENT_NAME}. Mi skill es: {SKILL}. {NO_HACE} "
                "Esta consulta no es mi tema; pregunta al coordinador por otro agente."
            ),
            "agente": AGENT_NAME,
        }
    respuesta = ejecutar_skill(texto)
    return {"respuesta": respuesta, "agente": AGENT_NAME}