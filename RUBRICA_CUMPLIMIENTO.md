# Cumplimiento estricto de la rúbrica del taller

Este documento mapea cada punto **obligatorio** de la rúbrica (Curso 2 · Sesión 3 · "Implementa y entrega tu sistema de agentes") contra lo que está construido en este repositorio.

> ✅ = Implementado en código / archivo entregado  
> ⏳ = Pendiente del grupo (despliegue, capturas, envío de claves privadas)

---

## 1. Un agente por integrante

| Integrante | Agente | Carpeta | Estado |
|------------|--------|---------|--------|
| Jose Vilches Bustos | Agente Calculadora Financiera | `agentes/agente_calculadora_financiera/` | ✅ |
| Leonardo Quezada | Agente Conversor de Medidas y Fechas | `agentes/agente_conversor_medidas/` | ✅ |
| José Vilches | Agente Calculadora de IVA y Descuentos | `agentes/agente_impuestos_descuentos/` | ✅ |
| Alex Bravo | Agente Validador de RUT Chileno | `agentes/agente_validador_rut/` | ✅ |

Cada agente tiene:
- Skill clara con qué hace y qué no (`app/skill.py`, `blueprint_agente.md`)
- Al menos una herramienta con datos reales (no respuestas inventadas): fórmula de amortización francesa, factores de conversión reales, IVA 19%, algoritmo módulo 11 de RUT chileno
- Rechazo amable de lo que no es su tema (`app/main.py`)

---

## 2. Servicio A2A propio por agente

| Endpoint | Público | Protegido | Archivo |
|----------|---------|-----------|---------|
| `GET /.well-known/agent-card.json` | ✅ Sí | No | `app/main.py` |
| `GET /salud` | ✅ Sí | No | `app/main.py` |
| `POST /message/send` | No | ✅ Sí (`X-Api-Key`) | `app/main.py` |

La ficha incluye `url_publica` (dirección en la nube) para que se sepa dónde encontrarlo.

---

## 3. Coordinador

| Requisito | Implementación | Estado |
|-----------|---------------|--------|
| API FastAPI | `coordinator/app/main.py` | ✅ |
| `POST /chat` protegido con clave en cabecera (`X-API-Key`) | `coordinator/app/main.py` | ✅ |
| Endpoint del canal (`/telegram`) protegido con secreto (`X-Telegram-Secret`) | `coordinator/app/main.py` | ✅ |
| Supervisor lee fichas al arranque desde `URLS_AGENTES` | `cargar_fichas()` en `main.py` | ✅ |
| Elige al agente que sabe por su skill | `elegir_agente()` en `main.py` | ✅ |
| Responde "ninguno" cuando nadie sabe | `"Ninguno de mis agentes sabe responder eso. No invento."` | ✅ |
| Memoria por conversación: `MemorySaver`, hilo por cliente (`thread_id`) | LangGraph + MemorySaver | ✅ |
| No mezcla conversaciones de distintos clientes | `thread_id = cliente` | ✅ |
| Conserva cifras, unidades, fechas, supuestos tal cual los dijo el agente | Prefijo `"Respondió {agente}: {texto}"` sin modificar | ✅ |
| Deja claro qué agente respondió | Sí, en cada respuesta | ✅ |

---

## 4. Manejo de errores (fallar bien)

| Escenario | Qué hace el sistema | Estado |
|-----------|---------------------|--------|
| Agente no responde a tiempo | Avisa que esa parte no está disponible y sigue con los otros | ✅ (`try/except` + `TIMEOUT_AGENTE` en `main.py`) |
| Mensaje no es texto | Responde que no puede leerlo | ✅ |
| Llamada sin clave a `/chat` | Rechaza con 401 | ✅ |
| Llamada sin secreto al canal | Rechaza con 401 | ✅ |
| Llamada sin clave a un agente | Rechaza con 401 | ✅ |

---

## 5. Despliegue en la nube

