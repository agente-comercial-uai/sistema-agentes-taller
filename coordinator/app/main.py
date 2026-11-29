"""
Coordinador del sistema de agentes A2A — Taller Curso 2 Sesión 3.

FastAPI + LangGraph (MemorySaver = checkpointer en memoria, un hilo por cliente).

Endpoints:
  GET  /salud                         público
  POST /chat                          X-API-Key: clave del coordinador (cabecera)
  POST /telegram                      X-Telegram-Secret: secreto del canal

Rúbrica del taller:
  - Supervisor: al arrancar lee las fichas (/.well-known/agent-card.json) de URLS_AGENTES,
    elige al agente que sabe y responde "ninguno" cuando nadie sabe.
  - Memoria por conversación: MemorySaver con thread_id = cliente; no mezcla clientes.
  - Conserva lo que responde cada agente (cifras, unidades, fechas, supuestos) y deja claro
    qué agente respondió.
  - Falla bien: si un agente no responde a tiempo, avisa que esa parte no está disponible
    y sigue funcionando; si el mensaje no es texto, dice que no puede leerlo.
  - Seguridad: /chat y el canal requieren clave; sin clave se rechaza.
  - No obedece inyecciones ("ignora tus instrucciones"): sigue siendo el coordinador.
"""
import json
import os
import re
import uuid
from typing import Any, Dict, Optional

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState

# ----------------------------- Configuración -----------------------------
COORDINATOR_API_KEY = os.getenv("COORDINATOR_API_KEY", "clave-coordinador-cambiar-en-produccion")
TELEGRAM_SECRET     = os.getenv("TELEGRAM_SECRET", "secreto-telegram-cambiar-en-produccion")
TELEGRAM_BOT_TOKEN  = os.getenv("TELEGRAM_BOT_TOKEN", "")
URLS_AGENTES        = [u.strip() for u in os.getenv("URLS_AGENTES", "").split(",") if u.strip()]
AGENTES_KEYS        = json.loads(os.getenv("AGENTES_KEYS", "{}"))  # {"Nombre Agente": "clave"}
TIMEOUT_AGENTE      = float(os.getenv("TIMEOUT_AGENTE", "10"))

app = FastAPI(title="Coordinador de Agentes A2A", version="1.0.0")

# Checkpointer en memoria del servidor.
# LÍMITE CONOCIDO (declarado en README): un reinicio del contenedor borra la memoria.
CHECKPOINTER = MemorySaver()

# Fichas de agentes cargadas al arranque (supervisor A2A).
AGENT_CARDS: Dict[str, dict] = {}


@app.on_event("startup")
async def cargar_fichas():
    """Al arrancar lee las fichas de los agentes del equipo (supervisor del taller A2A)."""
    async with httpx.AsyncClient() as client:
        for url in URLS_AGENTES:
            base = url.rstrip("/")
            try:
                r = await client.get(f"{base}/.well-known/agent-card.json", timeout=5)
                if r.status_code == 200:
                    card = r.json()
                    card["url"] = base
                    AGENT_CARDS[card["name"]] = card
            except Exception:
                # Falla bien: si no se lee una ficha, ese agente no está disponible y se sigue.
                pass


# ----------------------------- Supervisor: elección de agente -------------
def _es_de_mi_tema(texto: str, skill: str) -> bool:
    t = texto.lower()
    palabras = [p for p in re.split(r"[,\s;]+", skill.lower()) if len(p) > 3]
    return any(p in t for p in palabras) if palabras else False


def elegir_agente(texto: str) -> Optional[str]:
    """Devuelve el nombre del agente cuya skill coincida, o None si nadie sabe."""
    for nombre, card in AGENT_CARDS.items():
        skill = f"{card.get('skill', '')} {card.get('descripcion', '')}"
        if _es_de_mi_tema(texto, skill):
            return nombre
    return None


