# Sistema de Agentes A2A — Taller Curso 2 · Sesión 3

Sistema de agentes desplegado en la nube: un **coordinador** al que se le escribe desde un canal real y **agentes de cada integrante** que se comunican por A2A. Cada agente y el coordinador viven en la nube con dirección pública HTTPS, protegidos con clave, y el equipo docente puede probar cada uno por separado.

## Integrantes (completar por grupo — REEMPLAZAR los valores entre corchetes)

| Integrante | Agente que hizo | Skill | URL pública de su ficha | Clave de prueba (privada) |
|------------|-----------------|-------|-------------------------|---------------------------|
| Jose Vilches Bustos | Agente Calculadora Financiera | créditos, cuotas, tasas de interés, amortización | https://[URL-AGENTE-1]/.well-known/agent-card.json | [CLAVE-AGENTE-1] — enviar por vía privada al docente |
| Leonardo Quezada | Agente Conversor de Medidas y Fechas | conversión de unidades, días entre fechas | https://[URL-AGENTE-2]/.well-known/agent-card.json | [CLAVE-AGENTE-2] — enviar por vía privada al docente |
| José Vilches | Agente Calculadora de IVA y Descuentos | cálculo de IVA (19%), descuentos por porcentaje, precios finales | https://[URL-AGENTE-3]/.well-known/agent-card.json | [CLAVE-AGENTE-3] — enviar por vía privada al docente |
| Alex Bravo | Agente Validador de RUT Chileno | validación de RUT chileno, cálculo de dígito verificador, formateo | https://[URL-AGENTE-4]/.well-known/agent-card.json | [CLAVE-AGENTE-4] — enviar por vía privada al docente |

## Tabla de agentes (REEMPLAZAR los valores entre corchetes)

| Nombre | Skill | Dueño | Dirección pública de la ficha | Comando de prueba directa |
|--------|-------|-------|-------------------------------|---------------------------|
| Agente Calculadora Financiera | créditos, cuotas, tasas de interés, amortización | Jose Vilches Bustos | https://[URL-AGENTE-1]/.well-known/agent-card.json | `curl -X POST https://[URL-AGENTE-1]/message/send -H "X-Api-Key: [CLAVE-AGENTE-1]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'` |
| Agente Conversor de Medidas y Fechas | conversión de unidades, días entre fechas, día de la semana | Leonardo Quezada | https://[URL-AGENTE-2]/.well-known/agent-card.json | `curl -X POST https://[URL-AGENTE-2]/message/send -H "X-Api-Key: [CLAVE-AGENTE-2]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"convierte 100 pulgadas a centímetros"}]}}'` |
| Agente Calculadora de IVA y Descuentos | cálculo de IVA (19%), descuentos por porcentaje, precios finales | José Vilches | https://[URL-AGENTE-3]/.well-known/agent-card.json | `curl -X POST https://[URL-AGENTE-3]/message/send -H "X-Api-Key: [CLAVE-AGENTE-3]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"IVA de $50.000"}]}}'` |
| Agente Validador de RUT Chileno | validación de RUT chileno, dígito verificador, formateo | Alex Bravo | https://[URL-AGENTE-4]/.well-known/agent-card.json | `curl -X POST https://[URL-AGENTE-4]/message/send -H "X-Api-Key: [CLAVE-AGENTE-4]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"valida 12.345.678-9"}]}}'` |

> Copiar esta fila por cada agente adicional del grupo.

## Coordinador y canal

- Coordinador: `POST /chat` (cabecera `X-API-Key`), dirección pública: https://coordinador.tudominio.com
- Canal de referencia: Telegram, webhook `POST /telegram` (cabecera `X-Telegram-Secret`), bot: `@nombre_del_bot_taller`
- Salud de cada servicio: `GET /salud` (público)
- Ficha de cada agente: `GET /.well-known/agent-card.json` (pública)

## Cómo levantar todo en local

1. Clonar el repositorio.
2. Copiar cada `.env.example` a `.env` y rellenar con credenciales propias de prueba (nunca subir `.env`).
   ```bash
   cp coordinator/.env.example coordinator/.env
   cp agentes/agente_calculadora_financiera/.env.example agentes/agente_calculadora_financiera/.env
   cp agentes/agente_conversor_medidas/.env.example agentes/agente_conversor_medidas/.env
   ```
3. Levantar cada agente (cada uno en su propio puerto):
   ```bash
   cd agentes/agente_calculadora_financiera && pip install -r requirements.txt && uvicorn app.main:app --host 0.0.0.0 --port 8001
   cd agentes/agente_conversor_medidas && pip install -r requirements.txt && uvicorn app.main:app --host 0.0.0.0 --port 8002
   ```
4. Levantar el coordinador (poner en `URLS_AGENTES` las URLs locales de los agentes y en `AGENTES_KEYS` sus claves):
   ```bash
   cd coordinator && pip install -r requirements.txt && uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
5. Probar directamente un agente:
   ```bash
   curl -X POST http://localhost:8001/message/send -H "X-Api-Key: <clave-agente>" -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'
   ```
6. Probar al coordinador:
   ```bash
   curl -X POST http://localhost:8000/chat -H "X-API-Key: <clave-coordinador>" -d '{"cliente":"cliente-1","mensaje":"hola"}'
   ```

## Cómo desplegar en la nube

Cada carpeta es una app independiente desplegable en **Heroku, Render, Google Cloud Run o similar**:

- Heroku: `heroku create`, `git push heroku main`, configurar variables de entorno (`AGENT_API_KEY`, `URL_PUBLICA`, etc.).
- Cloud Run: build de la imagen Docker (`Dockerfile` incluido) → Artifact Registry → `gcloud run deploy --allow-unauthenticated` solo para `/salud` y la ficha; `/message/send` queda protegido por clave de app.
- Requisito del taller: cada agente y el coordinador responden en HTTPS público sin túneles locales ni depender de una computadora encendida.

## Qué pasa cuando un agente falla (y límites conocidos)

- Si un agente no responde a tiempo, el coordinador avisa que esa parte no está disponible y sigue respondiendo con los otros agentes.
- Si llega un mensaje que no es texto, responde que no puede leerlo.
- Sin clave, todo rechaza (`/chat`, canal y cada agente).
- **Límite declarado:** la memoria vive en el servidor con `MemorySaver` (checkpointer en memoria) y un hilo por cliente (`thread_id`). Un reinicio del contenedor borra la memoria de las conversaciones; eso es un límite conocido y aceptado por la rúbrica. Para memoria persistente (extra +1 punto) se puede cambiar el checkpointer por Postgres.

## Blueprints de agentes (uno por integrante)

- `agentes/agente_calculadora_financiera/blueprint_agente.md` — Jose Vilches Bustos
- `agentes/agente_conversor_medidas/blueprint_agente.md` — Leonardo Quezada
- `agentes/agente_impuestos_descuentos/blueprint_agente.md` — José Vilches
- `agentes/agente_validador_rut/blueprint_agente.md` — Alex Bravo

## Evidencias

Ver `evidencias/README.md`: una captura por resultado esperado (1 a 12) con fecha, qué se probó, qué debía pasar y qué pasó. Nunca incluir secretos ni `.env` en las capturas.

## Seguridad

- `.env.example` solo con valores ficticios.
- Nunca: `.env`, `.venv`, tokens ni capturas donde se lean claves.
- Las claves de prueba de agentes y coordinador se entregan por vía privada al equipo docente, nunca en el repositorio.