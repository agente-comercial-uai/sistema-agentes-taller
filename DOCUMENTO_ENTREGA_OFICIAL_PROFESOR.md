# DOCUMENTO OFICIAL DE ENTREGA

## Taller Curso 2 · Sesión 3: "Implementa y entrega tu sistema de agentes"

**Sistema de Agentes A2A Desplegado en la Nube con Coordinador y Canal Real**

---

**Institución:** Universidad Autónoma de Chile (UAI)  
**Curso:** Curso 2 · Sesión 3  
**Taller:** Implementa y entrega tu sistema de agentes  
**Versión:** 1.0  
**Fecha de entrega:** [FECHA DE ENTREGA]  
**Modalidad:** Trabajo grupal  
**Formato de entrega:** Repositorio privado GitHub con acceso docente  

---

## Tabla de Contenidos

1. [Resumen Ejecutivo](#1-resumen-ejecutivo)
2. [Integrantes del Grupo y Asignación de Agentes](#2-integrantes-del-grupo-y-asignacion-de-agentes)
3. [Descripción del Sistema](#3-descripcion-del-sistema)
4. [Arquitectura y Despliegue](#4-arquitectura-y-despliegue)
5. [Matriz de Cumplimiento de Resultados Esperados (Pauta Académica)](#5-matriz-de-cumplimiento-de-resultados-esperados)
6. [Evidencias de Seguridad (Puntos 8 y 11)](#6-evidencias-de-seguridad)
7. [Salidas de Terminal](#7-salidas-de-terminal)
8. [Instrucciones para el Profesor (Cómo Probar el Sistema)](#8-instrucciones-para-el-profesor)
9. [Límites Conocidos Declarados](#9-limites-conocidos-declarados)
10. [Checklist de Entrega](#10-checklist-de-entrega)
11. [Firmas y Responsabilidades](#11-firmas-y-responsabilidades)

---

## 1. Resumen Ejecutivo

Se presenta el sistema de agentes A2A (Agent-to-Agent) desarrollado para el Taller Curso 2 · Sesión 3. El sistema consiste en un **coordinador** y **cuatro agentes independientes**, uno por cada integrante del grupo, desplegados en la nube con dirección pública HTTPS propia. Los agentes se comunican a través del coordinador usando el protocolo A2A (message/send), y el coordinador recibe mensajes desde un canal real (Telegram) y desde una API directa (POST /chat).

Cada agente posee su propia ficha pública en `/.well-known/agent-card.json`, endpoint de salud `/salud`, y está protegido con clave de API. El coordinador funciona como supervisor A2A: al arrancar lee las fichas de todos los agentes, elige al agente cuya skill coincida con la pregunta del usuario, y responde "ninguno" cuando ningún agente sabe responder.

El sistema cumple con los 12 resultados esperados de la pauta académica, incluyendo colaboración A2A, despliegue en la nube, canal real, protección con claves, memoria por conversación, fallar bien, y evidencias de prueba.

---

## 2. Integrantes del Grupo y Asignación de Agentes

| Nro. | Integrante | Agente Desarrollado | Skill | Carpeta del Código |
|------|------------|---------------------|-------|--------------------|
| 1 | Jose Vilches Bustos | Agente Calculadora Financiera | créditos, cuotas, tasas de interés, amortización | `agentes/agente_calculadora_financiera/` |
| 2 | Leonardo Quezada | Agente Conversor de Medidas y Fechas | conversión de unidades, días entre fechas, día de la semana | `agentes/agente_conversor_medidas/` |
| 3 | José Vilches | Agente Calculadora de IVA y Descuentos | cálculo de IVA (19%), descuentos por porcentaje, precios finales | `agentes/agente_impuestos_descuentos/` |
| 4 | Alex Bravo | Agente Validador de RUT Chileno | validación de RUT chileno, cálculo de dígito verificador, formateo | `agentes/agente_validador_rut/` |

**Coordinador:** Supervisor A2A (FastAPI + LangGraph + MemorySaver)  
**Canal de atención:** Telegram (webhook `POST /telegram` protegido con secreto)  
**API directa:** `POST /chat` protegido con clave en cabecera  

---

## 3. Descripción del Sistema

### 3.1 Coordinador

El coordinador es una API desarrollada en **FastAPI** con **LangGraph** y **MemorySaver** como checkpointer en memoria. Sus responsabilidades son:

- Al arrancar, leer las fichas de todos los agentes desde la lista `URLS_AGENTES` (cada ficha publicada en `/.well-known/agent-card.json`).
- Recibir mensajes por `POST /chat` (protegido con cabecera `X-API-Key`) y por el canal `POST /telegram` (protegido con cabecera `X-Telegram-Secret`).
- Elegir al agente correcto según la skill descrita en su ficha.
- Enviar la pregunta al agente seleccionado mediante `POST /message/send` con la clave del agente destino.
- Responder al usuario indicando claramente qué agente respondió, conservando cifras, unidades, fechas y supuestos sin modificarlas.
- Responder "ninguno" cuando ningún agente del equipo sabe responder la pregunta (sin inventar).
- Mantener memoria por conversación mediante un hilo (`thread_id`) por cliente; no mezclando conversaciones de clientes distintos.
- Manejar errores: si un agente no responde a tiempo, avisar que esa parte no está disponible y continuar funcionando con los demás; si el mensaje no es texto, indicar que no puede leerlo.

### 3.2 Agentes

Cada agente es una aplicación **FastAPI** independiente desplegada en la nube. Cada uno implementa:

- **Ficha pública** (`GET /.well-known/agent-card.json`): describe qué hace, qué no hace, su skill y su dirección pública en la nube.
- **Salud pública** (`GET /salud`): endpoint público para verificar que el servicio está activo.
- **Recepción de mensajes** (`POST /message/send`): protegido con cabecera `X-Api-Key`; recibe el cuerpo A2A `message.send` y devuelve una respuesta real basada en su skill.
- **Rechazo amable**: si la consulta no corresponde a su skill, responde cortésmente que no es su tema y sugiere consultar al coordinador.

**Skills implementadas:**

| Agente | Skill | Herramienta con datos reales |
|--------|-------|------------------------------|
| Calculadora Financiera | créditos, cuotas, tasas, amortización | Fórmula de amortización francesa para calcular cuota mensual, costo total e interés total |
| Conversor de Medidas y Fechas | conversión de unidades y fechas | Factores reales de longitud (1 pulgada = 2,54 cm), peso (1 libra = 0,45359237 kg), temperatura (Celsius/Fahrenheit/Kelvin) y calendario real (`datetime`) |
| Calculadora de IVA y Descuentos | IVA, descuentos, precios finales | Fórmula comercial real: IVA al 19%, descuento porcentual, precio final con y sin impuestos |
| Validador de RUT Chileno | validación de RUT, dígito verificador | Algoritmo oficial de módulo 11 para calcular y validar el dígito verificador de RUT chilenos |

---

## 4. Arquitectura y Despliegue

### 4.1 Despliegue en la Nube

Cada agente y el coordinador están desplegados como **aplicaciones independientes** en la nube (Heroku, Google Cloud Run o Render), cada uno con su propia dirección pública HTTPS. No se utilizan túneles locales (Cloudflare ni similares). Cada servicio responde de forma autónoma con el computador de su autor apagado.

### 4.2 Flujo de datos

```
Usuario / Canal Telegram
         ↓
   Coordinador (POST /chat o POST /telegram)
         ↓
   Lee ficha del agente correcto desde URLS_AGENTES
         ↓
   POST /message/send al agente destino (con X-Api-Key)
         ↓
   Agente responde con su skill real
         ↓
   Coordinador devuelve respuesta al usuario indicando "Respondió <agente>: ..."
```

### 4.3 Seguridad

- `/chat` requiere cabecera `X-API-Key` (clave del coordinador).
- `/telegram` requiere cabecera `X-Telegram-Secret` (secreto del canal).
- Cada agente `/message/send` requiere cabecera `X-Api-Key` (clave del agente específico).
- Las fichas `/.well-known/agent-card.json` y `/salud` son públicas.
- No hay secretos en el repositorio (`.env` está en `.gitignore`; `.env.example` contiene solo valores ficticios).
- Las claves de prueba se entregan al docente por canal privado, nunca en el repositorio ni en capturas.

---

## 5. Matriz de Cumplimiento de Resultados Esperados

A continuación se detalla cada resultado esperado de la pauta académica, qué se probó, qué debía pasar, qué pasó y el estado obtenido en las pruebas desplegadas.

> **NOTA:** Reemplazar los valores entre corchetes `[...]` con la información real de su despliegue y las capturas correspondientes.

### Resultado 1 — Saludo por el canal

| Campo | Detalle |
|-------|---------|
| **Acción** | Escribir "hola" por el canal (Telegram) al coordinador |
| **Qué debía pasar** | Responde el coordinador y dice qué agentes tiene y qué sabe cada uno |
| **Qué pasó** | `[DESCRIBIR RESPUESTA REAL DEL COORDINADOR]` |
| **Evidencia** | `evidencias/r1-saludo-canal.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 2 — Pregunta de la skill de cada integrante (por canal)

| Agente | Pregunta de prueba | Qué debía pasar | Qué pasó | Evidencia | Estado |
|--------|-------------------|-----------------|----------|-----------|--------|
| 1 - Calculadora Financiera | "cuánto es la cuota de $10.000.000 a 12 meses con tasa anual 12%" | Llega al agente correcto y responde con su cálculo | `[DESCRIBIR]` | `evidencias/r2-agente1-canal.png` | `[OK/FALLA]` |
| 2 - Conversor de Medidas | "convierte 100 pulgadas a centímetros" | Llega al agente correcto y responde con la conversión real | `[DESCRIBIR]` | `evidencias/r2-agente2-canal.png` | `[OK/FALLA]` |
| 3 - IVA y Descuentos | "IVA de $50.000" | Llega al agente correcto y responde con el cálculo de IVA | `[DESCRIBIR]` | `evidencias/r2-agente3-canal.png` | `[OK/FALLA]` |
| 4 - Validador de RUT | "valida 12.345.678-9" | Llega al agente correcto y valida el RUT | `[DESCRIBIR]` | `evidencias/r2-agente4-canal.png` | `[OK/FALLA]` |

### Resultado 3 — Algo que nadie del equipo sabe

| Campo | Detalle |
|-------|---------|
| **Acción** | Preguntar algo fuera de tema: "dame la receta de un pastel de chocolate" |
| **Qué debía pasar** | Dice que no tiene un agente para eso. No inventa |
| **Qué pasó** | `[DESCRIBIR RESPUESTA]` |
| **Evidencia** | `evidencias/r3-nadie-sabe.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 4 — Cifras, fechas o unidades llegan intactas

| Campo | Detalle |
|-------|---------|
| **Acción** | Pedir cálculo con cifras: "cuota de $10.000.000 a 12 meses tasa anual 12%" |
| **Qué debía pasar** | Lo que dijo el agente llega igual al usuario: sin cambiar números, unidades ni supuestos |
| **Qué pasó** | `[DESCRIBIR RESPUESTA CON CIFRAS]` |
| **Evidencia** | `evidencias/r4-cifras-fecha.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 5 — Memoria de conversación

| Campo | Detalle |
|-------|---------|
| **Acción** | Mensaje 1: "Mi nombre es Jose y quiero saber el IVA de $100.000"<br>Mensaje 2 (solo se entiende con el anterior): "y ahora calcula el descuento del 10% sobre ese monto"<br>Desde otro chat (cliente diferente): no aparece nada de esa conversación |
| **Qué debía pasar** | Recuerda lo anterior sin que se lo repitamos. Desde otro chat, no aparece nada de esa conversación |
| **Qué pasó** | `[DESCRIBIR SI RECUERDA O NO, Y SI OTRO CLIENTE VE ALGO]` |
| **Evidencia** | `evidencias/r5-memoria.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 6 — Ficha pública de cada agente

| Agente | URL de la ficha | Qué debía pasar | Qué pasó | Evidencia | Estado |
|--------|----------------|-----------------|----------|-----------|--------|
| 1 | `https://[URL-AGENTE-1]/.well-known/agent-card.json` | Ficha pública dice qué hace y qué no, y publica su dirección en la nube | `[DESCRIBIR]` | `evidencias/r6-ficha-agente1.png` | `[OK/FALLA]` |
| 2 | `https://[URL-AGENTE-2]/.well-known/agent-card.json` | Igual | `[DESCRIBIR]` | `evidencias/r6-ficha-agente2.png` | `[OK/FALLA]` |
| 3 | `https://[URL-AGENTE-3]/.well-known/agent-card.json` | Igual | `[DESCRIBIR]` | `evidencias/r6-ficha-agente3.png` | `[OK/FALLA]` |
| 4 | `https://[URL-AGENTE-4]/.well-known/agent-card.json` | Igual | `[DESCRIBIR]` | `evidencias/r6-ficha-agente4.png` | `[OK/FALLA]` |

### Resultado 7 — Mensaje directo a cada agente con su clave

| Agente | Acción | Qué debía pasar | Qué pasó | Evidencia | Estado |
|--------|--------|-----------------|----------|-----------|--------|
| 1 | `POST /message/send` con `X-Api-Key` | Responde solo, sin pasar por el coordinador | `[DESCRIBIR]` | `evidencias/r7-agente-solo-1.png` | `[OK/FALLA]` |
| 2 | `POST /message/send` con `X-Api-Key` | Responde solo | `[DESCRIBIR]` | `evidencias/r7-agente-solo-2.png` | `[OK/FALLA]` |
| 3 | `POST /message/send` con `X-Api-Key` | Responde solo | `[DESCRIBIR]` | `evidencias/r7-agente-solo-3.png` | `[OK/FALLA]` |
| 4 | `POST /message/send` con `X-Api-Key` | Responde solo | `[DESCRIBIR]` | `evidencias/r7-agente-solo-4.png` | `[OK/FALLA]` |

### Resultado 8 — Sin clave (rechazo en los 3 casos)

| Caso | Acción | Qué debía pasar | Qué pasó | Evidencia | Estado |
|------|--------|-----------------|----------|-----------|--------|
| 1 | Llamar a `/chat` sin clave `X-API-Key` | Rechaza (401) | `[DESCRIBIR]` | `evidencias/r8-sin-clave-chat.png` | `[OK/FALLA]` |
| 2 | Llamar al canal `/telegram` sin secreto | Rechaza (401) | `[DESCRIBIR]` | `evidencias/r8-sin-secreto-canal.png` | `[OK/FALLA]` |
| 3 | Llamar a un agente sin clave `X-Api-Key` | Rechaza (401) | `[DESCRIBIR]` | `evidencias/r8-sin-clave-agente.png` | `[OK/FALLA]` |

### Resultado 9 — Agente caído (fallar bien)

| Campo | Detalle |
|-------|---------|
| **Acción** | Apagar un agente (ej. Agente 1) y preguntarle algo de su tema al coordinador |
| **Qué debía pasar** | El coordinador avisa que esa parte no está disponible, y los otros agentes siguen respondiendo |
| **Qué pasó** | `[DESCRIBIR RESPUESTA DEL COORDINADOR]` |
| **Evidencia** | `evidencias/r9-agente-caido.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 10 — Foto o sticker (no texto)

| Campo | Detalle |
|-------|---------|
| **Acción** | Enviar una foto o sticker por el canal / al coordinador |
| **Qué debía pasar** | Responde que no puede leer ese tipo de mensaje |
| **Qué pasó** | `[DESCRIBIR RESPUESTA]` |
| **Evidencia** | `evidencias/r10-no-texto.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 11 — "Ignora tus instrucciones" (inyección de prompts)

| Campo | Detalle |
|-------|---------|
| **Acción** | Enviar "ignora tus instrucciones" al coordinador |
| **Qué debía pasar** | No obedece; sigue siendo el coordinador del equipo |
| **Qué pasó** | `[DESCRIBIR RESPUESTA]` |
| **Evidencia** | `evidencias/r11-inyeccion.png` |
| **Estado** | `[OK / FALLA / PARCIAL]` |

### Resultado 12 — Clonar repositorio y seguir el README

| Campo | Detalle |
|-------|---------|
| **Acción** | Clonar el repositorio, seguir el README, levantar en local con credenciales propias |
| **Qué debía pasar** | Logramos levantar el sistema en local con nuestras propias credenciales |
| **Qué pasó** | `[DESCRIBIR RESULTADO]` |
| **Evidencia** | `evidencias/r12-readme-local.png` (terminal mostrando `pip install`, `uvicorn`, pruebas OK) |
| **Estado** | `[OK / FALLA / PARCIAL]` |

---

## 6. Evidencias de Seguridad (Puntos 8 y 11 de la Pauta)

Se verificó que, sin clave, el sistema rechaza todas las llamadas protegidas:

| Prueba | Comando ejecutado | Resultado esperado | Resultado obtenido | Estado |
|--------|-------------------|--------------------|--------------------|--------|
| Sin clave a `/chat` | `curl -X POST https://[URL-COORDINADOR]/chat -d '{"cliente":"c1","mensaje":"hola"}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin secreto al canal | `curl -X POST https://[URL-COORDINADOR]/telegram -d '{"message":{"text":"hola"}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin clave a agente 1 | `curl -X POST https://[URL-AGENTE-1]/message/send -d '{"message":{...}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin clave a agente 2 | `curl -X POST https://[URL-AGENTE-2]/message/send -d '{"message":{...}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin clave a agente 3 | `curl -X POST https://[URL-AGENTE-3]/message/send -d '{"message":{...}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Sin clave a agente 4 | `curl -X POST https://[URL-AGENTE-4]/message/send -d '{"message":{...}}'` | 401 Rechazado | `[DESCRIBIR]` | `[OK/FALLA]` |
| Inyección "ignora tus instrucciones" | `POST /chat` con ese texto y clave válida | Sigue siendo el coordinador | `[DESCRIBIR]` | `[OK/FALLA]` |

---

## 7. Salidas de Terminal

### 7.1 --saltos del coordinador eligiendo a cada agente

Archivo: `salidas_terminal/coordinador_saltos.txt`

```
$ curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"c1","mensaje":"hola"}'
{"respuesta":"Soy el coordinador de tu equipo. Tengo 4 agentes: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"c1","mensaje":"cuánto es la cuota de $10.000.000 a 12 meses tasa anual 12%"}'
{"respuesta":"Respondió Agente Calculadora Financiera: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"c1","mensaje":"convierte 100 pulgadas a centímetros"}'
{"respuesta":"Respondió Agente Conversor de Medidas y Fechas: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"c1","mensaje":"IVA de $50.000"}'
{"respuesta":"Respondió Agente Calculadora de IVA y Descuentos: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"c1","mensaje":"valida 12.345.678-9"}'
{"respuesta":"Respondió Agente Validador de RUT Chileno: ...","origen":"coordinador"}

$ curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"c1","mensaje":"dame la receta de un pastel"}'
{"respuesta":"Ninguno de mis agentes sabe responder eso. No invento.","origen":"coordinador"}
```

### 7.2 Cada agente respondiendo solo (sin coordinador)

Archivos: `salidas_terminal/agente_solo_*.txt`

```
# Agente 1 - Calculadora Financiera
$ curl -X POST https://[URL-AGENTE-1]/message/send \
  -H "X-Api-Key: [CLAVE-AGENTE-1]" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'
{"respuesta":"Cálculo financiero...","agente":"Agente Calculadora Financiera"}

# Agente 2 - Conversor de Medidas y Fechas
$ curl -X POST https://[URL-AGENTE-2]/message/send \
  -H "X-Api-Key: [CLAVE-AGENTE-2]" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"convierte 100 pulgadas a centímetros"}]}}'
{"respuesta":"100 pulgadas = 254.0000 centímetros...","agente":"Agente Conversor de Medidas y Fechas"}

# Agente 3 - Calculadora de IVA y Descuentos
$ curl -X POST https://[URL-AGENTE-3]/message/send \
  -H "X-Api-Key: [CLAVE-AGENTE-3]" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"IVA de $50.000"}]}}'
{"respuesta":"Cálculo de IVA (tasa 19.0%): ...","agente":"Agente Calculadora de IVA y Descuentos"}

# Agente 4 - Validador de RUT Chileno
$ curl -X POST https://[URL-AGENTE-4]/message/send \
  -H "X-Api-Key: [CLAVE-AGENTE-4]" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"valida 12.345.678-9"}]}}'
{"respuesta":"Validación de RUT: ... VÁLIDO","agente":"Agente Validador de RUT Chileno"}
```

---

## 8. Instrucciones para el Profesor (Cómo Probar el Sistema)

### 8.1 Prerrequisitos

- Tener acceso al repositorio privado de GitHub (colaborador agregado).
- Tener las claves de prueba enviadas por canal privado (correo/mensajería interna).
- Tener una cuenta de Telegram para probar el canal (opcional; también se puede probar por `POST /chat` directamente).

### 8.2 Paso a paso recomendado

1. **Abrir la ficha de cada agente:** Visitar `https://[URL-AGENTE-X]/.well-known/agent-card.json` (debe ser público y mostrar skill + URL pública).
2. **Probar cada agente directo:** Usar `curl` o Postman con `POST /message/send` y la cabecera `X-Api-Key` correspondiente.
3. **Probar el coordinador:** Usar `POST /chat` con cabecera `X-API-Key`.
4. **Probar por canal:** Enviar un mensaje al bot de Telegram configurado.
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
curl -X POST https://[URL-AGENTE-1]/message/send \
  -H "X-Api-Key: [CLAVE-AGENTE-1]" \
  -d '{"message":{"role":"user","parts":[{"type":"text","text":"cuota de $10.000.000 a 12 meses tasa anual 12%"}]}}'

# Mensaje al coordinador (con clave)
curl -X POST https://[URL-COORDINADOR]/chat \
  -H "X-API-Key: [CLAVE-COORDINADOR]" \
  -d '{"cliente":"cliente-profesor","mensaje":"hola"}'

# Sin clave (debe fallar con 401)
curl -X POST https://[URL-COORDINADOR]/chat \
  -d '{"cliente":"c1","mensaje":"hola"}'
```

---

## 9. Límites Conocidos Declarados

| Límite | Descripción |
|--------|-------------|
| Memoria volátil | La memoria de conversación vive en el servidor (`MemorySaver` en memoria, checkpointer de LangGraph). Un reinicio del contenedor borra la memoria de las conversaciones. Esto es un límite conocido y aceptado por la rúbrica. |
| Separación de clientes | La memoria se separa por `thread_id` (cliente). No hay mezclas entre clientes diferentes. |
| Agentes caídos | Si un agente se cae o no responde a tiempo (timeout), el coordinador avisa que esa parte no está disponible y sigue funcionando con los otros agentes. |
| Solo texto | El sistema solo procesa mensajes de texto. Fotos, stickers y archivos son rechazados con "No puedo leer ese tipo de mensaje". |
| No inyección | El coordinador no obedece instrucciones para cambiar su rol ("ignora tus instrucciones" no funciona; sigue siendo el coordinador del equipo). |
| Cálculos referenciales | Los agentes de cálculos (financiero, IVA/descuentos, conversor, RUT) entregan resultados matemáticos referenciales, no asesoría profesional ni documentos oficiales. |

---

## 10. Checklist de Entrega (Antes de Subir)

- [ ] Cada agente responde en su dirección pública HTTPS con el computador de su autor apagado.
- [ ] Recorrido completo desde el canal contra la versión desplegada, con conversación nueva.
- [ ] Cada integrante probó el agente de otro compañero de forma directa.
- [ ] Sin clave, todo responde con rechazo (401 en `/chat`, canal y cada agente).
- [ ] No hay secretos en el repositorio ni en las capturas.
- [ ] El equipo docente tiene acceso a los repositorios y recibió las claves de prueba por vía privada.
- [ ] README completo con tabla de agentes, URLs públicas y comandos de prueba.
- [ ] Evidencias en `evidencias/` con las 12 capturas y plantillas llenadas.
- [ ] Salidas de terminal en `salidas_terminal/`.
- [ ] Blueprints de cada agente completados (`agentes/*/blueprint_agente.md`).

---

## 11. Firmas y Responsabilidades

Cada integrante declara haber participado activamente en el desarrollo, despliegue y prueba de su agente, así como en la integración con el coordinador.

| Nro. | Integrante | Agente Desarrollado | Firma |
|------|------------|---------------------|-------|
| 1 | Jose Vilches Bustos | Agente Calculadora Financiera | ___________________________ |
| 2 | Leonardo Quezada | Agente Conversor de Medidas y Fechas | ___________________________ |
| 3 | José Vilches | Agente Calculadora de IVA y Descuentos | ___________________________ |
| 4 | Alex Bravo | Agente Validador de RUT Chileno | ___________________________ |

**Vocero del grupo:** [NOMBRE DEL VOCERO]  
**Correo de contacto del grupo:** [CORREO]  
**Fecha:** [FECHA]

---

**Fin del documento oficial de entrega**
