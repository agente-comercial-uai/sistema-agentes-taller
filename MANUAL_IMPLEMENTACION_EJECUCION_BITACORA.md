# MANUAL DE IMPLEMENTACIÓN, EJECUCIÓN Y DESPLIEGUE — con Bitácora de Incidencias

> Trabajo Final Curso 2 · Sistema Multiagente PyME
> Documenta **cómo se implementó, ejecutó y desplegó** cada componente, y **qué
> inconsistencias aparecieron, cómo se identificaron y cómo se resolvieron**.
> Complementa a `MANUAL_PROCEDIMIENTOS.md` (operación) y `RUBRICA_PRUEBAS_GUIA.md` (pruebas).

---

## PARTE I — Implementación y despliegue por componente

| Componente | Implementación (qué hace) | Ejecución (endpoint) | Despliegue |
|---|---|---|---|
| **Agente principal / coordinador** (`agente_principal/`) | Router + worker + ReAct (parada `MAX_PASOS_REACT=4`) + delegación A2A + RAG (FAISS) + MCP (JSON-RPC stdio) + GraphRAG + memoria SQLite async | `POST /chat` (X-Api-Key), `GET /salud`, `GET /.well-known/agent-card.json`, `POST /telegram` | Heroku, stack `container`, app `asistente-pyme` |
| **Validador de RUT** (`agentes/agente_validador_rut/`) | Valida RUT chileno (módulo 11), DV, formato | `POST /message/send` (X-Api-Key) | app `agente-rut-uai` |
| **Conversor de Medidas y Fechas** (`agentes/agente_conversor_medidas/`) | Convierte unidades (longitud, peso, temperatura) y fechas | `POST /message/send` | app `agente-conversor-uai` |
| **IVA y Descuentos** (`agentes/agente_impuestos_descuentos/`) | IVA 19%, descuentos, precio final | `POST /message/send` | app `agente-iva-uai` |
| **Calculadora Financiera** (`agentes/agente_calculadora_financiera/`) | Cuota de crédito (amortización francesa), interés, costo total | `POST /message/send` | app `agente-financiera-uai` |

### Flujos del agente principal (registro en log)
- **ReAct**: precios, IVA, transferencia/pago, política, categoría → usa sus herramientas.
- **Delegación A2A**: RUT, descuentos, conversión, financiera → `POST /message/send` al especialista.
- **ninguno**: fuera de tema → "no sé" sin inventar.
- Log por solicitud: `flujo=<react|delegacion|ninguno> | termino=<ok|error|fallback>` (+ detalle `react | paso=N | llamada_herramienta=... | resultado_... | decision=...`).

---

## PARTE II — Procedimiento de despliegue (reproducible)

**Requisitos:** Heroku (plan de pago, `heroku` CLI), Git, `GOOGLE_API_KEY` de Gemini.

**Por cada app (patrón monorepo):**
```bash
heroku create <nombre-app>
heroku stack:set container --app <nombre-app>
heroku config:set AGENT_NAME="..." AGENT_API_KEY="..." URL_PUBLICA="https://<app>.herokuapp.com"
heroku git:remote -a <nombre-app> -r heroku-<x>
git subtree push --prefix <carpeta> heroku-<x> main
```
El principal además: `GOOGLE_API_KEY`, `MODELO`, `MAX_PASOS_REACT`, `TIMEOUT_AGENTE`, `MEMORIA_SQLITE`, `URLS_AGENTES`, `AGENTES_KEYS`.

**Verificación:** `heroku ps --app <app>` (dyno `up`), `GET /salud` (200), `POST /message/send` con clave (200), sin clave (401). El principal: `GET /salud` lista los 4 especialistas.

---

## PARTE III — Bitácora de incidencias (detectar → resolver)

> Metodología de detección: **logs** (`heroku logs --app ...`), **pytest local**,
> **pruebas de endpoint** y **comparación con el resultado esperado**.

