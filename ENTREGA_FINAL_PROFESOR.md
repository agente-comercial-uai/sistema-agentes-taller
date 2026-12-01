# ENTREGA FINAL DEL TALLER — Sistema Multiagente PyME

**Curso:** Curso 2 · Sesión 3 — Trabajo Final
**Fecha:** Diciembre 2026
**Formato:** Repositorio privado GitHub con acceso docente

---

## 1. Integrantes y agentes

| Integrante | Agente | Función |
|------------|--------|---------|
| Alex Bravo | Asistente PyME (coordinador) + Validador de RUT | Enrutamiento, ReAct, delegación A2A; validación de RUT (módulo 11) |
| Leonardo Quezada | Conversor de Medidas y Fechas | Conversión de unidades y fechas |
| José Vilches | Calculadora de IVA y Descuentos | IVA 19%, descuentos, precios finales |
| José Vilches B. | Calculadora Financiera | Cuotas de crédito, interés, costo total |

---

## 2. Aplicaciones desplegadas (Heroku)

| App | Endpoint | URL pública |
|-----|----------|-------------|
| Asistente PyME (coordinador) | `POST /chat` · `GET /salud` · `GET /.well-known/agent-card.json` | https://asistente-pyme-caacb43ecec2.herokuapp.com |
| Agente Validador de RUT | `POST /message/send` | https://agente-rut-uai-dc4cf984a4ac.herokuapp.com |
| Agente Conversor de Medidas y Fechas | `POST /message/send` | https://agente-conversor-uai-ce13c30c49ff.herokuapp.com |
| Agente de IVA y Descuentos | `POST /message/send` | https://agente-iva-uai-51cc60bfe04c.herokuapp.com |
| Agente Calculadora Financiera | `POST /message/send` | https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com |

> Las claves de prueba se entregan por vía privada (correo). No figuran en el repositorio.

---

## 3. Cómo probar (PowerShell con UTF-8)

> Importante: enviar el JSON en **UTF-8** para evitar errores con tildes.

### 3.1 Salud (público)

```powershell
Invoke-RestMethod -Uri "https://asistente-pyme-caacb43ecec2.herokuapp.com/salud"
Invoke-RestMethod -Uri "https://agente-rut-uai-dc4cf984a4ac.herokuapp.com/salud"
```

### 3.2 Coordinador — `POST /chat`

```powershell
$json = @{ cliente = "c1"; mensaje = "cuanto cuesta la asesoria contable" } | ConvertTo-Json
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod -Uri "https://asistente-pyme-caacb43ecec2.herokuapp.com/chat" -Method Post -Headers @{ "X-Api-Key" = "<CLAVE_COORD>" } -ContentType "application/json; charset=utf-8" -Body $bytes
```

### 3.3 Agente Validador de RUT

```powershell
$json = @{ text = "valida el RUT 12.345.678-5" } | ConvertTo-Json
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod -Uri "https://agente-rut-uai-dc4cf984a4ac.herokuapp.com/message/send" -Method Post -Headers @{ "X-Api-Key" = "<CLAVE_RUT>" } -ContentType "application/json; charset=utf-8" -Body $bytes
```

### 3.4 Agente Conversor de Medidas y Fechas

```powershell
$json = @{ text = "convierte 100 pulgadas a centímetros" } | ConvertTo-Json
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod -Uri "https://agente-conversor-uai-ce13c30c49ff.herokuapp.com/message/send" -Method Post -Headers @{ "X-Api-Key" = "<CLAVE_CONV>" } -ContentType "application/json; charset=utf-8" -Body $bytes
```

### 3.5 Agente de IVA y Descuentos

```powershell
$json = @{ text = "IVA de 50.000" } | ConvertTo-Json
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod -Uri "https://agente-iva-uai-51cc60bfe04c.herokuapp.com/message/send" -Method Post -Headers @{ "X-Api-Key" = "<CLAVE_IVA>" } -ContentType "application/json; charset=utf-8" -Body $bytes
```

### 3.6 Agente Calculadora Financiera

```powershell
$json = @{ text = "cuota de 10.000.000 a 12 meses tasa anual 12%" } | ConvertTo-Json
$bytes = [System.Text.Encoding]::UTF8.GetBytes($json)
Invoke-RestMethod -Uri "https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com/message/send" -Method Post -Headers @{ "X-Api-Key" = "<CLAVE_FIN>" } -ContentType "application/json; charset=utf-8" -Body $bytes
```

### 3.7 Sin clave (debe dar 401)

```powershell
try { Invoke-RestMethod -Uri "https://agente-rut-uai-dc4cf984a4ac.herokuapp.com/message/send" -Method Post -ContentType "application/json" -Body '{"text":"hola"}' } catch { Write-Host $_.Exception.Response.StatusCode.value__ }
```

---

## 4. Resultados esperados (según pruebas realizadas)

| Agente | Consulta | Resultado esperado |
|--------|----------|--------------------|
| Coordinador | `hola` / consulta general | Responde o indica que no sabe, sin inventar |
| Validador RUT | `12.345.678-5` | Estado: **VÁLIDO** |
| Validador RUT | `12.345.678-9` | Estado: **NO VÁLIDO** |
| Conversor | `100 pulgadas a centímetros` | `100.0 pulgadas = 254.0000 centímetros` |
| IVA | `IVA de 50.000` | IVA `$9,500` · Total `$59,500` |
| Financiera | `10.000.000 a 12 meses, 12%` | Cuota `$888,487.89` |
| Todos | sin clave | **401** |

---

## 5. Seguridad

- Coordinador: cabecera `X-Api-Key` obligatoria.
- Cada agente: cabecera `X-Api-Key` obligatoria.
- Fichas y `/salud` son públicos.
- Claves entregadas por correo privado; nunca en el repositorio ni en capturas.
- `.env` fuera del repositorio (`.gitignore`).

---

## 6. Límites conocidos

- El JSON debe enviarse en **UTF-8** (con tildes); si se envía en Latin-1, el servidor responde `500`.
- La memoria del coordinador es en servidor; se pierde al reiniciar.
- Solo se procesan mensajes de texto.
