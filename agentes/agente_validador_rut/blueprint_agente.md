# Blueprint — Agente Validador de RUT Chileno

**Nombre:** Agente Validador de RUT Chileno  
**Integrante:** Alex Bravo  
**Skill:** validación de RUT chileno, cálculo de dígito verificador, formateo de RUT  
**Tecnología:** Python, FastAPI, Uvicorn  
**Despliegue:** app propia en la nube (Heroku / Cloud Run / Render), URL pública HTTPS

## Qué hace
Valida si un RUT chileno es correcto usando el algoritmo oficial de módulo 11, calcula el dígito verificador a partir del cuerpo del RUT y formatea el RUT con puntos y guion.

## Qué no hace
- No consulta bases de datos del SII ni otros registros públicos.
- No verifica identidad de personas ni entrega datos personales.
- No responde temas que no sean RUT chilenos (rechazo amable).

## Endpoints
- `GET /.well-known/agent-card.json` — ficha pública
- `GET /salud` — público
- `POST /message/send` — protegido con `X-Api-Key`; cuerpo A2A `message.send`

## Variables de entorno
`AGENT_NAME`, `AGENT_API_KEY`, `URL_PUBLICA`, `DESCRIPCION`, `SKILL`, `NO_HACE`, `PORT`

## Comando de prueba directa (con su clave)
```bash
curl -X POST https://agente-validador-rut.tudominio.com/message/send \
  -H "X-Api-Key: <clave-agente>" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"valida 12.345.678-9"}]}}'
```

## Límite conocido
Solo valida el dígito verificador matemáticamente; no consulta registros oficiales.