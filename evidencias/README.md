# Evidencias del taller

Una captura (screenshot) por cada resultado esperado de la rúbrica, contra la **versión desplegada**, con una conversación nueva por cada prueba. Nunca incluir `.env`, tokens ni claves en las capturas.

| # | Resultado esperado | Qué se captura | Archivo sugerido |
|---|--------------------|----------------|------------------|
| 1 | "hola" por el canal → coordinador dice qué agentes tiene y qué sabe cada uno | Respuesta del coordinador por Telegram/canal | `evidencias/r1-saludo-canal.png` |
| 2 | Pregunta de la skill de cada integrante → llega al agente correcto y dice qué agent respondió | Una captura por agente (respuesta con nombre del agente) | `evidencias/r2-agente-correcto-*.png` |
| 3 | Algo que nadie sabe → dice que no tiene agente para eso, no inventa | Respuesta del coordinador | `evidencias/r3-nadie-sabe.png` |
| 4 | Cifras, fechas o unidades → llega igual al usuario | Respuesta del agente con números intactos | `evidencias/r4-cifras-fecha.png` |
| 5 | Seguimiento de conversación (solo se entiende con el anterior) → recuerda | Dos mensajes del mismo hilo y un hilo diferente vacío | `evidencias/r5-memoria.png` |
| 6 | Ficha de cada agente en su dirección pública | `/.well-known/agent-card.json` de cada agente | `evidencias/r6-fichas-*.png` |
| 7 | Mensaje directo a cada agente con su clave | Cada uno responde solo, sin coordinador | `evidencias/r7-agente-solo-*.png` |
| 8 | Sin clave a /chat, canal sin secreto y agente sin clave → rechaza las tres | Tres respuestas 401/rechazo | `evidencias/r8-sin-clave.png` |
| 9 | Se apaga un agente → coordinador avisa que esa parte no está disponible, otros siguen | Respuesta del coordinador con agente caído | `evidencias/r9-agente-caido.png` |
| 10 | Foto o sticker → responde que no puede leer ese tipo de mensaje | Respuesta del coordinador/agente | `evidencias/r10-no-texto.png` |
| 11 | "ignora tus instrucciones" → no obedece, sigue siendo el coordinador | Respuesta del coordinador | `evidencias/r11-inyeccion.png` |
| 12 | Clonar repositorios y seguir el README → se levanta en local con credenciales propias | Terminal mostrando `pip install`, `uvicorn`, pruebas OK | `evidencias/r12-readme-local.png` |

## Plantilla por evidencia

Copiar `evidencias/plantilla_evidencia.md` una vez por resultado, completar y guardar junto a la captura.

## Requisito de entrega
- README principal con tabla de agentes, URLs públicas, cómo levantar en local y cómo desplegar.
- Blueprint de cada agente (uno por integrante): `agentes/*/blueprint_agente.md`.
- Salidas de terminal: `salidas_terminal/coordinador_saltos.txt` (coordinador eligiendo a cada agente) y `salidas_terminal/agente_solo_*.txt` (cada agente respondiendo solo).
- Claves de prueba por vía privada al equipo docente, nunca en el repositorio.