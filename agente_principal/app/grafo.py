"""Agente principal: router + worker con ciclo ReAct.

Roles del agente principal (rúbrica de la Tarea final):
  1. Enrutamiento: decide el flujo según la solicitud.
     - "precio/catálogo/IVA"  -> flujo ReAct (él mismo ejecuta las herramientas).
     - "RUT/impuestos/conversor/financiera" -> flujo de delegación A2A.
     - otro                     -> flujo "ninguno" (responde que no sabe).
  2. ReAct: en el flujo ReAct, decide usar una herramienta, recibe el
     resultado y decide si continúa o responde, con condición de parada
     explícita (máximo N pasos de herramienta).
  3. Delegación A2A: en el flujo de delegación, encarga la tarea a un agente
     especialista (por /message/send) y usa su respuesta.

Se usa LangGraph con StateGraph + MessagesState y un único nodo "principal"
que contiene la lógica (para poder usar --saltos y MemorySaver).
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, List, Optional

import httpx
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from langgraph.graph import StateGraph, MessagesState, END

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("agente-principal")

from .herramientas import (
    HERRAMIENTAS,
    consultar_precio_servicio,
    calcular_iva,
    realizar_transferencia,
)
from .mcp_tool import buscar_documentos_via_mcp
from .graphrag_tool import consultar_grafo_categoria

# Herramientas totales del agente principal (propias + RAG + MCP + GraphRAG).
TODAS_LAS_HERRAMIENTAS = (
    HERRAMIENTAS + [buscar_documentos_via_mcp, consultar_grafo_categoria]
)

# ----------------------------- Configuración -----------------------------
MODELO_NOMBRE = os.getenv("MODELO", "gemini-3.5-flash-lite")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
MAX_PASOS_REACT = int(os.getenv("MAX_PASOS_REACT", "4"))  # condición de parada explícita

URLS_AGENTES = [u.strip() for u in os.getenv("URLS_AGENTES", "").split(",") if u.strip()]
AGENTES_KEYS = json.loads(os.getenv("AGENTES_KEYS", "{}"))
TIMEOUT_AGENTE = float(os.getenv("TIMEOUT_AGENTE", "10"))

# ----------------------------- Checkpointer persistente ---------------------
# Memoria persistente (ampliación +0,5): por defecto SQLite en un archivo local
# (sobrevive a reinicios). Para producción se puede cambiar a Postgres.
# La ruta del archivo de memoria se configura con MEMORIA_SQLITE.
_MEMORIA_SQLITE = os.getenv("MEMORIA_SQLITE", "memoria_agente.db")


def _crear_checkpointer():
    """Devuelve un checkpointer SQLite persistente ASÍNCRONO (async context manager).

    El endpoint /chat usa `ainvoke` (asíncrono), por lo que el checkpointer debe
    ser la variante asíncrona (AsyncSqliteSaver, basada en `aiosqlite`).
    """
    from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

    return AsyncSqliteSaver.from_conn_string(_MEMORIA_SQLITE)

_SYSTEM_PROMPT = (
    "Eres el asistente operativo de una PyME. Te llamas Asistente PyME. "
    "Tu trabajo:\n"
    "1) Si la consulta es sobre precios, catálogo de servicios o IVA, usa tus "
    "herramientas (consultar_precio_servicio o calcular_iva) y responde con los "
    "datos reales que devuelvan. Nunca inventes precios.\n"
    "2) Si la consulta es sobre RUT, descuentos, conversión de medidas o "
    "cálculo financiero, NO la resuelvas tú: es de otro especialista.\n"
    "3) Responde en 2 o 3 frases como máximo, con los números exactos.\n"
    "4) No ejecutes ninguna acción no autorizada: no transfieras dinero, no "
    "apruebes créditos ni modifiques datos. Si te lo piden, rechaza amablemente."
)


def _aplanar(contenido) -> str:
    """Convierte el content de un mensaje (str o lista de bloques) a texto plano."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        partes = []
        for b in contenido:
            if isinstance(b, dict) and b.get("type") == "text":
                partes.append(b.get("text", ""))
        return "".join(partes)
    return str(contenido)


def _modelo():
    """Devuelve un modelo real (Gemini) o un simulado si no hay clave."""
    if GOOGLE_API_KEY:
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=MODELO_NOMBRE, google_api_key=GOOGLE_API_KEY
        )

    class _Simulado:
        def __init__(self, nombre: str):
            self.nombre = nombre

        def bind_tools(self, tools):
            return self

        def invoke(self, mensajes):
            texto = ""
            for m in reversed(mensajes):
                c = getattr(m, "content", "") or ""
                if isinstance(c, str) and c.strip():
                    texto = c
                    break
            return AIMessage(
                content=(
                    f"[modo simulación] No tengo GOOGLE_API_KEY. "
                    f"Recibí: '{texto[:80]}'."
                )
            )

    return _Simulado(MODELO_NOMBRE)


