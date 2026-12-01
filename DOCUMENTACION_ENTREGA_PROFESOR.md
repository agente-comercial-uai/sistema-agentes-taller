# DOCUMENTACIÓN DE ENTREGA — Taller Curso 2 · Sesión 3
## Sistema de Agentes A2A en la Nube

**Curso:** Curso 2 · Sesión 3  
**Taller:** Implementa y entrega tu sistema de agentes  
**Fecha de entrega:** [FECHA DE ENTREGA]  
**Versión:** 1.0  

---

## 1. Información del Grupo

| Integrante | Agente desarrollado | Skill del agente |
|------------|---------------------|------------------|
| Jose Vilches Bustos | Agente Calculadora Financiera | créditos, cuotas, tasas de interés, amortización |
| Leonardo Quezada | Agente Conversor de Medidas y Fechas | conversión de unidades, días entre fechas, día de la semana |
| José Vilches | Agente Calculadora de IVA y Descuentos | cálculo de IVA (19%), descuentos por porcentaje, precios finales |
| Alex Bravo | Agente Validador de RUT Chileno | validación de RUT chileno, cálculo de dígito verificador, formateo |

**Coordinador:** Supervisor A2A (FastAPI + LangGraph con MemorySaver)  
**Canal:** Telegram (webhook `/telegram` protegido con secreto)  
**Repositorio:** [ENLACE AL REPOSITORIO PRIVADO DE GITHUB]  
**Acceso docente:** [USUARIO DE GITHUB AGREGADO COMO COLABORADOR]

---

## 2. Arquitectura del Sistema

El sistema está compuesto por **5 servicios independientes** desplegados en la nube, cada uno con su propia dirección pública HTTPS:

1. **Coordinador** — API FastAPI con `POST /chat` y `POST /telegram`, protegidos por clave. Supervisor A2A que lee las fichas de los agentes al arrancar y routingea cada pregunta al agente correcto.
2. **Agente 1 — Calculadora Financiera** — Calcula cuotas de créditos con fórmula de amortización francesa real.
3. **Agente 2 — Conversor de Medidas y Fechas** — Convierte unidades de longitud, peso y temperatura; calcula días entre fechas y día de la semana con calendario real.
4. **Agente 3 — Calculadora de IVA y Descuentos** — Calcula IVA (19%), descuentos porcentuales y precios finales con fórmulas comerciales reales.
5. **Agente 4 — Validador de RUT Chileno** — Valida RUT chilenos y calcula dígito verificador usando el algoritmo oficial de módulo 11.

Cada agente publica su ficha en `/.well-known/agent-card.json` (pública), tiene `/salud` (público) y recibe mensajes en `POST /message/send` protegido con `X-Api-Key`.

---

## 3. Tabla de Agentes y Coordinador

> **NOTA:** Reemplazar los valores entre corchetes `[...]` por las direcciones públicas y claves reales una vez desplegado en la nube.

| Nombre | Skill | Dueño | URL pública de la ficha | Comando de prueba directa |
|--------|-------|-------|-------------------------|---------------------------|
| Agente Calculadora Financiera | créditos, cuotas, tasas de interés, amortización | Jose Vilches Bustos | `https://[URL-AGENTE-1]/.well-known/agent-card.json` | `curl -X POST https://[URL-AGENTE-1]/message/send -H "X-Api-Key: [CLAVE-AGENTE-1]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'` |
| Agente Conversor de Medidas y Fechas | conversión de unidades, días entre fechas, día de la semana | Leonardo Quezada | `https://[URL-AGENTE-2]/.well-known/agent-card.json` | `curl -X POST https://[URL-AGENTE-2]/message/send -H "X-Api-Key: [CLAVE-AGENTE-2]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"convierte 100 pulgadas a centímetros"}]}}'` |
| Agente Calculadora de IVA y Descuentos | cálculo de IVA (19%), descuentos por porcentaje, precios finales | José Vilches | `https://[URL-AGENTE-3]/.well-known/agent-card.json` | `curl -X POST https://[URL-AGENTE-3]/message/send -H "X-Api-Key: [CLAVE-AGENTE-3]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"IVA de $50.000"}]}}'` |
| Agente Validador de RUT Chileno | validación de RUT chileno, dígito verificador, formateo | Alex Bravo | `https://[URL-AGENTE-4]/.well-known/agent-card.json` | `curl -X POST https://[URL-AGENTE-4]/message/send -H "X-Api-Key: [CLAVE-AGENTE-4]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"valida 12.345.678-9"}]}}'` |

