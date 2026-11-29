# Blueprint — Agente Calculadora de IVA y Descuentos

**Nombre:** Agente Calculadora de IVA y Descuentos  
**Integrante:** José Vilches  
**Skill:** cálculo de IVA (19%), descuentos por porcentaje, precios finales  
**Tecnología:** Python, FastAPI, Uvicorn  
**Despliegue:** app propia en la nube (Heroku / Cloud Run / Render), URL pública HTTPS

## Qué hace
Calcula el monto de IVA (tasa 19%), aplica descuentos porcentuales y determina precios finales usando fórmulas comerciales reales. Responde en español con cifras intactas.

## Qué no hace
- No emite boletas ni facturas reales.
- No gestiona contabilidad ni brinda asesoría tributaria personalizada.
- No responde temas que no sean cálculos de impuestos y descuentos (rechazo amable).

## Endpoints
- `GET /.well-known/agent-card.json` — ficha pública
- `GET /salud` — público
- `POST /message/send` — protegido con `X-Api-Key`; cuerpo A2A `message.send`

## Variables de entorno
`AGENT_NAME`, `AGENT_API_KEY`, `URL_PUBLICA`, `DESCRIPCION`, `SKILL`, `NO_HACE`, `PORT`

## Comando de prueba directa (con su clave)
```bash
curl -X POST https://agente-impuestos-descuentos.tudominio.com/message/send \
  -H "X-Api-Key: <clave-agente>" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"IVA de $50.000"}]}}'
```

## Límite conocido
Cálculos comerciales referenciales; no genera documentos tributarios válidos.