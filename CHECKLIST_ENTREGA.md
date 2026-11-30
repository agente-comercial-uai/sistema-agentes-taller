# CHECKLIST DE ENVÍO — Trabajo Final Curso 2 (Sistema Multiagente PyME)

> Revisar antes de entregar. No contiene secretos (las claves viven en un
> archivo LOCAL fuera del repo). Entregar: 30-noviembre.

## A. Verificación en cada herramienta

### 1) VSCode
- Abrir carpeta: `File > Open Folder...`
  `C:\Users\abravos1970\Documents\Proyecto predeterminado\sistema-agentes-taller`
- Revisar que **NO** estén en el repo: `.env`, `.venv`, `claves_pruebas.txt`,
  `pruebas_finales.ps1`, `correo_al_docente.txt`.
- Confirmar que sí están: `README.md`, `agente_principal/`, `agentes/` (4),
  `evidencias/`, `agente_principal/evals/casos_esperados.json`.

### 2) PowerShell (en la carpeta del repo)
```powershell
cd "C:\Users\abravos1970\Documents\Proyecto predeterminado\sistema-agentes-taller"
git status -sb          # debe estar limpio (working tree clean) en main
git log --oneline -5    # ver los últimos commits
git remote -v           # origin + los 5 remotes heroku-*
```
Tests (opcional, refuerza la evidencia):
```powershell
cd agente_principal
.\.venv\Scripts\pytest.exe tests/ -q   # 15 passed
```

### 3) GitHub
- URL: `https://github.com/agente-comercial-uai/sistema-agentes-taller`
- Rama `main`. Verificar en la lista de archivos que **no** aparecen `.env`,
  `.venv`, ni las claves (buscar inspeccionando "Files").

### 4) Heroku
- Dashboard: `https://dashboard.heroku.com/apps` (cuenta `abravos1970@gmail.com`).
- Las 5 apps entregables y su URL:
  | App | URL |
  |-----|-----|
  | asistente-pyme | https://asistente-pyme-caacb43ecec2.herokuapp.com |
  | agente-rut-uai | https://agente-rut-uai-dc4cf984a4ac.herokuapp.com |
  | agente-conversor-uai | https://agente-conversor-uai-ce13c30c49ff.herokuapp.com |
  | agente-iva-uai | https://agente-iva-uai-51cc60bfe04c.herokuapp.com |
  | agente-financiera-uai | https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com |
- Salud rápida de las 5 (debe dar HTTP 200):
```powershell
foreach ($u in @("https://asistente-pyme-caacb43ecec2.herokuapp.com/salud","https://agente-rut-uai-dc4cf984a4ac.herokuapp.com/salud","https://agente-conversor-uai-ce13c30c49ff.herokuapp.com/salud","https://agente-iva-uai-51cc60bfe04c.herokuapp.com/salud","https://agente-financiera-uai-0fbe3ea3fc4c.herokuapp.com/salud")) { (Invoke-WebRequest $u -UseBasicParsing).Content }
```
- **NO tocar**: `agente-exequial-uai` (es del Taller 2 anterior).

## B. Orden de entrega

1. Ejecutar pruebas y capturar evidencias:
   ```powershell
   cd "C:\Users\abravos1970\Documents\Proyecto predeterminado"
   .\pruebas_finales.ps1
   # capturar pantalla de cada bloque E1..E8
   ```
   Registrar el log (E9):
   ```powershell
   heroku logs --app asistente-pyme --num 100
   ```
2. Pegar capturas en `evidencias/` (sin claves en la imagen).
3. Enviar las claves por privado:
   - Corregir: `correo_al_docente.txt` (carpeta padre) → copiar y pegar al docente.
   - A cada compañero: solo su clave (de `claves_pruebas.txt`).
4. Borrar/cuidar los archivos locales con claves (no deben subirse nunca).

## C. Archivos locales privados (fuera del repo, en la carpeta padre)

```
C:\Users\abravos1970\Documents\Proyecto predeterminado\
  ├─ claves_pruebas.txt      # tabla completa de claves (para el docente)
  ├─ correo_al_docente.txt   # correo listo para enviar
  └─ pruebas_finales.ps1     # script de pruebas (screenshots)
```

## Checklist final (marca con ✔)

- [ ] VSCode: repo abierto y sin archivos secretos
- [ ] PowerShell: `git status` limpio en `main`, tests 15/15
- [ ] GitHub: repo público `sistema-agentes-taller`, rama `main`, sin secretos
- [ ] Heroku: 5 apps con dyno `up` y `/salud` HTTP 200
- [ ] Evidencias: capturas E1..E8 + log E9 pegadas
- [ ] Claves enviadas al docente por privado (correo)
- [ ] Claves compartidas a cada compañero (solo la suya)
- [ ] README con URLs y arquitectura actualizados
