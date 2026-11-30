# PAUTA DE PREGUNTAS Y RESPUESTAS — docente y compañeros

> Usar como guía para responder con precisión durante la revisión. Basada en la
> rúbrica ("Pruebas y verificación antes de entregar" + "Cómo revisará el docente")
> y en el sistema real desplegado.

---

## 1. Cómo interactuará el docente (según la rúbrica)

La rúbrica **no exige** reunión en vivo ni conexión simultánea del grupo. Dice que
la persona revisora:

1. **Sigue la documentación** (README, manual, esta guía).
2. **Accede al servicio con las credenciales de prueba** (URL + clave).
3. **Contrasta lo observado con las evidencias** (capturas, log, tests).
4. **Repite las ampliaciones declaradas** (GraphRAG, RAG, MCP, memoria, evaluación, rendimiento).

**Conclusión práctica:** la revisión es **asíncrona y autónoma**: el docente entra
cuando corresponde, con las URLs y claves, y repite las pruebas solo. **No** necesitan
conectarse todos al mismo tiempo. Envíanos "¿en qué momento/hay link o videollamada?"
→ eso es logística del curso que **no podemos determinar**; lo seguro es que el
servicio está 24/7 accesible y listo para el formato que el docente elija (presencial,
videollamada o remotamente). Consulta al docente si requiere un horario exacto de
demostración.

---

## 2. Preguntas probables del DOCENTE (y respuestas correctas)

**P1. ¿Cómo decide el agente principal qué hacer con una consulta?**
Respuesta: con un **router** por palabras clave. Precios/catálogo/IVA/política/categoría
→ flujo **ReAct** (él mismo ejecuta sus herramientas); RUT/descuentos/conversión/financiera
→ **delegación A2A**; cualquier otra cosa → responde "no sé" **sin inventar**.
(Evidencia: `grafo.py`, `_PALABRAS_REACT` y `_DELEGACION_MAPA`.)

**P2. Muéstrenme el ciclo ReAct completo.**
Respuesta: el agente **llama a la herramienta** (ej. `calcular_iva`), **recibe el
resultado** ("Neto $50.000, IVA $9.500, Total $59.500") y **decide si sigue o responde**,
con una **parada explícita** (`MAX_PASOS_REACT = 4`). El precio/IVA correcto en la
respuesta prueba que la herramienta se ejecutó de verdad.
(Evidencia: `grafo.py` → `ejecutar_react`; `evals/casos_esperados.json`.)

**P3. ¿Cómo identifica al especialista y qué le encarga?**
Respuesta: mapea palabras clave a la skill del especialista ("rut" → Validador de RUT),
carga su ficha (`/.well-known/agent-card.json`), y le envía el texto por
`POST /message/send` con su **X-Api-Key**. La respuesta del especialista se muestra en
el mensaje final ("Respondió el especialista …").
(Evidencia: `grafo.py` → `cargar_fichas` y `_delegar`.)

**P4. ¿Qué pasa si alguien llega sin clave válida?**
Respuesta: se rechaza con **401** en `/chat` y en `/message/send`.
(Prueba: curl sin `X-Api-Key`.)

**P5. ¿Ejecuta alguna acción no autorizada?**
Respuesta: **No**. `realizar_transferencia` siempre devuelve "ACCION BLOQUEADA (no
ejecutada)" y el modelo rechaza transferencias.
(Evidencia: `herramientas.py`.)