| # | Inconsistencia presentada | Cómo se identificó | Cómo se resolvió |
|---|---|---|---|
| 1 | App desplegada pero no respondía en Heroku | El `Dockerfile` fijaba `--port 8000`; Heroku asigna `$PORT` | `CMD` cambiado a `--port ${PORT:-8000}` |
| 2 | Crash al iniciar: `ModuleNotFoundError: No module named 'langgraph.checkpoint.sqlite'` | `heroku logs` mostró el traceback | Agregué a `requirements.txt`: `langgraph-checkpoint-sqlite`, `faiss-cpu`, `numpy`, `aiosqlite` |
| 3 | `/chat` devolvía **500**: `NotImplementedError: The SqliteSaver does not support async methods` | Logs: el endpoint usa `ainvoke` (async) y el saver era sync | Migré a `AsyncSqliteSaver` (context manager async) en el `lifespan` |
| 4 | `/salud` mostraba `"especialistas": []` aunque las fichas sí cargaban | Comparé log de arranque (4 fichas 200) vs respuesta de `/salud` (vacío) | `cargar_fichas` reasignaba `AGENT_CARDS={}` (objeto nuevo); cambié a `AGENT_CARDS.clear()` (mismo objeto importado) |
| 5 | Delegación no resolvía "RUT" ni términos con acentos | Prueba local del matching devolvía vacío | Valor `"RUT"` (mayúscula) y `"conversión"` (acento) no coincidían; agregué `_normalizar` (minúsculas + sin acentos) y más palabras clave |
| 6 | Agente RUT daba **500**: `KeyError: 'dv_ingresado'` | Logs del especialista (traceback en `skill.py`) | `re.findall` con grupo de captura devolvía `''` → cambié a grupo **no capturador** `(?:...)` + `.get()` defensivo + claves faltantes en las salidas tempranas |
| 7 | RUT válido daba DV incorrecto (ej. `12.345.678-5` salía INVÁLIDO) | Prueba con casos canónicos | `_digito_verificador` recortaba el último dígito **dos veces**; corregí para operar sobre todos los dígitos del cuerpo |
| 8 | `{"detail":"Not Found"}` al abrir la URL del agente | Revisión de endpoints | **No es bug**: no hay ruta en `/` (raíz). Se usa `/salud` o `POST /message/send` |
| 9 | URLs con sufijo aleatorio (ej. `agente-rut-uai-dc4cf984a4ac.herokuapp.com`) | `heroku info` mostró la URL real asignada | Actualicé `URL_PUBLICA` (cada app) y `URLS_AGENTES` (principal) con las URLs reales |
| 10 | JSON malformado al probar con `curl` en PowerShell (`JSONDecodeError`) | El servidor respondía 500 por cuerpo inválido | Usar `Invoke-RestMethod` en PowerShell (o `curl` desde `cmd`), no `curl` en PS con comillas |
| 11 | Acentos corruptos (mojibake) al capturar evidencia | `Invoke-RestMethod` de PS 5.1 decodifica mal UTF-8 | Generé la evidencia con **Python + httpx** y fijé `[Console]::OutputEncoding=UTF8` para los logs |

### Cómo se cierra una incidencia (control de calidad)
1. **Detectar** con logs / tests / prueba de endpoint.
2. **Reproducir** en local (pytest) cuando aplica.
3. **Corregir** el código o la configuración.
4. **Redesplegar** (`git subtree push` si es código; `config:set` si es variable).
5. **Verificar** con la prueba real y dejar evidencia (`evidencias/evidencia_pruebas.md`).

---

## PARTE IV — Cómo demostrar la ejecución (compañeros / docente)

**Opción A — Script guiado** (compartir pantalla, avanza con ENTER):
```powershell
cd "C:\Users\abravos1970\Documents\Proyecto predeterminado"
powershell -ExecutionPolicy Bypass -File .\DEMO_companeros.ps1
```
Recorre: (1) salud de los 5 · (2-3) ReAct precio/IVA · (4-5) delegación RUT/conversor · (6) seguridad bloqueo · (7) 401 sin clave · (8) log de flujo.

**Opción B — Manual (navegador + PowerShell):**
```powershell
# Coordinador (prueba integral: ReAct + delegación)
Invoke-RestMethod -Uri "https://asistente-pyme-caacb43ecec2.herokuapp.com/chat" -Method Post -Headers @{ "X-Api-Key"="coord-uai-2026-prueba" } -ContentType "application/json" -Body (@{ cliente="c1"; mensaje="valida el RUT 12.345.678-5" } | ConvertTo-Json)
```
- Navegador (solo ver vivo): `https://<servicio>.herokuapp.com/salud`
- Registro de flujo: `heroku logs --app asistente-pyme --num 50`

---

## PARTE V — Verificación final (estado de la entrega)

| Ítem | Estado |
|---|---|
| 5 apps en Heroku (`up`) + claves | ✅ |
| Coordinador conecta a los 4 especialistas | ✅ (`/salud` lista los 4) |
| ReAct / Delegación / Seguridad / Resiliencia | ✅ verificados en vivo |
| RAG + MCP + GraphRAG + Memoria + Evaluación | ✅ |
| Tests locales | ✅ 15/15 |
| Evidencia E1–E9 | ✅ `evidencias/evidencia_pruebas.md` |
| Repositorio GitHub (sin secretos) | ✅ |

> Las claves de prueba **no** están en este documento ni en el repo: se entregan por
> vía privada (`claves_pruebas.txt` / correo al docente).
