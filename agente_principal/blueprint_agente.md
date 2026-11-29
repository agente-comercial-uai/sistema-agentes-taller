## Blueprint · Agente Asistente PyME (Agente Principal)

| Qué definir | Mi agente |
|---|---|
| Rol y alcance | Hace: enruta solicitudes, responde precios/catálogo/IVA con sus propias herramientas (trabajo), y delega a especialistas (RUT, descuentos, conversión, financiera). No hace: transferencias, aprobar créditos, modificar datos, ni acciones no autorizadas. |
| Herramientas | `consultar_precio_servicio(servicio)`, `calcular_iva(monto)` — datos reales del catálogo de la PyME y IVA 19%. |
| Autonomía | Decide solo: qué flujo usar, qué herramienta llamar y si continuar o responder. Nunca sin una persona: transferir dinero, aprobar créditos, ejecutar acciones con efectos reales. |
| Cuándo pide ayuda | Pregunta si falta: el servicio/monto a calcular. Deriva a especialista cuando: la consulta es de RUT, descuentos, conversión de medidas o financiera. |
| Dónde se ejecuta | `POST /chat` (FastAPI, protegido con X-API-Key). Grafo: `app/main.py` → `app/grafo.py`. |
| Ciclo ReAct | Máx. `MAX_PASOS_REACT` (4) llamadas a herramienta; si el modelo responde sin `tool_calls`, el ciclo termina (condición de parada explícita). |
| Delegación A2A | A los especialistas vía `POST /message/send` con su `X-Api-Key`, usando la ficha cargada de `URLS_AGENTES`. |
| Memoria | `MemorySaver` con `thread_id` por cliente. Se pierde al reiniciar (límite declarado). |
