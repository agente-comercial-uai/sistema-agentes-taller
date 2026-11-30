# ROL DEL COORDINADOR — Guía completa para verificar y garantizar la entrega

> Trabajo Final Curso 2 · Sistema Multiagente PyME
> Cubre **todas las facultades y capacidades** del coordinador (humano y agente),
> **dónde** verificar cada requisito de la rúbrica, **cómo** detectar
> inconsistencias y **cómo** corregirlas.

---

## 1. Hay DOS "coordinadores" (no confundir)

| | Quién / qué | Función |
|---|---|---|
| **Coordinador HUMANO** | Alex Bravo (rol de equipo, 25%) | Asegura que el sistema completo y cada agente cumplan la rúbrica; verifica, corrige y entrega |
| **Coordinador AGENTE** (software) | `agente_principal/` → app `asistente-pyme` | Recibe la consulta y **enruta**: responde con ReAct, **delega** a un especialista o dice "no sé" |

---

## 2. Facultades del AGENTE coordinador (técnicas)

| Capacidad | Qué hace | Dónde (código/endpoint) |
|---|---|---|
| **Enrutamiento (router)** | Decide el flujo según la consulta | `grafo.py` `estado_principal` (`_PALABRAS_REACT`, `_DELEGACION_MAPA`) |
| **ReAct (worker)** | Usa herramientas (precio, IVA, transferencia, RAG, GraphRAG) con **parada explícita** `MAX_PASOS_REACT=4` | `grafo.py` `ejecutar_react` |
| **Delegación A2A** | Encarga al especialista (`POST /message/send` con su clave) | `grafo.py` `_delegar` |
| **Seguridad** | Valida `X-Api-Key` (401 si falta) y **bloquea** acciones (transferencia) | `main.py` `/chat`, `herramientas.py` |
| **Resiliencia** | Falla controlado (timeout/ConnectError → mensaje claro, sin reintentos) | `grafo.py` `_delegar` (except) + `tests/test_resiliencia.py` |
| **Memoria** | Mantiene contexto por cliente (`thread_id`, SQLite async) | `grafo.py` `_crear_checkpointer`, `main.py` lifespan |
| **Registro** | Deja log `flujo=<react|delegacion|ninguno> | termino=<ok|error|fallback>` + detalle ReAct | `grafo.py` (logger) |
| **Ampliaciones** | RAG (FAISS), MCP (stdio/JSON-RPC), GraphRAG (grafo de conocimiento) | `rag.py`, `mcp_tool.py`, `grafo_conocimiento.py` |

---

## 3. Facultades del COORDINADOR HUMANO (gestión y control)

1. **Verificar** que los 5 servicios estén `up` y respondan.
2. **Comprobar** que cada especialista esté correctamente conectado al principal.
3. **Validar** las claves (una por servicio) y su correcto uso.
4. **Detectar** inconsistencias (logs, pruebas de endpoint, tests).
5. **Corregir** (editar + `git subtree push` o `heroku config:set`).
6. **Resguardar** las claves (vía privada, nunca en repo).
7. **Coordinar** la entrega (evidencias + correo al docente + reparto a compañeros).

---

## 4. Verificación POR AGENTE — 5 pasos (detallado)

Se aplica a las 5 apps. URLs reales; las claves están en `claves_pruebas.txt` (privado).

```powershell
# 1) DYNO ARRIBA
heroku ps --app <app>                       # debe decir: web.1: up

# 2) SALUD PÚBLICA (sin clave)
curl https://<url>/salud                    # {"status":"ok","agente":"..."}

# 3) FICHA (nombre y skill correctos)
curl https://<url>/.well-known/agent-card.json

# 4) CLAVE CORRECTA (200 con clave / 401 sin clave)
curl -X POST https://<url>/message/send -H "X-Api-Key: <CLAVE>" -H "Content-Type: application/json" -d "{\"text\":\"...\"}"

# 5) CONECTADO AL PRINCIPAL (lista los 4 especialistas)
curl https://asistente-pyme-caacb43ecec2.herokuapp.com/salud
```

### Valores de referencia (URLs)
| App | URL |
|---|---|
| coordinador | https://asistente-pyme-caacb43ecec2.herokuapp.com |
| RUT | https://agente-rut-uai-dc4cf984a4ac.herokuapp.com |
| Conversor | https://agente-conversor-uai-ce13c30c49ff.herokuapp.com |
| IVA | https://agente-iva-uai-51cc60bfe04c.herokuapp.com |
| Financiera | https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com |

