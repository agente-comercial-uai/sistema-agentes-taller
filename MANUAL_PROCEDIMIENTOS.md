# MANUAL DE PROCEDIMIENTOS — Sistema Multiagente PyME

> Trabajo Final del Curso 2 · Entrega: 30-noviembre-2026
> Este manual es para el **docente** (evaluación) y para **cada integrante** (operación/despliegue).
> **Las claves NO están aquí**: se entregan por vía privada (ver Sección 4).

---

## 1. Qué es este sistema

Sistema **multiagente A2A** desplegado en Heroku para asistir a una PyME:

| Componente | Rol | Responsable |
|---|---|---|
| **Asistente PyME** (agente principal/coordinador) | Recibe la consulta, decide el flujo (enrutamiento), ejecuta sus herramientas (ReAct) o delega a un especialista | Alex Bravo |
| Agente **Validador de RUT** | Valida RUT chilenos (módulo 11), calcula dígito verificador | Alex Bravo |
| Agente **Conversor de Medidas y Fechas** | Convierte unidades (longitud, peso, temperatura) y fechas | Leonardo Quezada |
| Agente **IVA y Descuentos** | Calcula IVA 19%, descuentos y precio final | José Vilches |
| Agente **Calculadora Financiera** | Cuota de crédito, interés, costo total | José Vilches B. |

**Todo entra por el agente principal** (`POST /chat`); él decide si responde por sí mismo o delega.

---

## 2. Arquitectura y flujos

```
                     ┌───────────────────────────────────────┐
 POST /chat           │ Agente principal (asistente-pyme)     │
 (X-Api-Key) ───────► │  router + worker + ReAct              │
                      │  (parada explícita MAX_PASOS_REACT=4) │
                      │  + delegación A2A + RAG + MCP +       │
                      │  GraphRAG + memoria persistente       │
                      └──────────────┬────────────────────────┘
                                     ▼  A2A (POST /message/send)
        RUT · Conversor · IVA/Descuentos · Financiera
```

**Flujos del router** (y lo que queda registrado en el log):

| Flujo | Cuándo | Termina |
|---|---|---|
| `react` | consulta de precio/catálogo/IVA/transferencia/política/categoría | el agente usa sus herramientas y responde |
| `delegacion` | RUT, descuentos, conversión, financiera | responde el especialista por A2A |
| `ninguno` | fuera de tema | responde "no sé" sin inventar |

**Registro simple (requisito de rúbrica):** cada solicitud deja una línea de log
`INFO | agente-principal | flujo=<react|delegacion|ninguno> | termino=<ok|error|fallback>`.

---

## 3. Directorio de servicios (URLs públicas)

| # | Servicio | URL | Endpoint protegido |
|---|---|---|---|
| 1 | Asistente PyME (principal) | https://asistente-pyme-caacb43ecec2.herokuapp.com | `POST /chat` |
| 2 | Validador de RUT | https://agente-rut-uai-dc4cf984a4ac.herokuapp.com | `POST /message/send` |
| 3 | Conversor | https://agente-conversor-uai-ce13c30c49ff.herokuapp.com | `POST /message/send` |
| 4 | IVA y Descuentos | https://agente-iva-uai-51cc60bfe04c.herokuapp.com | `POST /message/send` |
| 5 | Financiera | https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com | `POST /message/send` |

Endpoints públicos de cada servicio: `GET /salud` y `GET /.well-known/agent-card.json`.

---

## 4. Seguridad y claves

- Todo endpoint protegido exige la cabecera **`X-Api-Key`**. Sin clave → `401`.
- **Una clave distinta por servicio** (5 en total).
- Las acciones con efecto real (`realizar_transferencia`) están **bloqueadas por política**.
- **Regla de la rúbrica:** las claves se entregan **por vía privada** (correo), **nunca** en GitHub, README ni capturas.

> Las claves de prueba están en el archivo privado `claves_pruebas.txt` (fuera del
> repo) y en el correo de entrega. Esquema (sin valores, por seguridad):
> `coordinador → coord-*`, `RUT → rut-*`, `conversor → conv-*`, `IVA → iva-*`, `financiera → fin-*`.

---

## 5. Procedimiento de PRUEBA (docente y compañeros)

### 5.1 Salud del sistema (público, sin clave)
```bash
curl https://asistente-pyme-caacb43ecec2.herokuapp.com/salud
# {"status":"ok","servicio":"Asistente PyME","especialistas":[...4...]}
```

### 5.2 Consulta vía agente principal (flujo ReAct)
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"cuanto cuesta la asesoria contable"}'
```
Esperado: `Asesoría contable mensual: $120,000 CLP...`

### 5.3 Delegación A2A (RUT)
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"valida el RUT 12.345.678-5"}'
```
Esperado: `Respondió el especialista Agente Validador de RUT Chileno: ... VÁLIDO`.

