# Blueprint — Agente Calculadora Financiera

**Nombre:** Agente Calculadora Financiera  
**Integrante:** (completar nombre)  
**Skill:** créditos, cuotas, tasas de interés, amortización, costo total de crédito  
**Tecnología:** Python, FastAPI, Uvicorn  
**Despliegue:** app propia en la nube (Heroku / Cloud Run / Render), URL pública HTTPS

## Qué hace
Calcula la cuota mensual, el costo total y el interés total de un crédito usando la fórmula de amortización francesa real (datos reales, no respuestas inventadas). Responde en español con cifras, tasas y plazos tal como se calculan.

## Qué no hace
- No brinda asesoría financiera personalizada.
- No aprueba créditos ni maneja cuentas bancarias reales.
- No responde temas que no sean cálculos financieros (rechazo amable).

## Endpoints
- `GET /.well-known/agent-card.json` — ficha pública (qué hace / qué no + URL pública)
- `GET /salud` — público
- `POST /message/send` — protegido con `X-Api-Key`; cuerpo A2A `message.send`

## Variables de entorno
`AGENT_NAME`, `AGENT_API_KEY`, `URL_PUBLICA`, `DESCRIPCION`, `SKILL`, `NO_HACE`, `PORT`

## Comando de prueba directa (con su clave)
```bash
curl -X POST https://agente-calculadora.tudominio.com/message/send \
  -H "X-Api-Key: <clave-agente>" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'
```

## Límite conocido
Solo responde cálculos financieros básicos; sin seguros, impuestos ni asesoría.