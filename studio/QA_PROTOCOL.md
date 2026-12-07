# Protocolo de QA Real (Gatekeeper con Poder de Veto)

En Biela Studio, **QA no lee código para imaginar si funciona: QA abre la build compilada en un navegador real y la juega**.

## 1. Herramientas de ejecución
- Servidor HTTP local sirviendo exactamente `games/<slug>/dist/` (la misma build que se subirá a itch.io).
- **Playwright + Chromium** con viewport estándar de itch.io (`960x600`) y verificación secundaria responsive (`390x844` móvil si aplica).

## 2. Pruebas obligatorias antes de poder aprobar

| ID | Prueba | Criterio de aprobado | Severidad |
| :--- | :--- | :--- | :--- |
| `QA-01` | Carga limpia | Carga en < 2 s, 0 errores `console.error`, 0 `pageerror`, 0 peticiones 404 | Bloqueante |
| `QA-02` | Inicio real | El juego arranca con input real (clic/tecla) y pasa del título a partida activa | Bloqueante |
| `QA-03` | Jugabilidad real | QA ejecuta una secuencia real de inputs (≥ 15 s de partida activa), verifica cambio de estado, física/colisiones y variación de puntuación | Bloqueante |
| `QA-04` | Fin de partida y reinicio | Se alcanza estado de fin de partida (`game over` o fin de tiempo) y pulsar "Jugar de nuevo" resetea puntuación, entidades y temporizador limpiamente | Bloqueante |
| `QA-05` | Rendimiento | Frame time estable (≥ 50 FPS medios en Chromium headless/software o sin bloqueos de > 100 ms) | Bloqueante |
| `QA-06` | Evidencia visual | Se generan e inspeccionan capturas reales: `01-title.png`, `02-gameplay.png`, `03-action.png`, `04-gameover.png` sin solapamientos de texto ni canvas en blanco | Bloqueante |
| `QA-07` | Audio y mute | Existe control visible de silencio y no hay excepciones de `AudioContext` antes de interacción | Bloqueante |
| `QA-08` | Regla de < 5 min | La duración máxima de una partida está acotada a menos de 5 minutos | Bloqueante |

## 3. Regla de bloqueo
Si **cualquier prueba Bloqueante falla**, QA:
1. Escribe `"status": "BLOCKED"` en `games/<slug>/qa/qa-verdict.json`.
2. Adjunta capturas, logs y pasos de reproducción en `games/<slug>/qa/qa-report.md`.
3. Devuelve el ticket a `gameplay-eng` / `art-audio`.
4. `pipelines/butler/deploy_itch.sh` rechaza automáticamente cualquier intento de publicación.
