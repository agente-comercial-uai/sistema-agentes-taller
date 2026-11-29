# Manual para el equipo — Opción B (cada integrante despliega su agente)

Guía paso a paso para compartir, conectar y desplegar el sistema multiagente
de forma que cada integrante publique su agente y el docente pueda probarlo.

---

## 1. Lo que tiene que hacer CADA INTEGRANTE

### Paso 1 — Copiar tu agente
Toma tu carpeta de `agentes/` (ej. `agentes/agente_validador_rut/`).
Contiene: `app/main.py`, `app/skill.py`, `Dockerfile`, `requirements.txt`,
`.env.example`, `blueprint_agente.md`.

### Paso 2 — Crear tu app en Heroku
```bash
cd agentes/agente_validador_rut
heroku create agente-validador-rut    # nombre único por agente
git init && git add . && git commit -m "mi agente"
heroku git:remote -a agente-validador-rut
git push heroku main
```

### Paso 3 — Configurar las variables (son TU responsabilidad)
```bash
heroku config:set AGENT_NAME="Agente Validador de RUT Chileno"
heroku config:set AGENT_API_KEY="TU_CLAVE_PRIVADA"
heroku config:set URL_PUBLICA="https://agente-validador-rut.herokuapp.com"
```

### Paso 4 — Verificar que funciona
```bash
# ficha pública (sin clave)
curl https://agente-validador-rut.herokuapp.com/.well-known/agent-card.json
# salud (sin clave)
curl https://agente-validador-rut.herokuapp.com/salud
# mensaje (solo con TU clave)
curl -X POST https://agente-validador-rut.herokuapp.com/message/send \
  -H "X-Api-Key: TU_CLAVE_PRIVADA" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"valida 12.345.678-9"}]}}'
```

---

## 2. Lo que hace EL COORDINADOR (1 persona)

Cuando TODOS los integrantes tengan su URL pública y su clave, el coordinador
se configura así:

```bash
heroku config:set \
  COORDINATOR_API_KEY="clave-del-coordinador" \
  URLS_AGENTES="https://agente-rut.herokuapp.com,https://agente-conversor.herokuapp.com,https://agente-iva.herokuapp.com,https://agente-financiera.herokuapp.com" \
  AGENTES_KEYS='{"Agente Validador de RUT Chileno":"clave-a","Agente Conversor":"clave-b","Agente IVA":"clave-c","Agente Financiera":"clave-d"}'
```

**Regla de oro:** la clave de cada agente (`AGENT_API_KEY` en su app) debe ser
**idéntica** a la que ponga el coordinador en `AGENTES_KEYS`. Si no coinciden,
el coordinador recibe 401 al llamar a ese agente.

---

## 3. Cómo se conecta (mecanismo)

1. El coordinador, al arrancar, lee la ficha de cada agente en `URLS_AGENTES`.
2. Con cada mensaje, elige al agente cuya `skill` coincide.
3. Lo llama por `POST /message/send` con su `X-Api-Key`.
4. Inserta la respuesta tal cual (conserva cifras/unidades) y responde al usuario.

---

## 4. Tabla de entrega para el docente (completar con URLs reales)

| Integrante | Agente | URL ficha | URL salud | Clave (privada) |
|---|---|---|---|---|
| Alex Bravo | Validador RUT | https://... | https://... | enviar por privado |
| Leonardo | Conversor | https://... | https://... | enviar por privado |
| José | IVA/Descuentos | https://... | https://... | enviar por privado |
| José V.B. | Financiera | https://... | https://... | enviar por privado |

**Canales de prueba del docente:**
- Por cada agente (directo): `POST /message/send` con su clave.
- Por el coordinador: `POST /chat` con la clave del coordinador.
- Por canal (Telegram): bot configurado en `TELEGRAM_BOT_TOKEN` + `TELEGRAM_SECRET`.

---

## 5. Seguridad — lo que NUNCA se sube

- `.env` (secrets reales) → solo `.env.example` con valores ficticios.
- Claves en capturas, README o commits.
- Las claves de prueba reales se envían al docente por **vía privada** (correo/mensaje).
