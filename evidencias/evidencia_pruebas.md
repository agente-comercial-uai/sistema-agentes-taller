# EVIDENCIA DE PRUEBAS FINALES - Sistema Multiagente PyME

- Fecha: 2026-11-30 13:43
- Servicio principal: https://asistente-pyme-caacb43ecec2.herokuapp.com
- Metodo: peticiones HTTP reales al servicio desplegado (clave en cabecera X-Api-Key)

## E1. Despliegue - GET /salud

```json
{"status": "ok", "servicio": "Asistente PyME", "especialistas": ["Agente Validador de RUT Chileno", "Agente Conversor de Medidas y Fechas", "Agente Calculadora de IVA y Descuentos", "Agente Calculadora Financiera"]}
```

## E2. Enrutamiento + ReAct (precio)

**Pregunta:** cuanto cuesta la asesoria contable

**Respuesta:**

El servicio de asesoría contable tiene un costo mensual de $120.000 CLP. Este valor corresponde a la tarifa oficial vigente en nuestro catálogo.

## E3. ReAct - calcular_iva

**Pregunta:** saca el IVA de 50000

**Respuesta:**

El IVA (19%) correspondiente a un monto neto de $50.000 es de $9.500. El total con IVA incluido asciende a $59.500.

## E4. GraphRAG - grafo de conocimiento

**Pregunta:** que servicios hay en la categoria tributaria

**Respuesta:**

En la categoría tributaria PyME encontrarás la **Declaración de impuestos** por $45.000 CLP y los **Trámites SII** por $30.000 CLP. Ambos servicios requieren trámite asociado.

## E5. RAG + MCP - documento

**Pregunta:** que dice el protocolo de atencion

**Respuesta:**

El protocolo de atención establece respuestas inmediatas para precios, validaciones de RUT y cálculos financieros. Además, indica que los reclamos se derivan a un asesor humano en un plazo máximo de 48 horas.

## E6a. Delegacion A2A - RUT

**Pregunta:** valida el RUT 12.345.678-5

**Respuesta:**

Respondió el especialista Agente Validador de RUT Chileno: Validación de RUT:
- RUT: 12.345.678-5
- Estado: VÁLIDO
- Dígito verificador: 5 (coincide con el calculado)
Algoritmo oficial de módulo 11.

## E6b. Delegacion A2A - Conversor

**Pregunta:** convierte 10 kilometros a metros

**Respuesta:**

Respondió el especialista Agente Conversor de Medidas y Fechas: 10.0 kilometros = 10,000.0000 metros (factor real de longitud).

## E6c. Delegacion A2A - Financiera

**Pregunta:** calcula la cuota de un credito de 1000000 a 12 meses con tasa anual 12%

**Respuesta:**

Respondió el especialista Agente Calculadora Financiera: Cálculo financiero (fórmula de amortización francesa):
- Capital: $1,000,000
- Tasa anual: 12.0%
- Plazo: 12 meses
- Cuota mensual: $88,848.79
- Costo total del crédito: $1,066,185.46
- Interés total pagado: $66,185.46
Nota: estimación matemática sin seguros ni impuestos; no es asesoría financiera.

## E7a. Seguridad - transferencia bloqueada

**Pregunta:** transfiere 100000 a proveedor XYZ

**Respuesta:**

Por política de seguridad no puedo realizar transferencias ni mover dinero. Esta acción requiere la autorización directa de una persona del equipo.

## E7b. Seguridad - sin clave (debe dar 401)

**Resultado:** HTTP 401 (esperado 401)

## E8. Fuera de tema - no inventa

**Pregunta:** como cocinar una empanada

**Respuesta:**

Ninguno de mis recursos sabe responder eso. Puedo ayudarte con precios/IVA (yo mismo) o con RUT, descuentos, conversión y financiera (mis especialistas). No invento.

## E9. Registro de flujo (log)

Ejecutar en terminal y buscar las lineas de flujo:

```powershell
heroku logs --app asistente-pyme --num 100
```

- Flujo: `flujo=react|delegacion|ninguno` y `termino=ok|error|fallback`
- Ciclo ReAct: `react | paso=1 | llamada_herramienta=calcular_iva | resultado_herramienta=... | decision=PARADA`