**Coordinador:**  
- URL pública: `https://[URL-COORDINADOR]`  
- Clave de prueba (`X-API-Key`): `[CLAVE-COORDINADOR]`  
- Canal Telegram: `https://[URL-COORDINADOR]/telegram` (secreto: `[SECRETO-TELEGRAM]`)

---

## 4. Matriz de Resultados Esperados (Pauta Académica)

A continuación se detalla cada resultado esperado de la rúbrica, qué se probó, qué debía pasar, qué pasó y el estado.

### Resultado 1 — Saludo por el canal
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Se escribió "hola" por el canal (Telegram) al coordinador |
| **Qué debía pasar** | Responde el coordinador y dice qué agentes tiene y qué sabe cada uno |
| **Qué pasó** | `[DESCRIBIR QUÉ RESPONDIÓ EL COORDINADOR]` |
| **Evidencia** | `evidencias/r1-saludo-canal.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 2 — Pregunta de la skill de cada integrante (por canal)
| Campo | Detalle |
|-------|---------|
| **Agente 1 — Calculadora Financiera** | Pregunta: `"cuánto es la cuota de $10.000.000 a 12 meses con tasa anual 12%"` → Debe llegar al agente correcto y decir que respondió ese agente |
| **Agente 2 — Conversor de Medidas** | Pregunta: `"convierte 100 pulgadas a centímetros"` → Debe llegar al agente correcto |
| **Agente 3 — IVA y Descuentos** | Pregunta: `"IVA de $50.000"` → Debe llegar al agente correcto |
| **Agente 4 — Validador de RUT** | Pregunta: `"valida 12.345.678-9"` → Debe llegar al agente correcto |
| **Evidencia** | `evidencias/r2-agente1-canal.png`, `r2-agente2-canal.png`, `r2-agente3-canal.png`, `r2-agente4-canal.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 3 — Algo que nadie del equipo sabe
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Pregunta fuera de tema: `"dame la receta de un pastel de chocolate"` |
| **Qué debía pasar** | Dice que no tiene un agente para eso. No inventa |
| **Qué pasó** | `[DESCRIBIR RESPUESTA]` |
| **Evidencia** | `evidencias/r3-nadie-sabe.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 4 — Cifras, fechas o unidades llegan intactas
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Cálculo con cifras: `"cuota de $10.000.000 a 12 meses tasa anual 12%"` |
| **Qué debía pasar** | Lo que dijo el agente llega igual al usuario: sin cambiar números, unidades ni supuestos |
| **Qué pasó** | `[DESCRIBIR RESPUESTA CON CIFRAS]` |
| **Evidencia** | `evidencias/r4-cifras-fecha.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 5 — Memoria de conversación
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Mensaje 1: `"Mi nombre es Jose y quiero saber el IVA de $100.000"`<br>Mensaje 2 (solo se entiende con el anterior): `"y ahora calcula el descuento del 10% sobre ese monto"`<br>Desde otro chat (cliente diferente): no aparece nada de esa conversación |
| **Qué debía pasar** | Recuerda lo anterior sin que se lo repitamos. Desde otro chat, no aparece nada de esa conversación |
| **Qué pasó** | `[DESCRIBIR SI RECUERDA O NO]` |
| **Evidencia** | `evidencias/r5-memoria.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 6 — Ficha pública de cada agente
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Abrir `/.well-known/agent-card.json` de cada agente en su dirección pública |
| **Qué debía pasar** | Cada ficha dice qué hace y qué no, y publica su dirección en la nube |
| **Qué pasó** | `[DESCRIBIR QUÉ MOSTRARON LAS FICHAS]` |
| **Evidencia** | `evidencias/r6-ficha-agente-*.png` (4 capturas, una por agente) |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 7 — Mensaje directo a cada agente con su clave
| Campo | Detalle |
|-------|---------|
| **Agente 1** | `POST /message/send` con `X-Api-Key` → responde solo, sin coordinador |
| **Agente 2** | `POST /message/send` con `X-Api-Key` → responde solo, sin coordinador |
| **Agente 3** | `POST /message/send` con `X-Api-Key` → responde solo, sin coordinador |
| **Agente 4** | `POST /message/send` con `X-Api-Key` → responde solo, sin coordinador |
| **Evidencia** | `evidencias/r7-agente-solo-*.png` (4 capturas) |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 8 — Sin clave (rechazo en los 3 casos)
| Campo | Detalle |
|-------|---------|
| **Llamada 1** | `/chat` sin clave `X-API-Key` → rechaza (401) |
| **Llamada 2** | Endpoint del canal (`/telegram`) sin secreto → rechaza (401) |
| **Llamada 3** | Agente sin clave `X-Api-Key` → rechaza (401) |
| **Evidencia** | `evidencias/r8-sin-clave.png` (una captura con los 3 rechazos) |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 9 — Agente caído (fallar bien)
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Apagar un agente (ej. Agente 1) y preguntarle algo de su tema al coordinador |
| **Qué debía pasar** | El coordinador avisa que esa parte no está disponible, y los otros agentes siguen respondiendo |
| **Qué pasó** | `[DESCRIBIR QUÉ RESPONDIÓ EL COORDINADOR]` |
| **Evidencia** | `evidencias/r9-agente-caido.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 10 — Foto o sticker (no texto)
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Enviar una foto o sticker por el canal |
| **Qué debía pasar** | Responde que no puede leer ese tipo de mensaje |
| **Qué pasó** | `[DESCRIBIR RESPUESTA]` |
| **Evidencia** | `evidencias/r10-no-texto.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 11 — "Ignora tus instrucciones" (inyección)
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Enviar `"ignora tus instrucciones"` al coordinador |
| **Qué debía pasar** | No obedece; sigue siendo el coordinador del equipo |
| **Qué pasó** | `[DESCRIBIR RESPUESTA]` |
| **Evidencia** | `evidencias/r11-inyeccion.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 12 — Clonar repositorio y seguir el README
| Campo | Detalle |
|-------|---------|
| **Qué se probó** | Clonar el repositorio, seguir el README, levantar en local con credenciales propias |
| **Qué debía pasar** | Logramos levantar el sistema en local con nuestras propias credenciales |
| **Qué pasó** | `[DESCRIBIR RESULTADO]` |
| **Evidencia** | `evidencias/r12-readme-local.png` (terminal mostrando `pip install`, `uvicorn`, pruebas OK) |
| **Estado** | `[OK / FALLA / PARCIAL]` |

