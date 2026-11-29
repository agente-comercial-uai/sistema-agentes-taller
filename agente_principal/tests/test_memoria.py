"""Prueba de memoria persistente (ampliación +0,5).

Demuestra que la memoria sobrevive a un "reinicio": se escribe un hilo en un
checkpointer SQLite, se crea OTRO checkpointer conectado al mismo archivo
(simulando reinicio del proceso) y se verifica que el hilo se recupera.
"""

import os
import tempfile

from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph import StateGraph, MessagesState, END

os.environ.pop("GOOGLE_API_KEY", None)


def _grafo(checkpoint):
    b = StateGraph(MessagesState)
    b.add_node("eco", lambda s: {"messages": [AIMessage(content="ok")]})
    b.set_entry_point("eco")
    b.add_edge("eco", END)
    return b.compile(checkpointer=checkpoint)


def _invocar(checkpoint, thread_id, contenido):
    g = _grafo(checkpoint)
    g.invoke(
        {"messages": [HumanMessage(content=contenido)]},
        config={"configurable": {"thread_id": thread_id}},
    )


def _leer(checkpoint, thread_id):
    g = _grafo(checkpoint)
    return g.get_state(config={"configurable": {"thread_id": thread_id}})


def test_memoria_persiste_entre_reinicios():
    from langgraph.checkpoint.sqlite import SqliteSaver

    tmp = tempfile.mktemp(suffix=".db")
    try:
        # Proceso 1: escribe el hilo dentro del contexto del saver.
        with SqliteSaver.from_conn_string(tmp) as saver1:
            _invocar(saver1, "cliente-7", "mi cliente se llama Maria")

        # "Reinicio": nuevo contexto/saver sobre el MISMO archivo.
        with SqliteSaver.from_conn_string(tmp) as saver2:
            estado = _leer(saver2, "cliente-7")
            assert estado is not None
            mensajes = estado.values.get("messages", [])
            assert any(
                getattr(m, "content", "") == "mi cliente se llama Maria" for m in mensajes
            )
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def test_memoria_no_mezcla_clientes():
    from langgraph.checkpoint.sqlite import SqliteSaver

    tmp = tempfile.mktemp(suffix=".db")
    try:
        with SqliteSaver.from_conn_string(tmp) as saver:
            _invocar(saver, "cliente-A", "hola A")
            _invocar(saver, "cliente-B", "hola B")
            a = _leer(saver, "cliente-A")
            b = _leer(saver, "cliente-B")
            texto_a = " ".join(getattr(m, "content", "") for m in a.values["messages"])
            texto_b = " ".join(getattr(m, "content", "") for m in b.values["messages"])
            assert "hola A" in texto_a
            assert "hola B" in texto_b
            assert "hola B" not in texto_a
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