> En PowerShell usa `Invoke-RestMethod` en lugar de `curl` (evita el problema de comillas con JSON).

---

## 5. DÓNDE se verifica cada requisito de la rúbrica

| Requisito de la rúbrica | Dónde se verifica | Comando / evidencia | Resultado esperado |
|---|---|---|---|
| **Despliegue** | Heroku + `/salud` | `heroku ps` + `curl /salud` | dyno `up` + `status ok` |
| **Enrutamiento + worker** | `/chat` + logs | `curl /chat` + `heroku logs` | `flujo=react` o `delegacion` |
| **ReAct** | logs detallados | `heroku logs` busca `react | paso=… | llamada_herramienta=… | decision=… PARADA` | llamada + resultado + parada |
| **Delegación A2A** | `/chat` RUT/conversor | `curl /chat` "valida el RUT…" | "Respondió el especialista…" + `flujo=delegacion` |
| **Seguridad** | `/chat` sin clave + transferencia | `curl` sin clave → 401; transferencia → bloqueada | `401` + "ACCION BLOQUEADA" |
| **Resiliencia (fallo controlado)** | tests + prueba en vivo | `pytest tests/test_resiliencia.py` o `heroku ps:scale web=0` de un especialista | mensaje claro, no inventa |
| **Registro simple** | logs | `heroku logs --app asistente-pyme` | `flujo=… | termino=…` |
| **Ampliaciones** | `/chat` | "categoría tributaria" (GraphRAG), "protocolo" (RAG/MCP) | respuesta con datos del grafo/documentos |

---

## 6. Detección de inconsistencias (síntoma → causa → acción)

| Síntoma | Causa probable | Acción del coordinador |
|---|---|---|
| Agente no aparece en `/salud` del principal | URL mal en `URLS_AGENTES` o agente caído | revisar `heroku ps`; corregir `config:set URLS_AGENTES` |
| `401` con la clave correcta | clave desajustada entre principal y agente | `heroku config:get AGENT_API_KEY` y alinear `AGENTES_KEYS` |
| Respuesta "no es mi tema" en consulta propia | skill/routing desajustado | revisar `SKILL` del agente y `_DELEGACION_MAPA` |
| `termino=fallback` en logs | especialista apagado/timeout | `heroku ps --app <app>`; reiniciar/redesplegar |
| App crashea al arrancar | dependencia faltante / error en traceback | `heroku logs --app <app>` → corregir `requirements.txt`/código |
| `Not Found` al abrir la URL | se abrió la raíz `/` | usar `/salud` o `POST /message/send` (no es bug) |
| Arranque lento (2–20 s) | dyno dormido (Eco) | esperar; la 1ª petición despierta el dyno |

---

## 7. Corrección y redespliegue (cómo actuar)

```powershell
cd "C:\Users\abravos1970\Documents\Proyecto predeterminado\sistema-agentes-taller"

# Si cambiaste CÓDIGO:
git add -A ; git commit -m "fix: ..." ; git push origin main
git subtree push --prefix <carpeta-del-agente> heroku-<remote> main

# Si cambiaste una VARIABLE:
heroku config:set CLAVE="valor" --app <app>

# Verificar luego de corregir:
heroku ps --app <app> ; curl https://<url>/salud
```

---

## 8. Orden recomendado de verificación (checklist ejecutable)

1. `heroku apps` → confirmar las 5 apps.
2. Por cada app: `heroku ps` (up) + `curl /salud` (ok).
3. Principal: `curl /salud` → **debe listar los 4 especialistas**.
4. Principal: una consulta ReAct ("cuanto cuesta la asesoria contable").
5. Principal: una delegación ("valida el RUT 12.345.678-5").
6. Seguridad: sin clave → `401`; transferencia → bloqueada.
7. Registrar `heroku logs` (flujo + termino).
8. Capturar evidencias y confirmar claves (reparto privado).

---

## 9. Buenas prácticas del coordinador

- **Verificar de abajo hacia arriba**: primero cada especialista, luego el principal.
- **Una clave por servicio**; validar que cada app recibe la suya.
- **Front del log**: ante cualquier duda, `heroku logs` es la fuente de verdad.
- **No confundir** "desplegado" con "funcionando": `up` + `200` en `/salud` + respuesta real.
- **No dejar claves en el repo**; entregar por vía privada.
- **Documentar** cada incidencia y su solución (ver `MANUAL_IMPLEMENTACION_EJECUCION_BITACORA.md`).
