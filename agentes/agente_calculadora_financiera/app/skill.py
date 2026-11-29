"""
Skill del Agente Calculadora Financiera.
Herramienta con datos reales: fórmulas financieras (no respuestas inventadas).
"""
import re

DESCRIPCION = ("Calcula cuotas mensuales de créditos, interés y costo total "
               "usando la fórmula de amortización francesa real.")
SKILL = "creditos, cuotas, tasa de interes, amortizacion, costo total, prestamo, financiamiento"
NO_HACE = "No brinda asesoría financiera personalizada, no aprueba créditos y no maneja cuentas bancarias reales."
EJEMPLO = "¿Cuánto cuesta la cuota mensual de $10.000.000 a 12 meses con tasa anual del 12%?"

_NUMERO = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:\.\d+)?")


def _numeros(texto: str):
    return [float(n.replace(".", "").replace(",", ".")) for n in _NUMERO.findall(texto)]


def calcular_cuota(capital: float, tasa_anual: float, meses: int) -> dict:
    i = (tasa_anual / 100.0) / 12.0
    if i == 0:
        cuota = capital / meses
    else:
        cuota = capital * i / (1 - (1 + i) ** -meses)
    costo_total = cuota * meses
    interes_total = costo_total - capital
    return {
        "capital": capital,
        "tasa_anual": tasa_anual,
        "meses": meses,
        "cuota_mensual": round(cuota, 2),
        "costo_total": round(costo_total, 2),
        "interes_total": round(interes_total, 2),
    }


def es_de_mi_tema(texto: str) -> bool:
    t = texto.lower()
    return any(p in t for p in ["credito", "crédito", "cuota", "tasa", "interes", "interés",
                                "prestamo", "préstamo", "amortiz", "financi", "pago mensual", "monto"])


def ejecutar_skill(texto: str) -> str:
    nums = _numeros(texto)
    if len(nums) < 3:
        return ("Necesito tres datos para calcular la cuota: capital del crédito, "
                "tasa de interés anual (en %) y plazo en meses. "
                "Ejemplo: 'cuota de $10.000.000 a 12 meses con tasa anual 12%'.")
    capital, tasa, meses = nums[0], nums[1], int(nums[2])
    if capital <= 0 or tasa < 0 or meses <= 0:
        return "Los valores deben ser positivos. Revisa capital, tasa y plazo."
    r = calcular_cuota(capital, tasa, meses)
    return (
        f"Cálculo financiero (fórmula de amortización francesa):\n"
        f"- Capital: ${r['capital']:,.0f}\n"
        f"- Tasa anual: {r['tasa_anual']}%\n"
        f"- Plazo: {r['meses']} meses\n"
        f"- Cuota mensual: ${r['cuota_mensual']:,.2f}\n"
        f"- Costo total del crédito: ${r['costo_total']:,.2f}\n"
        f"- Interés total pagado: ${r['interes_total']:,.2f}\n"
        "Nota: estimación matemática sin seguros ni impuestos; no es asesoría financiera."
    )