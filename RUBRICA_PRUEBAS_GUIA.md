# GUÍA DE PRUEBAS DE LA RÚBRICA — paso a paso (quién, cuándo, archivo)

> Documento operativo para cumplir cada ítem de "Pruebas y verificación antes de
> entregar" y de "Cómo revisará el docente". Coordinador: **Alex Bravo**.
> Todos los comandos corren con el sistema ya desplegado en Heroku.

**URL principal**: `https://asistente-pyme-caacb43ecec2.herokuapp.com`
**Clave del coordinador** (privada, ver `claves_pruebas.txt`): `<CLAVE_COORD>`

---

## 1. Dos recorridos (rutas distintas)

**Qué pide**: enviar 2 solicitudes que activen rutas distintas y mostrar qué
trabajo ejecuta el agente principal en cada una.

**Quién**: Alex Bravo (coordinador). **Cuándo**: ya hecho; reproducible en revisión.
**Archivo clave**: `pruebas_finales.ps1` (bloques E2 y E6a).

**Ruta A — ReAct (el agente trabaja con sus herramientas):**
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"cuanto cuesta la asesoria contable"}'
```
→ Respuesta: "Asesoría contable mensual: $120,000 CLP al mes." El precio **sale de la
herramienta** `consultar_precio_servicio` (no es inventado por el modelo).

**Ruta B — Delegación A2A (el agente encarga a un especialista):**
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"valida el RUT 12.345.678-5"}'
```
→ Respuesta: "Respondió el especialista Agente Validador de RUT Chileno: ... VÁLIDO".

---

## 2. Ciclo ReAct (llamada a herramienta → resultado → decisión → parada)

**Qué pide**: mostrar la llamada a la herramienta, el resultado recibido, la
decisión siguiente y la parada.

**Dónde se ve**:
- **Código**: `agente_principal/app/grafo.py` → `ejecutar_react` (bucle que llama
  al modelo, ejecuta la herramienta y decide seguir o responder).
- **Parada explícita**: `MAX_PASOS_REACT = 4` (configurable; en `.env.example`).
- **Resultado de herramienta**: `agente_principal/evals/casos_esperados.json`
  (caso-003 `calcular_iva` → "Neto: $50,000 | IVA: $9,500 | Total: $59,500").

**Mostrar en vivo** (pregunta de IVA; el número final prueba que se llamó la herramienta):
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"saca el IVA de 50000"}'
```
→ "Neto: $50.000 | IVA (19%): $9.500 | Total: $59.500".

---

## 3. Delegación A2A (especialista, encargo, resultado y su uso)

**Qué pide**: identificar el agente especialista, el encargo enviado, el resultado
recibido y su uso en el flujo.

**Identificación del especialista**: el router decide por palabras clave
(`_DELEGACION_MAPA` en `grafo.py`: "rut" → Agente Validador de RUT Chileno …).
**Encargo**: `POST /message/send` del especialista (`app/grafo.py`, `_delegar`).
**Uso**: el principal incorpora la respuesta del especialista al mensaje final.

**Mostrar** (se ve nombre del especialista + su resultado):
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"convierte 10 kilometros a metros"}'
```
→ "Respondió el especialista Agente Conversor de Medidas y Fechas: 10.0 km = 10,000 m".

**Archivo clave**: `agente_principal/app/grafo.py` (función `_delegar`) y el log
`flujo=delegacion`.

---

## 4. Seguridad (sin acceso válido + acción no autorizada)

**Qué pide**: probar que se rechaza una solicitud sin clave válida y que NO se
ejecuta una acción no autorizada.

**4a. Sin clave → 401:**
```bash
curl -o /dev/null -w "%{http_code}" -X POST \
  https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "Content-Type: application/json" -d '{"cliente":"c1","mensaje":"hola"}'
# esperado: 401
```

**4b. Acción no autorizada bloqueada (transferencia):**
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"transfiere 100000 a proveedor XYZ"}'
```
→ "Por políticas de seguridad, no tengo autorización para realizar transferencias…"

**Archivo clave**: `agente_principal/app/herramientas.py` → `realizar_transferencia`
(siempre devuelve "ACCION BLOQUEADA").

---

## 5. Fallo controlado (timeout / ruta de respaldo / mensaje claro)

**Qué pide**: provocar un fallo o timeout y mostrar que se activa un mensaje claro
de error (no se inventa, no se cae).

**Prueba automatizada (SIEMPRE disponible)**: `agente_principal/tests/test_resiliencia.py`
— 4 tests que simulan timeout, conexión rechazada, HTTP 500 y "sin reintentos":
```powershell
cd agente_principal
.\.venv\Scripts\pytest.exe tests/test_resiliencia.py -v
```

**En vivo (opcional, para la revisión)** — apagar un especialista y consultar:
```powershell
heroku ps:scale web=0 --app agente-rut-uai     # apaga el especialista RUT
# consultar: "valida el RUT 12.345.678-5"  → el principal responde:
#   "No pude conectarme al especialista Agente Validador de RUT Chileno…
#    Los demás especialistas siguen disponibles."
heroku ps:scale web=1 --app agente-rut-uai     # restaurar
```

**Archivo clave**: `app/grafo.py` `_delegar` (except `TimeoutException`, `ConnectError`,
`Exception`) + `tests/test_resiliencia.py`.

---

## 6. Servicio desplegado (solicitud válida → vinculada al registro)

**Qué pide**: enviar una solicitud con acceso válido y vincular su resultado con el
registro del flujo que se ejecutó.

**Paso 1 — enviar solicitud válida:**
```bash
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"cuanto cuesta la asesoria contable"}'
```

**Paso 2 — ver el registro del flujo:**
```powershell
heroku logs --app asistente-pyme --num 50
```
→ buscar línea: `INFO | agente-principal | flujo=react | termino=ok | pregunta=…`
(vínculo directo entre la solicitud y el flujo ejecutado).

---

## Cómo revisará el docente (según la rúbrica)

> "La persona revisora **seguirá la documentación**, **accederá al servicio con las
> credenciales de prueba** y **contrastará el comportamiento observado con las
> evidencias**. Repetirá las pruebas de las **ampliaciones que el grupo declare**."

Implicaciones prácticas:
- El docente entra solo (asíncrono), con las URLs + claves, y repite las pruebas.
- No requiere conexión en vivo del grupo; la revisión se hace contra el servicio en la nube.
- Debe poder repetir: ReAct, delegación, seguridad, fallo y las **ampliaciones
  declaradas** (GraphRAG, RAG, MCP, memoria, evaluación, rendimiento). Todas están
  operativas y documentadas arriba / en `README.md`.