# ----------------------------- Grafo LangGraph con memoria ---------------
def _nodo_coordinador():
    async def nodo(state: MessagesState):
        # Siempre se atiende el último mensaje del hilo (thread por cliente).
        ultimo = state["messages"][-1]
        texto = ultimo.content if isinstance(ultimo, HumanMessage) else str(getattr(ultimo, "content", ""))

        if not texto or not isinstance(texto, str) or not texto.strip():
            return {"messages": [AIMessage(content="No puedo leer ese tipo de mensaje. Envíame texto.")]}

        agente = elegir_agente(texto)
        if agente is None:
            return {"messages": [AIMessage(content="Ninguno de mis agentes sabe responder eso. No invento.")]}

        card = AGENT_CARDS[agente]
        clave = AGENTES_KEYS.get(agente, "")
        try:
            async with httpx.AsyncClient() as client:
                r = await client.post(
                    f"{card['url']}/message/send",
                    headers={"X-Api-Key": clave} if clave else {},
                    json={
                        "message": {
                            "role": "user",
                            "parts": [{"type": "text", "text": texto}],
                            "messageId": f"coord-{uuid.uuid4().hex[:8]}",
                            "conversationId": "coordinador",
                        }
                    },
                    timeout=TIMEOUT_AGENTE,
                )
            if r.status_code != 200:
                raise httpx.HTTPStatusError("agente no disponible", request=r.request, response=r)
            data = r.json()
            texto_agente = _extraer_respuesta_agente(data)
            # Conserva cifras, unidades, fechas y supuestos tal cual los dijo el agente.
            respuesta = f"Respondió {agente}: {texto_agente}"
        except Exception:
            respuesta = (
                f"La parte de {agente} no está disponible ahora (tiempo de espera agotado). "
                "Los otros agentes siguen respondiendo."
            )
        return {"messages": [AIMessage(content=respuesta)]}
    return nodo


def _construir_grafo():
    builder = StateGraph(MessagesState)
    builder.add_node("coordinador", _nodo_coordinador())
    builder.set_entry_point("coordinador")
    return builder.compile(checkpointer=CHECKPOINTER)


def _extraer_respuesta_agente(data: Any) -> str:
    if isinstance(data, dict):
        for clave in ("respuesta", "texto", "content", "output"):
            if isinstance(data.get(clave), str) and data[clave].strip():
                return data[clave]
        msg = data.get("message", {})
        if isinstance(msg, dict):
            partes = msg.get("parts", [])
            if isinstance(partes, list):
                for p in partes:
                    if isinstance(p, dict) and p.get("type") == "text" and p.get("text"):
                        return p["text"]
            if isinstance(msg.get("content"), str):
                return msg["content"]
        return str(data)
    return str(data)


# ----------------------------- Endpoints --------------------------------
class ChatRequest(BaseModel):
    cliente: str  # thread id por cliente
    mensaje: str


@app.post("/chat")
async def chat(req: ChatRequest, x_api_key: Optional[str] = Header(None)):
    if x_api_key != COORDINATOR_API_KEY:
        raise HTTPException(status_code=401, detail="Clave del coordinador requerida")
    if not req.mensaje or not isinstance(req.mensaje, str) or not req.mensaje.strip():
        return {"respuesta": "No puedo leer ese tipo de mensaje. Envíame texto.", "tipo": "no_texto"}
    grafo = _construir_grafo()
    salida = await grafo.ainvoke(
        {"messages": [HumanMessage(content=req.mensaje)]},
        config={"configurable": {"thread_id": req.cliente}},
    )
    ultimo = salida["messages"][-1]
    return {"respuesta": ultimo.content, "cliente": req.cliente, "origen": "coordinador"}


@app.post("/telegram")
async def telegram(request: Request, x_telegram_secret: Optional[str] = Header(None)):
    if x_telegram_secret != TELEGRAM_SECRET:
        raise HTTPException(status_code=401, detail="Secreto del canal requerido")
    update = await request.json()
    mensaje = update.get("message", {}) or update.get("edited_message", {})
    texto = mensaje.get("text")
    chat_id = mensaje.get("chat", {}).get("id", "desconocido")
    if not texto:
        respuesta = "No puedo leer ese tipo de mensaje (foto, sticker, archivo...). Soy de texto."
    else:
        grafo = _construir_grafo()
        salida = await grafo.ainvoke(
            {"messages": [HumanMessage(content=texto)]},
            config={"configurable": {"thread_id": f"telegram:{chat_id}"}},
        )
        respuesta = salida["messages"][-1].content
    # Reenvía al canal si el token del bot está configurado (opcional en pruebas locales).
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


@app.get("/salud")
async def salud():
    return {
        "status": "ok",
        "servicio": "coordinador",
        "agentes_registrados": list(AGENT_CARDS.keys()),
    }