"""
Skill del Agente Conversor de Medidas y Fechas.
Herramienta con datos reales: factores de conversión exactos y calendario real (datetime).
"""
import re
from datetime import datetime

DESCRIPCION = ("Convierte unidades de longitud, peso y temperatura, y calcula "
               "días entre fechas o el día de la semana, con datos reales.")
SKILL = "convertir, conversion, metros, kilometros, kilogramos, libras, celsius, fahrenheit, dias entre fechas, dia de la semana"
NO_HACE = "No es una calculadora general ni financiera; solo convierte unidades y fechas."
EJEMPLO = "Convierte 100 pulgadas a centímetros y dime cuántos días hay entre el 1 de enero y el 31 de marzo de 2024."

_LONG = {
    "metro": 1.0, "metros": 1.0, "m": 1.0,
    "kilometro": 1000.0, "kilometros": 1000.0, "kilómetros": 1000.0, "km": 1000.0,
    "centimetro": 0.01, "centimetros": 0.01, "centímetros": 0.01, "cm": 0.01,
    "milimetro": 0.001, "milimetros": 0.001, "milímetros": 0.001, "mm": 0.001,
    "pulgada": 0.0254, "pulgadas": 0.0254,
    "pie": 0.3048, "pies": 0.3048, "ft": 0.3048,
    "yarda": 0.9144, "yardas": 0.9144, "yd": 0.9144,
}
_PESO = {
    "kilogramo": 1.0, "kilogramos": 1.0, "kg": 1.0,
    "gramo": 0.001, "gramos": 0.001, "g": 0.001,
    "tonelada": 1000.0, "toneladas": 1000.0, "t": 1000.0,
    "libra": 0.45359237, "libras": 0.45359237, "lb": 0.45359237,
    "onza": 0.02834952, "onzas": 0.02834952, "oz": 0.02834952,
}


def _normalizar_unidad(u: str) -> str:
    return u.lower().strip().replace("ó", "o").replace("á", "a").replace("é", "e").replace("í", "i").replace("ú", "u")


def convertir_longitud(valor: float, de: str, a: str):
    de = _normalizar_unidad(de); a = _normalizar_unidad(a)
    if de not in _LONG or a not in _LONG:
        return None
    return valor * _LONG[de] / _LONG[a]


def convertir_peso(valor: float, de: str, a: str):
    de = _normalizar_unidad(de); a = _normalizar_unidad(a)
    if de not in _PESO or a not in _PESO:
        return None
    return valor * _PESO[de] / _PESO[a]


def convertir_temperatura(valor: float, de: str, a: str):
    de = _normalizar_unidad(de); a = _normalizar_unidad(a)
    if de == "celsius":
        c = valor
    elif de == "fahrenheit":
        c = (valor - 32) * 5 / 9
    elif de == "kelvin":
        c = valor - 273.15
    else:
        return None
    if a == "celsius":
        return c
    if a == "fahrenheit":
        return c * 9 / 5 + 32
    if a == "kelvin":
        return c + 273.15
    return None


def _parse_fecha(texto: str):
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y"):
        try:
            return datetime.strptime(texto, fmt).date()
        except ValueError:
            continue
    return None


def dias_entre(fecha1: str, fecha2: str):
    f1 = _parse_fecha(fecha1)
    f2 = _parse_fecha(fecha2)
    if f1 is None or f2 is None:
        return None
    return abs((f2 - f1).days)


def dia_de_la_semana(fecha: str):
    f = _parse_fecha(fecha)
    if f is None:
        return None
    return f.strftime("%A")


def es_de_mi_tema(texto: str) -> bool:
    t = texto.lower()
    palabras = ["convertir", "conversión", "conversion", "metros", "kilogramos",
                "libras", "pulgadas", "celsius", "fahrenheit", "kelvin", "longitud",
                "peso", "temperatura", "días entre", "dias entre", "dia de la semana",
                "día de la semana", "cuántos días", "cuantos dias", "dia", "día"]
    return any(p in t for p in palabras)


def ejecutar_skill(texto: str) -> str:
    t = texto.lower()
    # Fechas: "entre X y Y"
    m = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s*(?:a|al|y|hasta)\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", t)
    if m:
        d = dias_entre(m.group(1), m.group(2))
        if d is not None:
            return f"Entre {m.group(1)} y {m.group(2)} hay {d} días (calendario real)."
    # Día de la semana
    m2 = re.search(r"(?:d[aí]a\s+(?:de\s+)?la\s+)?semana\s+(?:de|del)?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", t)
    if m2:
        dia = dia_de_la_semana(m2.group(1))
        if dia:
            dias_es = {"Monday": "lunes", "Tuesday": "martes", "Wednesday": "miércoles",
                       "Thursday": "jueves", "Friday": "viernes", "Saturday": "sábado", "Sunday": "domingo"}
            return f"El {m2.group(1)} es {dias_es.get(dia, dia)} (calendario real)."
    # Conversión: "X unidad a unidad"
    m3 = re.search(r"(\d+(?:[.,]\d+)?)\s*([a-záéíóúñ]+)\s*a\s*([a-záéíóúñ]+)", t)
    if m3:
        valor = float(m3.group(1).replace(",", "."))
        de, a = _normalizar_unidad(m3.group(2)), _normalizar_unidad(m3.group(3))
        r = convertir_longitud(valor, de, a)
        if r is not None:
            return f"{valor} {m3.group(2)} = {r:,.4f} {m3.group(3)} (factor real de longitud)."
        r = convertir_peso(valor, de, a)
        if r is not None:
            return f"{valor} {m3.group(2)} = {r:,.4f} {m3.group(3)} (factor real de peso)."
        r = convertir_temperatura(valor, de, a)
        if r is not None:
            return f"{valor}°{m3.group(2)[:1].upper()} = {r:,.2f}°{m3.group(3)[:1].upper()} (conversión real de temperatura)."
        return f"No reconozco las unidades '{m3.group(2)}' o '{m3.group(3)}'. Uso: metros, km, cm, pulgadas, pies, kg, g, libras, celsius, fahrenheit, kelvin."
    return ("Dime qué convertir y de qué unidad a qué, o las fechas entre las cuales calcular días. "
            "Ejemplo: 'convierte 100 pulgadas a centímetros' o 'cuántos días entre 01/01/2024 y 31/03/2024'.")