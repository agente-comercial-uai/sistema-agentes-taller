# Sistema Multiagente PyME — Trabajo Final Curso 2

Sistema multiagente **desplegado en Heroku**: un **agente principal** (que actúa como coordinador/entrante) y **cuatro especialistas A2A**. Todos viven en la nube con URL pública HTTPS, protegidos con clave. El docente puede probar el servicio desplegado enviando solicitudes reales y comprobar en el log qué flujo se ejecutó y cómo terminó.

## Integrantes (25% cada uno)

| Integrante | Agente | Función |
|------------|--------|---------|
| Alex Bravo | Asistente PyME (agente principal/coordinador) + Validador de RUT | enrutamiento + ReAct + delegación A2A; validación de RUT (módulo 11) |
| Leonardo Quezada | Conversor de Medidas y Fechas | conversión de unidades y fechas |
| José Vilches | Calculadora de IVA y Descuentos | IVA 19%, descuentos, precios finales |
| José Vilches B. | Calculadora Financiera | cuotas de crédito, interés, costo total |

> Las claves de prueba se entregan **por vía privada** al docente (archivo `claves_pruebas.txt` que vive fuera del repo). **Nunca en GitHub.**

## Arquitectura

```
                         ┌──────────────────────────────────────┐
  POST /chat (X-Api-Key) │  Agente principal (asistente-pyme)    │
  ─────────────────────► │  router + worker + ReAct (parada en   │
                         │  MAX_PASOS_REACT=4) + delegación A2A  │
                         │  + RAG + MCP + GraphRAG + memoria      │
                         └───────────┬──────────────────────────┘
                                     │ A2A (POST /message/send)
              ┌──────────────────────┼──────────────────────┬─────────────────────┐
              ▼                      ▼                      ▼                     ▼
      Agente Validador       Agente Conversor        Agente IVA/         Agente Financiera
      de RUT                 de Medidas y Fechas     Descuentos          (calculadora)
```

- **Flujo ReAct**: lo usa él mismo para precios/catálogo/IVA (herramientas `consultar_precio_servicio`, `calcular_iva`).
- **Flujo delegación A2A**: encarga RUT, descuentos, conversión y financiera a los especialistas.
- **Flujo "ninguno"**: responde que no sabe sin inventar.
- **Acciones no autorizadas**: `realizar_transferencia` siempre se bloquea.
- **Registro simple** (requisito de rúbrica): cada solicitud deja un log `INFO | flujo=<react|delegacion|ninguno> | termino=<ok|error|fallback>`.

## Aplicaciones en producción (Heroku, stack container + Docker)

| App | Endpoint | URL pública |
|-----|----------|-------------|
| asistente-pyme | `POST /chat` · `GET /salud` · `GET /.well-known/agent-card.json` | https://asistente-pyme-caacb43ecec2.herokuapp.com |
| agente-rut-uai | `POST /message/send` | https://agente-rut-uai-dc4cf984a4ac.herokuapp.com |
| agente-conversor-uai | `POST /message/send` | https://agente-conversor-uai-ce13c30c49ff.herokuapp.com |
| agente-iva-uai | `POST /message/send` | https://agente-iva-uai-51cc60bfe04c.herokuapp.com |
| agente-financiera-uai | `POST /message/send` | https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com |

## Ampliaciones implementadas (máximo +3,0)

| Ampliación | Puntos | Ubicación |
|------------|--------|-----------|
| GraphRAG (grafo de conocimiento) | +1,0 | `agente_principal/app/grafo_conocimiento.py` + `graphrag_tool.py` |
| RAG documental (FAISS) | +0,5 | `agente_principal/app/rag.py` |
| MCP (JSON-RPC 2.0 sobre stdio) | +0,5 | `agente_principal/app/mcp_tool.py` |
| Memoria persistente (SQLite) | +0,5 | `agente_principal/app/grafo.py` (`AsyncSqliteSaver`) + lifespan en `main.py` |
| Evaluación (conjunto versionado) | +0,5 | `agente_principal/evals/casos_esperados.json` + `tests/test_evaluacion.py` |
| Rendimiento (latencia medida y versionada, colchón) | +0,5 | `agente_principal/scripts/medir_rendimiento.py` + `evals/rendimiento.json` |

> Ampliaciones implementadas: **6** (suman +3,5) sobre un tope de +3,0. Las cinco
> principales garantizan el máximo; "rendimiento" queda como colchón por si no
> se acredita alguna de las anteriores.

**Tests**: `cd agente_principal && pytest tests/` → 16 passed.

## Cómo probar (claves por vía privada)

```bash
# Salud del agente principal
curl https://asistente-pyme-caacb43ecec2.herokuapp.com/salud

# Consulta vía agente principal (ReAct: precio/IVA)
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"cuanto cuesta la asesoria contable"}'

# Delegación a un especialista (RUT)
curl -X POST https://asistente-pyme-caacb43ecec2.herokuapp.com/chat \
  -H "X-Api-Key: <CLAVE_COORD>" -H "Content-Type: application/json" \
  -d '{"cliente":"c1","mensaje":"valida el RUT 12.345.678-5"}'

# Especialista directo
curl -X POST https://agente-rut-uai-dc4cf984a4ac.herokuapp.com/message/send \
  -H "X-Api-Key: <CLAVE_RUT>" -H "Content-Type: application/json" \
  -d '{"text":"valida el RUT 12.345.678-5"}'
```

Sin la clave correcta, `/chat` y `/message/send` responden `401`.

## Estructura del repositorio

```
agente_principal/        # agente principal (coordinador fusionado): router+worker+ReAct+A2A+RAG+MCP+GraphRAG+memoria
  app/
    main.py              # FastAPI: /chat, /salud, /telegram, ficha
    grafo.py             # grafo LangGraph, ReAct, delegación, checkpointer SQLite async
    herramientas.py      # precio, IVA, transferencia bloqueada
    rag.py               # RAG documental (FAISS)
    mcp_tool.py          # herramienta vía MCP (stdio + JSON-RPC)
    graphrag_tool.py     # consulta al grafo de conocimiento
    grafo_conocimiento.py# entidades/relaciones de la PyME
  documentos/            # precios.txt, protocolo_atencion.txt
  evals/                 # golden set versionado (casos_esperados.json)
  tests/                 # 15 tests
agentes/                 # un especialista A2A por integrante
  agente_validador_rut/
  agente_conversor_medidas/
  agente_impuestos_descuentos/
  agente_calculadora_financiera/
```

## Despliegue

- **Plataforma**: Heroku, plan Eco (~USD$5/mes) para 5 apps; cada una con stack `container` (despliegue Docker).
- **Método**: monorepo + `git subtree push --prefix <carpeta> <remote> main` por app.
- **Variables por app** (seteadas como Config Vars): `AGENT_NAME`, `AGENT_API_KEY`, `URL_PUBLICA`; el principal además `GOOGLE_API_KEY`, `MODELO`, `URLS_AGENTES`, `AGENTES_KEYS`, `MEMORIA_SQLITE`.
- **Google Cloud Run**: opcional futuro (reutiliza el mismo `Dockerfile`; `gcloud` ya instalado).

## Seguridad

- `.env.example` solo con valores ficticios; `.env` nunca en el repo (`.gitignore`).
- Acciones con efecto real (`realizar_transferencia`) bloqueadas por política.
- Keys por app (5 total), entregadas por vía privada, nunca en GitHub ni capturas.
