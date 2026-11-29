"""API FastAPI del agente principal (router + worker + ReAct + A2A).

Endpoints:
  GET  /salud                    público
  GET  /.well-known/agent-card.json  público (ficha del agente principal)
  POST /chat                     X-API-Key: clave del agente principal
  POST /telegram                 X-Telegram-Secret: secreto del canal
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Any, Dict, Optional

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, MessagesState, END

from .grafo import estado_principal, cargar_fichas, AGENT_CARDS, _aplanar, _crear_checkpointer

AGENT_NAME = os.getenv("AGENT_NAME", "Asistente PyME")
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "clave-principal-cambiar-en-produccion")
TELEGRAM_SECRET = os.getenv("TELEGRAM_SECRET", "secreto-telegram-cambiar")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
URL_PUBLICA = os.getenv("URL_PUBLICA", "https://asistente-pyme.tudominio.com")

# Saver persistente global (se abre en el lifespan de la app y vive todo el proceso).
CHECKPOINTER = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global CHECKPOINTER
    # Abre el context manager asíncrono del saver SQLite y conserva la instancia viva.
    async with _crear_checkpointer() as saver:
        CHECKPOINTER = saver
        cargar_fichas()
        try:
            yield
        finally:
            CHECKPOINTER = None


app = FastAPI(title=AGENT_NAME, version="1.0.0", lifespan=lifespan)


def _grafo():
    builder = StateGraph(MessagesState)
    builder.add_node("principal", lambda s: estado_principal(s))
    builder.set_entry_point("principal")
    builder.add_edge("principal", END)
    return builder.compile(checkpointer=CHECKPOINTER)


class ChatRequest(BaseModel):
    cliente: str
    mensaje: str


@app.get("/salud")
def salud():
    return {"status": "ok", "servicio": AGENT_NAME, "especialistas": list(AGENT_CARDS.keys())}


@app.get("/.well-known/agent-card.json")
def ficha():
    return {
        "name": AGENT_NAME,
        "version": "1.0.0",
        "descripcion": "Asistente operativo para PyME: precios/IVA (por sí mismo) y RUT, descuentos, conversión, financiera (delega a especialistas).",
        "skill": "precios, catálogo, IVA, enrutamiento, delegación A2A",
        "no_hace": "no transfiere dinero, no aprueba créditos, no modifica datos",
        "url_publica": URL_PUBLICA,
        "endpoint": "/chat",
        "auth_required": True,
    }


@app.post("/chat")
async def chat(req: ChatRequest, x_api_key: Optional[str] = Header(None)):
    if x_api_key != AGENT_API_KEY:
        raise HTTPException(status_code=401, detail="Clave del agente principal requerida")
    if not req.mensaje or not isinstance(req.mensaje, str) or not req.mensaje.strip():
        return {"respuesta": "No puedo leer ese mensaje. Envíame texto.", "tipo": "no_texto"}
    grafo = _grafo()
    salida = await grafo.ainvoke(
        {"messages": [HumanMessage(content=req.mensaje)]},
        config={"configurable": {"thread_id": req.cliente}},
    )
    ultimo = salida["messages"][-1]
    return {"respuesta": _aplanar(ultimo.content), "origen": AGENT_NAME}


@app.post("/telegram")
async def telegram(request: Request, x_telegram_secret: Optional[str] = Header(None)):
    if x_telegram_secret != TELEGRAM_SECRET:
        raise HTTPException(status_code=401, detail="Secreto del canal requerido")
    update = await request.json()
    mensaje = update.get("message", {}) or update.get("edited_message", {})
    texto = mensaje.get("text")
    chat_id = mensaje.get("chat", {}).get("id", "desconocido")
    if not texto:
        respuesta = "No puedo leer ese tipo de mensaje. Soy de texto."
    else:
        grafo = _grafo()
        salida = await grafo.ainvoke(
            {"messages": [HumanMessage(content=texto)]},
            config={"configurable": {"thread_id": f"telegram:{chat_id}"}},
        )
        respuesta = _aplanar(salida["messages"][-1].content)
    if TELEGRAM_BOT_TOKEN:
        try:
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                    json={"chat_id": chat_id, "text": respuesta},
                    timeout=5,
                )
        except Exception:
            pass
    return {"ok": True, "respuesta": respuesta}