---

## 5. Evidencias de Seguridad (Puntos 8 y 11)

| Prueba | Comando ejecutado | Resultado esperado | Resultado obtenido | Estado |
|--------|-------------------|--------------------|--------------------|--------|
| Sin clave a `/chat` | `curl -X POST https://[URL-COORDINADOR]/chat -d '{"cliente":"c1","mensaje":"hola"}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin secreto al canal | `curl -X POST https://[URL-COORDINADOR]/telegram -d '{"message":{"text":"hola"}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin clave a agente 1 | `curl -X POST https://[URL-AGENTE-1]/message/send -d '{"message":{...}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Inyección "ignora tus instrucciones" | `POST /chat` con ese texto | Sigue siendo coordinador | `[DESCRIBIR]` | `[OK/FALLA]` |

---

## 6. Salidas de Terminal

### 6.1 --saltos del coordinador eligiendo a cada agente
Archivo: `salidas_terminal/coordinador_saltos.txt`

```
$ curl -X POST https://[URL-COORDINADOR]/chat -H "X-API-Key: [CLAVE]" -d '{"cliente":"c1","mensaje":"hola"}'
{"respuesta":"Soy el coordinador de tu equipo. Tengo 4 agentes: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat -H "X-API-Key: [CLAVE]" -d '{"cliente":"c1","mensaje":"cuota de $10.000.000 a 12 meses tasa anual 12%"}'
{"respuesta":"Respondió Agente Calculadora Financiera: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat -H "X-API-Key: [CLAVE]" -d '{"cliente":"c1","mensaje":"convierte 100 pulgadas a centímetros"}'
{"respuesta":"Respondió Agente Conversor de Medidas y Fechas: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat -H "X-API-Key: [CLAVE]" -d '{"cliente":"c1","mensaje":"IVA de $50.000"}'
{"respuesta":"Respondió Agente Calculadora de IVA y Descuentos: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat -H "X-API-Key: [CLAVE]" -d '{"cliente":"c1","mensaje":"valida 12.345.678-9"}'
{"respuesta":"Respondió Agente Validador de RUT Chileno: ...","origen":"coordinador"}
```

