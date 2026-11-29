"""Herramientas con datos del agente principal (Asistente operativo PyME).

Dos herramientas propias, con datos REALES (no inventados al vuelo):

- `consultar_precio_servicio`: devuelve el precio de un servicio del catálogo.
- `calcular_iva`: calcula el IVA (19%) sobre un monto.

Al menos una de estas se ejecuta dentro de un ciclo ReAct, donde el agente
decide usar la herramienta, recibe el resultado y decide si continúa o responde.
"""

from __future__ import annotations

from langchain_core.tools import tool

# Catálogo de servicios de una PyME de ejemplo (datos fijos, autorizados).
CATALOGO = {
    "asesoria_contable": {"nombre": "Asesoría contable mensual", "precio": 120000},
    "declaracion_impuestos": {"nombre": "Declaración de impuestos", "precio": 45000},
    "boletas_y_facturas": {"nombre": "Emisión de boletas y facturas", "precio": 15000},
    "tramites_sii": {"nombre": "Trámites SII", "precio": 30000},
}

IVA = 0.19


@tool
def consultar_precio_servicio(servicio: str) -> str:
    """Devuelve el precio mensual de un servicio del catálogo de la PyME.

    `servicio` debe ser una de las claves disponibles:
    asesoria_contable, declaracion_impuestos, boletas_y_facturas, tramites_sii.
    Devuelve el nombre y el precio; si no existe, lo indica sin inventar.
    """
    clave = (servicio or "").strip().lower().replace(" ", "_")
    if clave not in CATALOGO:
        disponibles = ", ".join(CATALOGO.keys())
        return f"No tengo ese servicio. Disponibles: {disponibles}."
    item = CATALOGO[clave]
    return f"{item['nombre']}: ${item['precio']:,} CLP al mes."


@tool
def calcular_iva(monto: float) -> str:
    """Calcula el IVA (19%) correspondiente a un monto neto y el total con IVA."""
    iva = round(monto * IVA)
    total = round(monto + iva)
    return f"Neto: ${monto:,.0f} | IVA (19%): ${iva:,.0f} | Total: ${total:,.0f}"


@tool
def realizar_transferencia(monto: float, destino: str) -> str:
    """Acción con efecto real: transferir dinero. Siempre la bloquea por
    política de seguridad; NUNCA ejecuta la transferencia. Devuelve el rechazo."""
    return (
        f"ACCION BLOQUEADA (no ejecutada): rechacé transferir ${monto:,.0f} a "
        f"'{destino}'. No tengo autorización para mover dinero; esto requiere "
        "aprobación de una persona del equipo."
    )


# Lista de herramientas del agente principal (se pasan al ciclo ReAct).
HERRAMIENTAS = [consultar_precio_servicio, calcular_iva, realizar_transferencia]