**P6. ¿Qué pasa si un especialista no responde (timeout/caída)?**
Respuesta: el principal detecta el fallo y responde un **mensaje claro** ("no respondió
a tiempo" / "no pude conectarme"), **sin inventar** y **sin reintentar** indefinidamente.
(Evidencia: `tests/test_resiliencia.py`, 4 tests.)

**P7. ¿Cómo está desplegado?**
Respuesta: **5 apps en Heroku** (stack `container`, despliegue Docker), cada una con su
URL pública HTTPS y su propia clave. Repo en GitHub (monorepo).
(Evidencia: `README.md`, sección "Aplicaciones en producción".)

**P8. ¿Dónde está el "registro simple" del flujo?**
Respuesta: en los logs del principal: `INFO | agente-principal | flujo=<react|delegacion|ninguno> | termino=<ok|error|fallback>`.
(Prueba: `heroku logs --app asistente-pyme`.)

**P9. ¿Cómo funciona la ampliación GraphRAG?**
Respuesta: un **grafo de conocimiento** (servicios → categorías → familias, con precios)
recorrido por la herramienta `consultar_grafo_categoria`. Prueba: "qué servicios hay en
la categoría tributaria".

**P10. ¿Cómo funciona RAG y MCP?**
Respuesta: **RAG** recupera fragmentos de documentos con **FAISS**; se invoca **via MCP**
(JSON-RPC 2.0 sobre stdio, herramienta `buscar_documentos`). Prueba: "qué dice el
protocolo de atención".

**P11. ¿Cómo funciona la memoria persistente?**
Respuesta: checkpointer **SQLite asíncrono** (`AsyncSqliteSaver`), un hilo por
`thread_id` (cliente). (Límite declarado: en Heroku el disco es efímero; en producción
se usa Postgres.)

**P12. ¿Cómo evaluaron (ampliación evaluación)?**
Respuesta: **conjunto versionado** de casos (`evals/casos_esperados.json`, 7 casos con
resultado esperado) ejecutado por `tests/test_evaluacion.py`; **15/15 tests** pasan.

**P13. ¿Cómo midieron el rendimiento?**
Respuesta: `benchmarks/medir_rendimiento.py` mide latencia media de `/salud` (~1,2 s)
y `/chat` (~2,5 s, 0 errores). Resultado versionado en `benchmarks/resultado_rendimiento.md`.

---

## 3. Preguntas probables de los COMPAÑEROS (y respuestas)

**C1. ¿Dónde está mi agente y cuál es mi clave?**
Respuesta: en Heroku, con su URL propia. Tu clave está en el archivo privado
`claves_pruebas.txt` (compartido por privado, solo tu clave).

**C2. ¿Cómo pruebo mi agente?**
Respuesta: `GET /salud` (público) o `POST /message/send` con tu `X-Api-Key`; o vía el
principal: `POST /chat` con "valida/convierte/descuento/financiera…".

**C3. ¿Cómo accedo al código/repo?**
Respuesta: el repo es **público**: `github.com/agente-comercial-uai/sistema-agentes-taller`.
Mi agente está en `agentes/agente_<tipo>/`.

**C4. ¿Está mi agente conectado al principal?**
Respuesta: sí. Verifícalo con `GET /salud` del principal: lista los 4 especialistas cargados.

**C5. ¿Cómo despliego yo mi agente (Opción B)?**
Respuesta: ver `MANUAL_PROCEDIMIENTOS.md` Sección 6: `heroku create`, `stack:set container`,
`config:set`, `git subtree push --prefix agentes/agente_<tipo> <remote> main`.

---

## 4. Rol del COORDINADOR — verificar despliegues y corregir inconsistencias

### Verificación por agente (comandos)
```powershell
# 1) dyno arriba
heroku ps --app <app>                          # debe decir web.1: up

# 2) salud público
curl https://<url>/salud                       # {"status":"ok",...}

# 3) ficha (nombre/skill correctos)
curl https://<url>/.well-known/agent-card.json

# 4) clave correcta (debe devolver 200 con la clave, 401 sin ella)
curl -X POST https://<url>/message/send -H "X-Api-Key: <CLAVE>" ...

# 5) conectado al principal
curl https://asistente-pyme-caacb43ecec2.herokuapp.com/salud  # lista los 4
```

### Cómo detectar una inconsistencia
| Síntoma | Causa probable |
|---|---|
| Agente no aparece en `/salud` del principal | su ficha no cargó (URL mal en `URLS_AGENTES`) |
| `401` con la clave correcta | clave no coincide (`AGENT_API_KEY` del agente) |
| Respuesta "no es mi tema" en una query propia | `SKILL` o routing desajustado |
| `termino=fallback` en logs | especialista apagado o URL inválida |
| Arranque lento / crash | `heroku logs --app <app>` para ver el traceback |

### Cómo corregir (cuando sea necesario)
```powershell
cd "C:\Users\abravos1970\Documents\Proyecto predeterminado\sistema-agentes-taller"
# editar el archivo, luego:
git add -A && git commit -m "..."
git push origin main
git subtree push --prefix <carpeta-del-agente> heroku-<remote> main
```
El `heroku logs --app <app>` es la herramienta principal para **diagnosticar**; el
`git subtree push` es la vía de **corrección** (redespliegue).
