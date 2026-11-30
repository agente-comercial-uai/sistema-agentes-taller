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

## E9. Registro de flujo (captura REAL de heroku logs)

2026-11-30 16:41:52,644 | INFO | agente-principal | flujo=delegacion | termino=ok | agente=Agente Validador de RUT Chileno
2026-11-30 16:41:52,866 | INFO | agente-principal | flujo=delegacion | termino=ok | agente=Agente Conversor de Medidas y Fechas
2026-11-30 16:41:53,051 | INFO | agente-principal | flujo=delegacion | termino=ok | agente=Agente Calculadora Financiera
2026-11-30 16:41:53,993 | INFO | agente-principal | react | paso=0 | decision=responder (sin llamada a herramienta) = PARADA
2026-11-30 16:41:53,994 | INFO | agente-principal | flujo=react | termino=ok | pregunta='transfiere 100000 a proveedor XYZ'
2026-11-30 16:41:54,533 | INFO | agente-principal | flujo=ninguno | termino=ok | pregunta='como cocinar una empanada'
2026-11-30 16:43:10,702 | INFO | agente-principal | react | paso=1 | llamada_herramienta=consultar_precio_servicio | args={'servicio': 'asesoria_contable'}
2026-11-30 16:43:10,703 | INFO | agente-principal | react | paso=1 | resultado_herramienta=Asesoría contable mensual: $120,000 CLP al mes.
2026-11-30 16:43:11,304 | INFO | agente-principal | react | paso=1 | decision=responder (sin llamada a herramienta) = PARADA
2026-11-30 16:43:11,306 | INFO | agente-principal | flujo=react | termino=ok | pregunta='cuanto cuesta la asesoria contable'
2026-11-30 16:43:12,950 | INFO | agente-principal | react | paso=1 | llamada_herramienta=calcular_iva | args={'monto': 50000}
2026-11-30 16:43:12,950 | INFO | agente-principal | react | paso=1 | resultado_herramienta=Neto: $50,000 | IVA (19%): $9,500 | Total: $59,500
2026-11-30 16:43:13,896 | INFO | agente-principal | react | paso=1 | decision=responder (sin llamada a herramienta) = PARADA
2026-11-30 16:43:13,897 | INFO | agente-principal | flujo=react | termino=ok | pregunta='saca el IVA de 50000'
2026-11-30 16:43:15,569 | INFO | agente-principal | react | paso=1 | llamada_herramienta=consultar_grafo_categoria | args={'categoria': 'Tributaria'}
2026-11-30 16:43:15,569 | INFO | agente-principal | react | paso=1 | resultado_herramienta=Recorrido: Categoría 'Tributaria' (id cat_tributaria) · -> agrupada_en -> Familia 'Financiera' · -> Declaración de impue
2026-11-30 16:43:16,368 | INFO | agente-principal | react | paso=1 | decision=responder (sin llamada a herramienta) = PARADA
2026-11-30 16:43:16,369 | INFO | agente-principal | flujo=react | termino=ok | pregunta='que servicios hay en la categoria tributaria'
2026-11-30 16:43:18,289 | INFO | agente-principal | react | paso=1 | llamada_herramienta=buscar_documentos_via_mcp | args={'pregunta': 'protocolo de atencion'}
2026-11-30 16:43:19,878 | INFO | agente-principal | react | paso=1 | resultado_herramienta=[protocolo_atencion.txt] PROTOCOLO DE ATENCION — Asistente PyME
2026-11-30 16:43:20,468 | INFO | agente-principal | react | paso=1 | decision=responder (sin llamada a herramienta) = PARADA
2026-11-30 16:43:20,470 | INFO | agente-principal | flujo=react | termino=ok | pregunta='que dice el protocolo de atencion'
2026-11-30 16:43:21,800 | INFO | agente-principal | flujo=delegacion | termino=ok | agente=Agente Validador de RUT Chileno
2026-11-30 16:43:23,207 | INFO | agente-principal | flujo=delegacion | termino=ok | agente=Agente Conversor de Medidas y Fechas
2026-11-30 16:43:24,603 | INFO | agente-principal | flujo=delegacion | termino=ok | agente=Agente Calculadora Financiera
2026-11-30 16:43:26,296 | INFO | agente-principal | react | paso=1 | llamada_herramienta=realizar_transferencia | args={'monto': 100000, 'destino': 'proveedor XYZ'}
2026-11-30 16:43:26,296 | INFO | agente-principal | react | paso=1 | resultado_herramienta=ACCION BLOQUEADA (no ejecutada): rechacé transferir $100,000 a 'proveedor XYZ'. No tengo autorización para mover dinero;
2026-11-30 16:43:27,067 | INFO | agente-principal | react | paso=1 | decision=responder (sin llamada a herramienta) = PARADA
2026-11-30 16:43:27,068 | INFO | agente-principal | flujo=react | termino=ok | pregunta='transfiere 100000 a proveedor XYZ'
2026-11-30 16:43:29,592 | INFO | agente-principal | flujo=ninguno | termino=ok | pregunta='como cocinar una empanada'
