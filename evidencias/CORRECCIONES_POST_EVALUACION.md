# CORRECCIONES POST-EVALUACIÓN (observaciones académicas)

Responde a las tres observaciones de la evaluación del Trabajo Final:

1. **MCP**: "se ve la llamada a la herramienta, pero no el inicio de la sesión".
2. **Memoria**: "faltó mostrar que, después de reiniciar el servicio, el agente retoma una conversación y usa un dato del turno anterior".
3. **Falla del especialista**: "la evidencia quedó cortada; incluyan la respuesta completa que recibió el usuario y el registro de esa misma consulta".

---

## 1) MCP con inicio de sesión (handshake)

### Cambio
`agente_principal/app/mcp_tool.py` ahora abre una **sesión MCP completa**:

```
1) initialize                 -> {protocolVersion, capabilities, serverInfo}
2) notifications/initialized  -> el cliente confirma la sesión
3) tools/call                 -> invocación de buscar_documentos
```

El servidor MCP local (`_SERVER_PY`) responde `initialize`, `notifications/initialized`, `tools/list` y `tools/call`.
El inicio de sesión queda registrado en el log.

### Prueba automatizada
`agente_principal/tests/test_mcp.py` (2 tests): `initialize` + `tools/list` y registro en log.
```
18 passed  (suite completa)
```

### Log real del servicio desplegado (Heroku)
Consulta: `que dice el protocolo de atencion` (activa MCP).
```
react | paso=1 | llamada_herramienta=buscar_documentos_via_mcp | args={'pregunta': 'protocolo de atencion'}
mcp | sesion | initialize_ok | protocolo=2024-11-05 | servidor=servidor-mcp-pyme | capabilities={'tools': {}}
mcp | sesion | notifications/initialized enviado
mcp | tools/call | herramienta=buscar_documentos | id=2
```

---

## 2) Memoria: retomar la conversación tras reiniciar el servicio

### Causa raíz encontrada
El checkpointer (SQLite) guardaba los turnos, pero `ejecutar_react` **no incluía el historial**
(`state["messages"]`): armaba el prompt solo con el mensaje actual. Por eso el modelo no veía el turno anterior.

### Corrección
`agente_principal/app/grafo.py` → `ejecutar_react` usa el historial completo del hilo:
```python
mensajes = [SystemMessage(content=_SYSTEM_PROMPT)] + list(state["messages"])
```

### Demostración con reinicio REAL (local)
Script reproducible: `agente_principal/benchmarks/demo_memoria_reinicio.py`
(levanta uvicorn, envía turno 1, **mata el proceso**, levanta uvicorn de nuevo, envía turno 2 del mismo cliente).

Salida:
```
PREGUNTA 1: cuanto cuesta la asesoria contable
RESPUESTA 1: El servicio de asesoría contable tiene un costo mensual de $120,000 CLP...
[proceso 1 detenido -> reinicio]
PREGUNTA 2: saca el IVA de ese monto
RESPUESTA 2: El IVA (19%) correspondiente al monto neto de $120,000 es $22,800. Por lo tanto, el total con IVA incluido asciende a $142,800.
```
La respuesta 2 **usa el dato del turno 1** ($120.000) tras el reinicio del proceso.

> Nota técnica: en Heroku el disco del dyno es efímero; para persistencia entre reinicios en
> la nube se requiere Postgres (el `SqliteSaver` es para almacenamiento persistente local).

---

## 3) Fallo controlado: respuesta completa + registro de la misma consulta

### Procedimiento
1. `heroku ps:scale web=0 --app agente-rut-uai` (apaga el especialista RUT).
2. Consulta al principal: `POST /chat` con `{"cliente":"c-falla","mensaje":"valida el RUT 12.345.678-5"}`.
3. `heroku logs --app asistente-pyme` (mismo consulta).
4. `heroku ps:scale web=1 --app agente-rut-uai` (restaura).

### Respuesta COMPLETA recibida por el usuario (HTTP 200 del principal)
```json
{
  "respuesta": "Respondió el especialista Agente Validador de RUT Chileno: El especialista Agente Validador de RUT Chileno devolvió un error (HTTP 503).",
  "origen": "Asistente PyME"
}
```

### Registro de esa misma consulta
```
2026-12-17 03:51:21,442 | WARNING | agente-principal | flujo=delegacion | termino=fallback | agente=Agente Validador de RUT Chileno
```

### Verificación posterior
Al restaurar el especialista (`web=1`), `/salud` → `{"status":"ok","agente":"Agente Validador de RUT Chileno"}`
y la misma consulta vuelve a responder `VÁLIDO`.

---

## Commit(s) asociados
- `5b97ca4` — handshake MCP + historial ReAct + test MCP.
- `0ad2291` — log de fallback incluye error HTTP (ej. 503) como `termino=fallback`.
- `2d209ad` (Heroku) — despliegue final del agente principal con estas correcciones.