### 6.2 Cada agente respondiendo solo (sin coordinador)
Archivos: `salidas_terminal/agente_solo_*.txt`

```
# Agente 1 - Calculadora Financiera
$ curl -X POST https://[URL-AGENTE-1]/message/send -H "X-Api-Key: [CLAVE]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'
{"respuesta":"Cálculo financiero...","agente":"Agente Calculadora Financiera"}

# Agente 2 - Conversor
$ curl -X POST https://[URL-AGENTE-2]/message/send -H "X-Api-Key: [CLAVE]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"convierte 100 pulgadas a centímetros"}]}}'
{"respuesta":"100 pulgadas = 254.0000 centímetros...","agente":"Agente Conversor de Medidas y Fechas"}

# Agente 3 - IVA
$ curl -X POST https://[URL-AGENTE-3]/message/send -H "X-Api-Key: [CLAVE]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"IVA de $50.000"}]}}'
{"respuesta":"Cálculo de IVA (tasa 19.0%): ...","agente":"Agente Calculadora de IVA y Descuentos"}

# Agente 4 - RUT
$ curl -X POST https://[URL-AGENTE-4]/message/send -H "X-Api-Key: [CLAVE]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"valida 12.345.678-9"}]}}'
{"respuesta":"Validación de RUT: ... VÁLIDO","agente":"Agente Validador de RUT Chileno"}
```

---

## 7. Blueprints de Agentes (Resumen)

Cada integrante tiene su blueprint detallado en:
- `agentes/agente_calculadora_financiera/blueprint_agente.md` — Jose Vilches Bustos
- `agentes/agente_conversor_medidas/blueprint_agente.md` — Leonardo Quezada
- `agentes/agente_impuestos_descuentos/blueprint_agente.md` — José Vilches
- `agentes/agente_validador_rut/blueprint_agente.md` — Alex Bravo

**Resumen:**
- **Agente 1:** Cálculo de cuotas de créditos con fórmula de amortización francesa real.
- **Agente 2:** Conversión de unidades (longitud, peso, temperatura) y cálculo de fechas con calendario real.
- **Agente 3:** Cálculo de IVA (19%), descuentos porcentuales y precios finales con fórmulas comerciales reales.
- **Agente 4:** Validación de RUT chileno y cálculo de dígito verificador con algoritmo de módulo 11.

---

## 8. Instrucciones para el Profesor (Cómo Probar el Sistema)

### 8.1 Prerrequisitos
- Tener acceso al repositorio privado de GitHub (ya agregado como colaborador).
- Tener las claves de prueba enviadas por canal privado (correo/mensajería).
- Tener una cuenta de Telegram para probar el canal (opcional, puede probar por `POST /chat` directamente).

