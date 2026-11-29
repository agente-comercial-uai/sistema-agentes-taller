"""
Skill del Agente Validador de RUT Chileno.
Herramienta con datos reales: algoritmo oficial de dígito verificador del RUT chileno (módulo 11).
"""
import re

DESCRIPCION = ("Valida RUT chilenos, calcula el dígito verificador y formatea "
               "RUTs usando el algoritmo oficial de módulo 11.")
SKILL = "rut, rol único tributario, dígito verificador, validar rut, formato rut, dv, chileno"
NO_HACE = "No consulta bases de datos del SII, no verifica identidad de personas y no entrega datos personales."
EJEMPLO = "Valida el RUT 12.345.678-9 o calcula el dígito verificador de 17.234.567"

_PUNTO = re.compile(r"[.\s-]")


def _digito_verificador(rut_sin_puntos: str) -> str:
    """Calcula el dígito verificador de un RUT chileno usando módulo 11."""
    rut_sin_puntos = rut_sin_puntos.replace(".", "").replace("-", "").replace(" ", "")
    if not rut_sin_puntos.isdigit():
        return "0"
    cuerpo = rut_sin_puntos[:-1] if len(rut_sin_puntos) > 1 else rut_sin_puntos
    if not cuerpo.isdigit():
        cuerpo = rut_sin_puntos
    suma = 0
    multiplicador = 2
    for digito in reversed(cuerpo):
        suma += int(digito) * multiplicador
        multiplicador += 1
        if multiplicador > 7:
            multiplicador = 2
    resto = 11 - (suma % 11)
    if resto == 11:
        return "0"
    if resto == 10:
        return "K"
    return str(resto)


def formatear_rut(rut_sin_puntos: str) -> str:
    """Formatea un RUT con puntos y guion."""
    rut_sin_puntos = rut_sin_puntos.replace(".", "").replace("-", "").replace(" ", "")
    if not rut_sin_puntos.isdigit() or len(rut_sin_puntos) < 2:
        return rut_sin_puntos
    cuerpo = rut_sin_puntos[:-1]
    dv = rut_sin_puntos[-1]
    partes = []
    while len(cuerpo) > 3:
        partes.insert(0, cuerpo[-3:])
        cuerpo = cuerpo[:-3]
    partes.insert(0, cuerpo)
    return ".".join(partes) + "-" + dv


def validar_rut(texto_rut: str) -> dict:
    """Valida un RUT chileno completo (con o sin puntos/guion)."""
    limpio = re.sub(r"[.\s-]", "", texto_rut).upper()
    if len(limpio) < 2:
        return {"valido": False, "motivo": "RUT demasiado corto"}
    cuerpo = limpio[:-1]
    dv_ingresado = limpio[-1]
    if not cuerpo.isdigit():
        return {"valido": False, "motivo": "El cuerpo del RUT debe contener solo números"}
    dv_calculado = _digito_verificador(cuerpo)
    valido = dv_ingresado == dv_calculado
    return {
        "valido": valido,
        "rut_formateado": formatear_rut(limpio),
        "cuerpo": cuerpo,
        "dv_ingresado": dv_ingresado,
        "dv_calculado": dv_calculado,
        "motivo": "Dígito verificador correcto" if valido else "Dígito verificador incorrecto",
    }


def calcular_dv(cuerpo_rut: str) -> dict:
    """Calcula el dígito verificador de un cuerpo de RUT."""
    limpio = re.sub(r"[.\s-]", "", cuerpo_rut)
    if not limpio.isdigit():
        return {"valido": False, "motivo": "El cuerpo debe contener solo números"}
    dv = _digito_verificador(limpio)
    return {
        "valido": True,
        "cuerpo": limpio,
        "dv": dv,
        "rut_completo": formatear_rut(limpio + dv),
    }


def es_de_mi_tema(texto: str) -> bool:
    t = texto.lower()
    return any(p in t for p in ["rut", "rol único", "rut unico", "dígito verificador",
                                "digito verificador", "dv", "validar rut", "valida", "validador",
                                "formato rut", "chileno", "sii", "identificador", "calcula"])


def ejecutar_skill(texto: str) -> str:
    t = texto.lower()
    # Extraer posibles RUTs del texto (patrones como 12.345.678-9 o 17234567K)
    candidatos = re.findall(r"\d{1,2}(\.\d{3}){1,2}-[\dkK]|\d{7,8}[\dkK]", t)

    if "calcula" in t or "dv" in t or "dígito" in t or "digito" in t:
        # Buscar cuerpo de RUT (números, con o sin puntos)
        cuerpo_match = re.search(r"(\d{1,2}(?:\.\d{3}){1,2})", t)
        if cuerpo_match:
            cuerpo_limpio = re.sub(r"[.\s-]", "", cuerpo_match.group(1))
            if 7 <= len(cuerpo_limpio) <= 8:
                r = calcular_dv(cuerpo_limpio)
                return (
                    f"Cálculo de dígito verificador:\n"
                    f"- Cuerpo del RUT: {r['cuerpo']}\n"
                    f"- Dígito verificador: {r['dv']}\n"
                    f"- RUT completo: {r['rut_completo']}\n"
                    "Algoritmo oficial de módulo 11 (RUT chileno)."
                )
        return "Dime el cuerpo del RUT (números sin puntos ni guion) para calcular su dígito verificador."

    if candidatos:
        resultado = validar_rut(candidatos[0])
        if resultado["valido"]:
            return (
                f"Validación de RUT:\n"
                f"- RUT: {resultado['rut_formateado']}\n"
                f"- Estado: VÁLIDO\n"
                f"- Dígito verificador: {resultado['dv_ingresado']} (coincide con el calculado)\n"
                "Algoritmo oficial de módulo 11."
            )
        else:
            return (
                f"Validación de RUT:\n"
                f"- RUT ingresado: {candidatos[0]}\n"
                f"- Estado: NO VÁLIDO\n"
                f"- Dígito ingresado: {resultado['dv_ingresado']}\n"
                f"- Dígito correcto: {resultado['dv_calculado']}\n"
                f"- Motivo: {resultado['motivo']}"
            )

    return ("Dime qué RUT validar o de qué cuerpo calcular el dígito verificador. "
            "Ejemplos: 'valida 12.345.678-9' o 'calcula el DV de 17.234.567'.")