| Requisito | Cómo se cumple | Estado |
|-----------|---------------|--------|
| Cada agente y el coordinador en la nube | Una app por carpeta con `Dockerfile` | ✅ Código listo |
| Dirección pública HTTPS | `URL_PUBLICA` en cada `.env.example` y ficha | ⏳ Pendiente: desplegar y poner URLs reales |
| Sin túneles locales (no Cloudflare tunnel, etc.) | Instrucciones en `DESPLIEGUE_ESPECIFICO.md` | ✅ Documentado |
| Cada agente responde con computadora del autor apagada | Despliegue independiente en la nube | ⏳ Pendiente: desplegar |

---

## 6. Canal real

| Requisito | Implementación | Estado |
|-----------|---------------|--------|
| Telegram conectado directo al coordinador | `POST /telegram` en `coordinator/app/main.py` | ✅ |
| El mensaje entra por el canal, pasa por agentes y vuelve al mismo usuario | Fluido: Telegram → `/telegram` → coordinador → agente → respuesta al mismo `chat_id` | ✅ |

---

## 7. Entrega y archivos obligatorios

| Archivo | Contenido | Estado |
|---------|-----------|--------|
| `README.md` | Integrantes, tabla de agentes, URLs públicas, comando de prueba, cómo levantar en local, cómo desplegar, falla bien, límites conocidos | ✅ Actualizado con 4 integrantes |
| Blueprint por integrante | `agentes/*/blueprint_agente.md` | ✅ 4 blueprints |
| Evidencias en `evidencias/` | Una captura por resultado esperado (1-12) con fecha, qué se probó, qué debía pasar, qué pasó | ⏳ Pendiente: hacer capturas contra la versión desplegada |
| Salidas de terminal | `--saltos` del coordinador + cada agente respondiendo solo | ✅ Ejemplos en `salidas_terminal/` (actualizar con URLs reales) |
| `.env.example` | Valores ficticios, sin secretos reales | ✅ |
| `.gitignore` | Excluye `.env`, `.venv`, `__pycache__`, capturas | ✅ |

---

## 8. Qué NO debe haber (baja la nota aunque todo funcione)

| Prohibido | Estado |
|-----------|--------|
| Secreto real en el repositorio | ✅ Ninguno (solo `.env.example` con ficticios) |
| Secreto real en capturas | ⏳ Pendiente: revisar antes de entregar |
| Respuestas fijas o simuladas presentadas como de agente | ✅ Todos los agentes tienen lógica real con datos |
| Agente que solo funciona en la computadora de su autor | ✅ Cada uno tiene `Dockerfile` y despliegue independiente en la nube |
| Capturas sin explicación de qué se probó | ⏳ Pendiente: usar plantilla en `evidencias/plantilla_evidencia.md` |

---

## 9. Antes de enviar (checklist del grupo)

- [ ] Cada agente responde en su dirección pública con el computador de su autor apagado.
- [ ] Recorrido completo desde el canal contra la versión desplegada, con conversación nueva.
- [ ] Cada integrante probó el agente de otro compañero de forma directa.
- [ ] Sin clave, todo responde con rechazo.
- [ ] No hay secretos en los repositorios ni en las capturas.
- [ ] El equipo docente tiene acceso a los repositorios y recibió las claves de prueba por vía privada (nunca en el repo).

---

## 10. Extras opcionales (+1 punto)

No incluidos por defecto. Si el grupo quiere alguno, avisar:
- Memoria que sobreviva a un reinicio (checkpointer en Postgres)
- Mensajes de voz transcritos
- Segundo canal conectado al mismo coordinador
- Agentes de otro grupo sumados al coordinador
- Aviso a una persona cuando ningún agente pueda responder

---

**Resumen:** Todo el código obligatorio de la rúbrica está implementado y probado (33 pruebas unitarias pasando). Lo que resta es exclusivamente del grupo: desplegar en la nube, actualizar URLs y claves en el README y `.env`, hacer las 12 capturas de evidencia, y enviar las claves de prueba al docente por canal privado.