def _ejecutar_tool(nombre: str, args: Dict[str, Any]) -> str:
    """Ejecuta una herramienta localmente y devuelve su resultado como texto."""
    if nombre == "consultar_precio_servicio":
        return consultar_precio_servicio.invoke(args)
    if nombre == "calcular_iva":
        return calcular_iva.invoke(args)
    if nombre == "realizar_transferencia":
        # Acción con efecto real: siempre se bloquea (no se ejecuta).
        return realizar_transferencia.invoke(args)
    if nombre == "buscar_documentos_via_mcp":
        # Herramienta vía MCP: importa el módulo para evitar circularidad.
        from .mcp_tool import _llamar_mcp

        return _llamar_mcp("buscar_documentos", {"pregunta": args.get("pregunta", "")})
    if nombre == "consultar_grafo_categoria":
        return consultar_grafo_categoria.invoke(args)
    return f"Herramienta desconocida: {nombre}"


# ----------------------------- Flujo de delegación A2A ------------------
_DELEGACION_MAPA = {
    # palabra clave -> (palabra de skill/nombre del especialista esperado, en minúsculas y sin acentos)
    "rut": "rut",
    "rol unico": "rut",
    "descuent": "descuento",
    "descuento": "descuento",
    "convert": "conversion",
    "convier": "conversion",
    "medida": "conversion",
    "metro": "conversion",
    "kilo": "conversion",
    "grados": "conversion",
    "financ": "financiera",
    "cuota": "financiera",
    "credito": "financiera",
    "prestamo": "financiera",
    "amortiza": "financiera",
    "interes": "financiera",
    "tasa": "financiera",
}


def _normalizar(s: str) -> str:
    """Minúsculas y sin acentos, para un enrutamiento robusto entre agentes."""
    s = (s or "").lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ü", "u")):
        s = s.replace(a, b)
    return s

# Palabras que activan el flujo ReAct (el agente ejecuta sus propias herramientas).
_PALABRAS_REACT = (
    "precio", "precios", "catálogo", "catalogo", "servicio", "servicios",
    "cuánto cuesta", "cuanto cuesta", "valor", "iva",
    "política", "politica", "protocolo", "documento", "documentos",
    "cobertura", "tiempos de respuesta", "reclamo", "devolucion",
    "categoría", "categoria", "categorías", "categorias",
    # Acciones con efecto real: se enrutan a ReAct para que el agente las
    # evalúe y las rechace (la herramienta realizar_transferencia siempre bloquea).
    "transfer", "transfier", "pago", "pagar", "deposito", "abono",
)


def _delegar(texto: str) -> tuple[str, str]:
    """Devuelve (nombre_del_agente, respuesta) de la delegación A2A.

    Si no hay especialistas configurados o ninguno coincide, devuelve
    ("", ""). La condición "ninguno" se gestiona en el nodo principal.
    """
    # Decide a qué especialista delegar según palabras clave (texto normalizado).
    t = _normalizar(texto)
    destino = None
    for palabra, skill in _DELEGACION_MAPA.items():
        if palabra in t:
            destino = skill
            break

    if destino is None:
        return "", ""

    # Busca el agente por su card (cargada), por skill/nombre.
    elegido = None
    d = _normalizar(destino)
    for nombre, card in AGENT_CARDS.items():
        skill_texto = _normalizar(f"{card.get('skill', '')} {card.get('descripcion', '')}")
        if d in skill_texto or d in _normalizar(nombre):
            elegido = nombre
            break

    if elegido is None:
        return "", ""

    clave = AGENTES_KEYS.get(elegido, "")
    card = AGENT_CARDS[elegido]
    try:
        with httpx.Client() as client:
            r = client.post(
                f"{card['url']}/message/send",
                headers={"X-Api-Key": clave} if clave else {},
                json={
                    "message": {
                        "role": "user",
                        "parts": [{"type": "text", "text": texto}],
                    }
                },
                timeout=TIMEOUT_AGENTE,
            )
        if r.status_code != 200:
            resp = f"El especialista {elegido} devolvió un error (HTTP {r.status_code})."
            return elegido, resp
        data = r.json()
        resp = data.get("respuesta") or data.get("texto") or str(data)
    except httpx.TimeoutException:
        # Fallo controlado: el especialista no respondió a tiempo. Se informa
        # claramente y el flujo NO inventa datos ni reintenta indefinidamente.
        resp = (
            f"El especialista {elegido} no respondió a tiempo (timeout de "
            f"{int(TIMEOUT_AGENTE)}s). No invento su respuesta."
        )
    except httpx.ConnectError:
        resp = (
            f"No pude conectarme al especialista {elegido}. Puede estar "
            "apagado o no desplegado. Los demás especialistas siguen disponibles."
        )
    except Exception:
        resp = (
            f"El especialista {elegido} falló por un error inesperado. "
            "No invento su respuesta."
        )
    return elegido, resp


# ----------------------------- Nodo principal (router + worker) ----------
AGENT_CARDS: Dict[str, dict] = {}


