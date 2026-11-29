"""
Skill del Agente Calculadora de IVA, Descuentos y Precios Finales.
Herramienta con datos reales: fórmulas comerciales reales (IVA 19% Chile, descuentos por porcentaje).
"""
import re

DESCRIPCION = ("Calcula IVA (19%), descuentos por porcentaje y precios finales "
               "usando fórmulas comerciales reales.")
SKILL = "iva, impuesto, descuento, precio final, precio neto, valor agregado, porcentaje, comercio, factura, boleta"
NO_HACE = "No emite boletas ni facturas reales, no gestiona contabilidad y no brinda asesoría tributaria personalizada."
EJEMPLO = "¿Cuánto cuesta un producto de $50.000 con IVA y 10% de descuento?"

_NUMERO = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:\.\d+)?")


def _numeros(texto: str):
    return [float(n.replace(".", "").replace(",", ".")) for n in _NUMERO.findall(texto)]


def calcular_iva(precio_neto: float, tasa_iva: float = 19.0) -> dict:
    iva = precio_neto * (tasa_iva / 100.0)
    total = precio_neto + iva
    return {
        "precio_neto": precio_neto,
        "tasa_iva": tasa_iva,
        "monto_iva": round(iva, 2),
        "precio_con_iva": round(total, 2),
    }


def aplicar_descuento(precio: float, porcentaje_descuento: float) -> dict:
    descuento = precio * (porcentaje_descuento / 100.0)
    final = precio - descuento
    return {
        "precio_original": precio,
        "porcentaje_descuento": porcentaje_descuento,
        "monto_descuento": round(descuento, 2),
        "precio_final": round(final, 2),
    }


def es_de_mi_tema(texto: str) -> bool:
    t = texto.lower()
    return any(p in t for p in ["iva", "impuesto", "descuento", "precio final", "precio neto",
                                "porcentaje", "valor agregado", "factura", "boleta", "comercio",
                                "precio con iva", "precio sin iva"])


def ejecutar_skill(texto: str) -> str:
    nums = _numeros(texto)
    t = texto.lower()

    if "iva" in t or "impuesto" in t or "valor agregado" in t:
        if len(nums) < 1:
            return ("Necesito el precio neto para calcular el IVA. "
                    "Ejemplo: '¿cuánto es el IVA de $50.000?' o 'precio de $100.000 con IVA'.")
        precio = nums[0]
        r = calcular_iva(precio)
        return (
            f"Cálculo de IVA (tasa {r['tasa_iva']}%):\n"
            f"- Precio neto: ${r['precio_neto']:,.0f}\n"
            f"- Monto IVA ({r['tasa_iva']}%): ${r['monto_iva']:,.0f}\n"
            f"- Precio con IVA: ${r['precio_con_iva']:,.0f}\n"
            "Nota: cálculo comercial referencial, no es documento tributario."
        )

    if "descuento" in t:
        if len(nums) < 2:
            return ("Necesito el precio original y el porcentaje de descuento. "
                    "Ejemplo: 'precio $50.000 con 10% de descuento'.")
        precio, descuento = nums[0], nums[1]
        if precio <= 0 or descuento < 0 or descuento > 100:
            return "El precio debe ser positivo y el descuento entre 0% y 100%."
        r = aplicar_descuento(precio, descuento)
        return (
            f"Cálculo de descuento:\n"
            f"- Precio original: ${r['precio_original']:,.0f}\n"
            f"- Descuento ({r['porcentaje_descuento']}%): ${r['monto_descuento']:,.0f}\n"
            f"- Precio final: ${r['precio_final']:,.0f}\n"
            "Nota: cálculo comercial referencial, no incluye otros impuestos."
        )

    if len(nums) >= 2:
        precio, descuento = nums[0], nums[1]
        r_desc = aplicar_descuento(precio, descuento)
        r_iva = calcular_iva(r_desc["precio_final"])
        return (
            f"Cálculo combinado (descuento + IVA):\n"
            f"- Precio original: ${r_desc['precio_original']:,.0f}\n"
            f"- Descuento ({r_desc['porcentaje_descuento']}%): ${r_desc['monto_descuento']:,.0f}\n"
            f"- Precio con descuento: ${r_desc['precio_final']:,.0f}\n"
            f"- IVA (19%): ${r_iva['monto_iva']:,.0f}\n"
            f"- Precio final con IVA: ${r_iva['precio_con_iva']:,.0f}\n"
            "Nota: cálculo comercial referencial, no es documento tributario."
        )

    return ("Dime qué calcular: IVA de un monto, descuento por porcentaje, o ambos. "
            "Ejemplos: 'IVA de $50.000', '$100.000 con 15% de descuento', "
            "'precio $50.000 con 10% de descuento y IVA'.")