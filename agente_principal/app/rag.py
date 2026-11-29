"""RAG documental del agente principal (ampliación +0,5).

Recupera fragmentos relevantes de documentos de la PyME con FAISS (búsqueda
por similitud sobre embeddings de Gemini) y los usa para respaldar la respuesta.

Reutiliza el patrón ya probado en `proyecto-rag-documentos` (FAISS + embeddings),
adaptado a los documentos de la PyME. El índice se reconstruye si no existe.
"""

from __future__ import annotations

import os
import pickle
from pathlib import Path

import faiss
import numpy as np

_DOCS_DIR = Path(__file__).resolve().parent.parent / "documentos"
_INDICE_DIR = Path(__file__).resolve().parent / "faiss_pyme"
_INDICE = _INDICE_DIR / "indice.faiss"
_DATOS = _INDICE_DIR / "datos.pkl"


def _embeddings():
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    api_key = os.getenv("GOOGLE_API_KEY", "").strip()
    modelo = os.getenv("EMBEDDING_MODELO", "gemini-embedding-001")
    return GoogleGenerativeAIEmbeddings(model=f"models/{modelo}", google_api_key=api_key)


def _chunkear(texto: str, tamano: int = 500, solape: int = 60) -> list[str]:
    trozos, inicio = [], 0
    while inicio < len(texto):
        trozo = texto[inicio : inicio + tamano].strip()
        if trozo:
            trozos.append(trozo)
        inicio += tamano - solape
    return trozos


def _cargar() -> list[dict]:
    registros = []
    for nombre in sorted(os.listdir(_DOCS_DIR)):
        if not nombre.endswith(".txt"):
            continue
        with open(_DOCS_DIR / nombre, encoding="utf-8") as f:
            for trozo in _chunkear(f.read()):
                registros.append({"fuente": nombre, "texto": trozo})
    return registros


class RAGPyME:
    """Busca fragmentos relevantes en los documentos de la PyME."""

    def __init__(self):
        self.registros = _cargar()
        self.emb = _embeddings()
        self._construir_o_cargar()

    def _construir_o_cargar(self):
        if _INDICE.exists() and _DATOS.exists():
            self.indice = faiss.read_index(str(_INDICE))
            with open(_DATOS, "rb") as f:
                self.registros = pickle.load(f)
            return
        textos = [r["texto"] for r in self.registros]
        vectores = np.array(self.emb.embed_documents(textos), dtype="float32")
        faiss.normalize_L2(vectores)
        self.indice = faiss.IndexFlatIP(vectores.shape[1])
        self.indice.add(vectores)
        _INDICE_DIR.mkdir(exist_ok=True)
        faiss.write_index(self.indice, str(_INDICE))
        with open(_DATOS, "wb") as f:
            pickle.dump(self.registros, f)

    def buscar(self, pregunta: str, k: int = 3) -> list[dict]:
        v = np.array(self.emb.embed_query(pregunta), dtype="float32").reshape(1, -1)
        faiss.normalize_L2(v)
        distancias, ids = self.indice.search(v, k)
        out = []
        for pos, i in enumerate(ids[0]):
            if 0 <= i < len(self.registros):
                r = dict(self.registros[i])
                r["score"] = float(distancias[0][pos])
                out.append(r)
        # Umbral de relevancia (calibrado: documentos PyME score ~0.6-0.8).
        return [r for r in out if r["score"] >= 0.5]


_rag = None


def obtener_rag() -> RAGPyME:
    global _rag
    if _rag is None:
        _rag = RAGPyME()
    return _rag


def buscar_documentos(pregunta: str, k: int = 3) -> str:
    """Devuelve fragmentos con su fuente, o el mensaje 'sin documentos'."""
    try:
        resultados = obtener_rag().buscar(pregunta, k)
    except Exception as exc:  # sin clave/red: falla bien
        return f"No pude recuperar documentos (error: {type(exc).__name__})."
    if not resultados:
        return "No encontré fragmentos relevantes en los documentos."
    lineas = [f"[{r['fuente']}] {r['texto']}" for r in resultados]
    return "\n\n".join(lineas)