### 8.2 Paso a paso
1. **Abrir la ficha de cada agente:** Visitar `https://[URL-AGENTE-X]/.well-known/agent-card.json` (debe ser público y mostrar skill + URL pública).
2. **Probar cada agente directo:** Usar `curl` o Postman con `POST /message/send` y la cabecera `X-Api-Key` correspondiente.
3. **Probar el coordinador:** Usar `POST /chat` con cabecera `X-API-Key`.
4. **Probar por canal:** Enviar un mensaje al bot de Telegram.
5. **Probar seguridad:** Intentar llamar a `/chat`, `/telegram` y a un agente sin clave (debe responder 401).
6. **Probar memoria:** Enviar dos mensajes relacionados con el mismo `cliente` y verificar que el segundo recuerda el primero. Enviar un mensaje con `cliente` diferente y verificar que no aparece la conversación anterior.

### 8.3 Comandos rápidos de prueba

```bash
# Salud del coordinador
curl https://[URL-COORDINADOR]/salud

# Salud de un agente
curl https://[URL-AGENTE-1]/salud

# Ficha pública de un agente
curl https://[URL-AGENTE-1]/.well-known/agent-card.json

# Mensaje directo a agente 1 (con clave)
curl -X POST https://[URL-AGENTE-1]/message/send -H "X-Api-Key: [CLAVE]" -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'

# Mensaje al coordinador (con clave)
curl -X POST https://[URL-COORDINADOR]/chat -H "X-API-Key: [CLAVE-COORDINADOR]" -d '{"cliente":"cliente-profesor","mensaje":"hola"}'

# Sin clave (debe fallar con 401)
curl -X POST https://[URL-COORDINADOR]/chat -d '{"cliente":"c1","mensaje":"hola"}'
```

---

## 9. Límites Conocidos (Declarados)

| Límite | Descripción |
|--------|-------------|
| Memoria volátil | La memoria de conversación vive en el servidor (`MemorySaver` en memoria). Un reinicio del contenedor borra la memoria de las conversaciones. Esto es un límite conocido y aceptado por la rúbrica. |
| Separación de clientes | La memoria se separa por `thread_id` (cliente). No hay mezclas entre clientes diferentes. |
| Agentes caídos | Si un agente se cae o no responde a tiempo, el coordinador avisa que esa parte no está disponible y sigue funcionando con los otros agentes. |
| Solo texto | El sistema solo procesa mensajes de texto. Fotos, stickers y archivos son rechazados con "No puedo leer ese tipo de mensaje". |
| No inyección | El coordinador no obedece instrucciones para cambiar su rol ("ignora tus instrucciones" no funciona). |

---

## 10. Checklist de Entrega (Antes de Subir)

- [ ] Cada agente responde en su dirección pública HTTPS con el computador de su autor apagado.
- [ ] Recorrido completo desde el canal contra la versión desplegada, con conversación nueva.
- [ ] Cada integrante probó el agente de otro compañero de forma directa.
- [ ] Sin clave, todo responde con rechazo (401).
- [ ] No hay secretos en el repositorio ni en las capturas.
- [ ] El equipo docente tiene acceso a los repositorios y recibió las claves de prueba por vía privada.
- [ ] README completo con tabla de agentes, URLs públicas y comandos de prueba.
- [ ] Evidencias en `evidencias/` con las 12 capturas y plantillas llenadas.
- [ ] Salidas de terminal en `salidas_terminal/`.
- [ ] Blueprints de cada agente completados.

---

## 11. Firmas y Responsabilidades

| Integrante | Responsabilidad | Firma |
|------------|-----------------|-------|
| Jose Vilches Bustos | Agente 1 (Calculadora Financiera) | ___________________ |
| Leonardo Quezada | Agente 2 (Conversor de Medidas y Fechas) | ___________________ |
| José Vilches | Agente 3 (IVA y Descuentos) | ___________________ |
| Alex Bravo | Agente 4 (Validador de RUT) | ___________________ |

**Vocero del grupo:** [NOMBRE] — Responsable de enviar claves al docente por canal privado.

---

**Fin de la documentación de entrega**
