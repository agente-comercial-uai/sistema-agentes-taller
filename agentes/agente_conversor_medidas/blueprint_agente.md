# Blueprint — Agente Conversor de Medidas y Fechas

**Nombre:** Agente Conversor de Medidas y Fechas  
**Integrante:** (completar nombre)  
**Skill:** conversión de unidades (longitud, peso, temperatura) y cálculo de fechas  
**Tecnología:** Python, FastAPI, Uvicorn  
**Despliegue:** app propia en la nube (Heroku / Cloud Run / Render), URL pública HTTPS

## Qué hace
Convierte unidades con factores reales (1 pulgada = 2,54 cm, 1 libra = 0,45359237 kg, etc.) y calcula días entre fechas o el día de la semana usando el calendario real (`datetime`). No inventa datos.

## Qué no hace
- No es calculadora general ni financiera.
- Solo convierte unidades y fechas; rechaza amablemente todo lo demás.

## Endpoints
- `GET /.well-known/agent-card.json` — ficha pública
- `GET /salud` — público
- `POST /message/send` — protegido con `X-Api-Key`; cuerpo A2A `message.send`

## Variables de entorno
`AGENT_NAME`, `AGENT_API_KEY`, `URL_PUBLICA`, `DESCRIPCION`, `SKILL`, `NO_HACE`, `PORT`

## Comando de prueba directa (con su clave)
```bash
curl -X POST https://agente-conversor.tudominio.com/message/send \
  -H "X-Api-Key: <clave-agente>" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"convierte 100 pulgadas a centímetros"}]}}'
```

## Límite conocido
Unidades y fechas únicamente; no maneja divisas ni cálculos financieros.