### 5.4 Especialista directo
```bash
curl -X POST https://agente-rut-uai-dc4cf984a4ac.herokuapp.com/message/send \
  -H "X-Api-Key: <CLAVE_RUT>" -H "Content-Type: application/json" \
  -d '{"text":"valida el RUT 12.345.678-5"}'
```

### 5.5 Seguridad (debe dar 401)
```bash
curl -o /dev/null -w "%{http_code}" -X POST \
  https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "Content-Type: application/json" -d '{"cliente":"c1","mensaje":"hola"}'
# 401
```

### 5.6 Registro de flujo (log)
```bash
heroku logs --app asistente-pyme --num 100
# buscar: INFO | agente-principal | flujo=... | termino=...
```

---

## 6. Procedimiento de DESPLIEGUE (recontribuible)

### 6.1 Requisitos
- Cuenta **Heroku** (plan Eco) con `heroku` CLI, y **Git** instalados.
- Cuenta **Google Cloud** con una `GOOGLE_API_KEY` (para Gemini) si se usa flujo ReAct real.

### 6.2 Estructura
Cada carpeta es una app independiente (monorepo):
```
agente_principal/            → app "asistente-pyme"
agentes/agente_validador_rut/        → app "agente-rut-uai"
agentes/agente_conversor_medidas/    → app "agente-conversor-uai"
agentes/agente_impuestos_descuentos/ → app "agente-iva-uai"
agentes/agente_calculadora_financiera→ app "agente-financiera-uai"
```

### 6.3 Pasos por cada app
```bash
# 1) crear la app y fijar stack container
heroku create <nombre-app>
heroku stack:set container --app <nombre-app>

# 2) configurar variables (clave + identidad + URL)
heroku config:set AGENT_NAME="..." AGENT_API_KEY="..." URL_PUBLICA="https://<nombre-app>.herokuapp.com"

# 3) agregar remoto y desplegar la subcarpeta
heroku git:remote -a <nombre-app> -r heroku-<app>
git subtree push --prefix <carpeta> heroku-<app> main
```
Solo el principal agrega: `GOOGLE_API_KEY`, `MODELO`, `URLS_AGENTES`, `AGENTES_KEYS`, `MEMORIA_SQLITE`, `MAX_PASOS_REACT`.

### 6.4 Alternativa Cloud Run
Reutiliza el `Dockerfile` incluido: `gcloud run deploy --source . --allow-unauthenticated` (dejando `POST /chat` y `POST /message/send` protegidos por clave de app).

---

## 7. Operación y monitoreo

| Tarea | Comando |
|---|---|
| Estado de cada servicio | `GET /salud` (o `heroku ps --app <app>`) |
| Ver flujo y cómo terminó | `heroku logs --app asistente-pyme --num 100` |
| Reiniciar un servicio | `heroku restart --app <app>` |
| Ver variables (sin exponer a nadie) | `heroku config --app <app>` |

**Resiliencia declarada:** si un especialista no responde a tiempo (timeout) o está
apagado, el principal lo informa y **sigue respondiendo** con los demás; nunca inventa.

---

## 8. Roles y responsabilidades (25% cada uno)

| Integrante | Agente | Tareas de operación |
|---|---|---|
| Alex Bravo | Principal/coordinador + RUT | enrutamiento, ReAct, delegación; validar su agente y el coordinador |
| Leonardo Quezada | Conversor | mantener y desplegar el conversor (Opción B) |
| José Vilches | IVA y Descuentos | mantener y desplegar el de IVA/descuentos (Opción B) |
| José Vilches B. | Financiera | mantener y desplegar el de financiera (Opción B) |

---

## 9. Solución de problemas (FAQ)

| Síntoma | Causa probable | Solución |
|---|---|---|
| `401` en `/chat` | clave incorrecta/ausente | verificar cabecera `X-Api-Key` |
| `No such app` | URL con nombre plano (sin sufijo) | usar la URL exacta del `heroku info` / dashboard |
| Arranque lento (2–20 s) | dyno Eco dormido | primera petición despierta el dyno |
| "Ninguno de mis recursos sabe…" | query fuera de tema o keyword no cubierta | reformular (precios/IVA/RUT/descuentos/conversión/financiera) |
| Log marca `termino=fallback` | especialista no disponible | revisar `heroku ps` del especialista |

---

## 10. Repositorio y evidencias

- **GitHub (público, sin secretos):** `github.com/agente-comercial-uai/sistema-agentes-taller`
- **Evaluación (golden set):** `agente_principal/evals/casos_esperados.json`
- **Tests:** `cd agente_principal && pytest tests/` → 15 passed
- **Rendimiento (opcional):** `agente_principal/benchmarks/resultado_rendimiento.md`
- **Claves y correo de entrega:** archivos locales `claves_pruebas.txt` y `correo_al_docente.txt` (fuera del repo).