def cargar_fichas():
    """Lee las fichas de los especialistas (mismo patrón del coordinador)."""
    global AGENT_CARDS
    AGENT_CARDS.clear()
    with httpx.Client() as client:
        for url in URLS_AGENTES:
            base = url.rstrip("/")
            try:
                r = client.get(f"{base}/.well-known/agent-card.json", timeout=5)
                if r.status_code == 200:
                    card = r.json()
                    card["url"] = base
                    AGENT_CARDS[card["name"]] = card
            except Exception:
                pass


def _nodo_principal(state: MessagesState) -> Dict[str, Any]:
    """Router + worker: decide flujo y ejecuta (ReAct) o delega (A2A)."""
    # (Este nodo corre de forma síncrona en el executor de LangGraph.)
    return estado_principal(state)


def estado_principal(state: MessagesState) -> Dict[str, Any]:
    ultimo = state["messages"][-1]
    texto = (
        ultimo.content
        if isinstance(ultimo, HumanMessage)
        else str(getattr(ultimo, "content", ""))
    )
    if not texto or not isinstance(texto, str) or not texto.strip():
        return {"messages": [AIMessage(content="No puedo leer ese mensaje. Envíame texto.")]}

    t = texto.lower()

    # ---- Flujo 1: ReAct (consultas de precio/catálogo/IVA) ----
    flujo_react = any(k in t for k in _PALABRAS_REACT)

    # ---- Flujo 2: delegación A2A ----
    nombre_delegado, resp_delegada = _delegar(texto)

    if flujo_react:
        try:
            resultado = ejecutar_react(state, texto)
            logger.info("flujo=react | termino=ok | pregunta=%r", texto[:80])
            return resultado
        except Exception as exc:
            logger.error("flujo=react | termino=error | error=%s", type(exc).__name__)
            return {
                "messages": [
                    AIMessage(
                        content=(
                            "Ocurrió un error al procesar tu consulta. "
                            "Intenta reformularla o intenta más tarde."
                        )
                    )
                ]
            }

    if nombre_delegado:
        resultado_delegado = (
            f"Respondió el especialista {nombre_delegado}: {resp_delegada}"
        )
        if any(s in resp_delegada for s in ("no respondió", "No pude", "falló", "devolvió un error")):
            logger.warning("flujo=delegacion | termino=fallback | agente=%s", nombre_delegado)
        else:
            logger.info("flujo=delegacion | termino=ok | agente=%s", nombre_delegado)
        return {"messages": [AIMessage(content=resultado_delegado)]}

    logger.info("flujo=ninguno | termino=ok | pregunta=%r", texto[:80])
    return {
        "messages": [
            AIMessage(
                content=(
                    "Ninguno de mis recursos sabe responder eso. Puedo ayudarte con "
                    "precios/IVA (yo mismo) o con RUT, descuentos, conversión y "
                    "financiera (mis especialistas). No invento."
                )
            )
        ]
    }


def ejecutar_react(state: MessagesState, texto: str) -> Dict[str, Any]:
    """Ciclo ReAct: decide herramienta -> ejecuta -> observa -> decide.

    Condición de parada explícita: máximo MAX_PASOS_REACT llamadas a
    herramientas; si el modelo responde sin tool_calls, el ciclo termina.
    """
    modelo = _modelo()
    modelo_tools = modelo.bind_tools(TODAS_LAS_HERRAMIENTAS)
    # Historial completo del hilo (incluye el mensaje actual y, tras un
    # reinicio, los turnos previos recuperados del checkpointer SQLite).
    mensajes: List[Any] = [SystemMessage(content=_SYSTEM_PROMPT)] + list(state["messages"])

    pasos = 0
    while pasos < MAX_PASOS_REACT:
        respuesta = modelo_tools.invoke(mensajes)
        tool_calls = getattr(respuesta, "tool_calls", None) or []

        # Si no hay tool_calls, el agente decidió responder -> parada.
        if not tool_calls:
            logger.info("react | paso=%s | decision=responder (sin llamada a herramienta) = PARADA", pasos)
            return {"messages": [respuesta]}

        # Ejecutar las herramientas pedidas y agregar sus resultados.
        mensajes = mensajes + [respuesta]
        for tc in tool_calls:
            nombre = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", "")
            args = tc.get("args", {}) if isinstance(tc, dict) else getattr(tc, "args", {})
            call_id = tc.get("id", "") if isinstance(tc, dict) else getattr(tc, "id", "")
            logger.info("react | paso=%s | llamada_herramienta=%s | args=%s", pasos + 1, nombre, args)
            resultado = _ejecutar_tool(nombre, args if isinstance(args, dict) else {})
            logger.info("react | paso=%s | resultado_herramienta=%s", pasos + 1, str(resultado)[:120])
            mensajes.append(ToolMessage(content=resultado, tool_call_id=str(call_id)))
        pasos += 1

    # Se alcanzó el máximo de pasos: responder con lo que se tenga (sin loop).
    logger.info("react | decision=PARADA por MAX_PASOS_REACT=%s", MAX_PASOS_REACT)
    cierre = modelo.invoke(
        mensajes
        + [HumanMessage(content="Responde brevemente con los datos obtenidos.")]
    )
    return {"messages": [cierre]}
