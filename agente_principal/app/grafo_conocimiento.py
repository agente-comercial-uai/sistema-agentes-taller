"""Grafo de conocimiento de la PyME (GraphRAG, ampliación +1,0).

Modela entidades y relaciones reales:
  - Servicio -> pertenece_a -> Categoría
  - Servicio -> tiene_precio -> monto
  - Categoría -> agrupada_en -> Familia
  - Servicio -> requiere -> Trámite

El agente responde preguntas que requieran CONECTAR datos recorriendo el grafo,
y usa el recorrido recuperado para sustentar la respuesta. Ejemplo:
"¿Qué servicios de la categoría contable cuestan menos de $50.000?"
"""

from __future__ import annotations

from typing import Any, Dict, List

# --- Grafo como nodos (entidades) y aristas (relaciones) ------------------

NODOS: Dict[str, Dict[str, Any]] = {
    # Categorías (familias)
    "cat_contable": {"tipo": "categoria", "nombre": "Contable", "padre": "financiera"},
    "cat_tributaria": {"tipo": "categoria", "nombre": "Tributaria", "padre": "financiera"},
    "cat_operativa": {"tipo": "categoria", "nombre": "Operativa", "padre": "administracion"},
    # Familias
    "financiera": {"tipo": "familia", "nombre": "Financiera"},
    "administracion": {"tipo": "familia", "nombre": "Administración"},
    # Servicios
    "srv_asesoria": {"tipo": "servicio", "nombre": "Asesoría contable mensual", "precio": 120000, "categoria": "cat_contable", "tramite": "Si"},
    "srv_declaracion": {"tipo": "servicio", "nombre": "Declaración de impuestos", "precio": 45000, "categoria": "cat_tributaria", "tramite": "Si"},
    "srv_boletas": {"tipo": "servicio", "nombre": "Emisión de boletas y facturas", "precio": 15000, "categoria": "cat_operativa", "tramite": "No"},
    "srv_tramites_sii": {"tipo": "servicio", "nombre": "Trámites SII", "precio": 30000, "categoria": "cat_tributaria", "tramite": "Si"},
}

# Relaciones entre nodos: (origen) --relación--> (destino)
ARISTAS: List[Dict[str, str]] = [
    {"de": "srv_asesoria", "rel": "pertenece_a", "a": "cat_contable"},
    {"de": "srv_declaracion", "rel": "pertenece_a", "a": "cat_tributaria"},
    {"de": "srv_boletas", "rel": "pertenece_a", "a": "cat_operativa"},
    {"de": "srv_tramites_sii", "rel": "pertenece_a", "a": "cat_tributaria"},
    {"de": "cat_contable", "rel": "agrupada_en", "a": "financiera"},
    {"de": "cat_tributaria", "rel": "agrupada_en", "a": "financiera"},
    {"de": "cat_operativa", "rel": "agrupada_en", "a": "administracion"},
]


def servicios_de_categoria(categoria: str) -> List[Dict[str, Any]]:
    """Recorre el grafo: devuelve los servicios que pertenecen a una categoría.

    El recorrido: Servicio -> pertenece_a -> Categoría (se invierte para buscar).
    """
    cat_nombre = (categoria or "").strip().lower()
    # Resolver el id de la categoría por nombre (para preguntas con nombre textual).
    cat_ids = [
        nid for nid, n in NODOS.items()
        if n["tipo"] == "categoria" and n["nombre"].lower() == cat_nombre
    ]
    if not cat_ids:
        # Si no coincide por nombre exacto, aceptar por subcadena.
        cat_ids = [
            nid for nid, n in NODOS.items()
            if n["tipo"] == "categoria" and cat_nombre in n["nombre"].lower()
        ]
    if not cat_ids:
        return []

    resultados = []
    for a in ARISTAS:
        if a["rel"] == "pertenece_a" and a["a"] in cat_ids:
            srv = NODOS.get(a["de"], {})
            if srv.get("tipo") == "servicio":
                resultados.append({
                    "servicio": srv["nombre"],
                    "precio": srv["precio"],
                    "categoria": NODOS[a["a"]]["nombre"],
                    "tramite": srv.get("tramite", ""),
                })
    return resultados


def recorrido(categoria: str) -> str:
    """Describe el recorrido del grafo para una consulta por categoría."""
    cat_nombre = (categoria or "").strip().lower()
    cat_ids = [
        nid for nid, n in NODOS.items()
        if n["tipo"] == "categoria" and n["nombre"].lower() == cat_nombre
    ]
    if not cat_ids:
        cat_ids = [
            nid for nid, n in NODOS.items()
            if n["tipo"] == "categoria" and cat_nombre in n["nombre"].lower()
        ]
    if not cat_ids:
        return f"No encontré la categoría '{categoria}' en el grafo."

    cat = NODOS[cat_ids[0]]
    familia = NODOS.get(cat["padre"], {})
    pasos = [
        f"Categoría '{cat['nombre']}' (id {cat_ids[0]})",
        f"-> agrupada_en -> Familia '{familia.get('nombre', '?')}'",
    ]
    for a in ARISTAS:
        if a["rel"] == "pertenece_a" and a["a"] == cat_ids[0]:
            pasos.append(f"-> {NODOS[a['de']]['nombre']} (pertenece_a)")
    return " · ".join(pasos)
