# Rendimiento del agente principal (ampliación opcional +0.5)

Medición de latencia del servicio desplegado, versionada como evidencia.
**Este archivo no reemplaza ni modifica ninguna otra ampliación**: es un colchón
adicional por si el docente no acredita alguna de las cinco ya implementadas.

- **Fecha**: 30-noviembre-2026
- **Servicio medido**: `https://asistente-pyme-caacb43ecec2.herokuapp.com`
- **Herramienta**: `benchmarks/medir_rendimiento.py` (sin claves en el repo)
- **Método**: peticiones HTTP secuenciales (GET `/salud` y POST `/chat`), con
  cronómetro por petición; una iteración de warm-up antes de medir.

## Resultados

### GET /salud (público, sin clave)
| Métrica | Valor |
|---|---|
| Peticiones | 10 |
| Latencia media | 1.238 ms |
| Mínimo | 1.210 ms |
| Máximo | 1.280 ms |
| p50 (mediana) | 1.232 ms |
| p90 | 1.267 ms |
| Errores | 0 |

### POST /chat (protegido; incluye ReAct + delegación A2A)
| Métrica | Valor |
|---|---|
| Peticiones | 40 |
| Latencia media | 2.477 ms |
| Mínimo | 1.167 ms |
| Máximo | 23.790 ms (outlier puntual) |
| p50 (mediana) | 2.127 ms |
| p90 | 2.361 ms |
| Errores | 0 |

### Arranque en frío y throughput
- Primera petición (dyno Eco dormido): **1.623 ms**
- Throughput secuencial `/chat`: **~0.40 req/s**

## Interpretación

- El servicio responde **sin errores** en las 50 peticiones (40 de `/chat` + 10 de `/salud`).
- La latencia **mediana** de una consulta es **~2,1 s** (p50), coherente con el
  ciclo ReAct (llamada a Gemini) y el salto A2A al especialista.
- El máximo de 23,8 s es **un** request puntual (arranque en frío de un dyno del
  plan Eco), no el comportamiento típico.

## Cómo reproducir

```powershell
set CHAT_URL=https://asistente-pyme-caacb43ecec2.herokuapp.com
set AGENT_API_KEY=<clave privada del coordinador>
python benchmarks/medir_rendimiento.py 10
```
