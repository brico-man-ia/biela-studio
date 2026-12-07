# Informe de QA — Péndulo de Sal (`v0.1.0`)

- **Veredicto:** `APPROVED`
- **Fecha de prueba:** `2026-12-07T19:35:33Z`
- **Entorno real:** Chromium (Playwright), viewports `960×600` (itch.io) y `390×844` (móvil).
- **Script ejecutado:** [`test_play.py`](test_play.py) sobre la build final [`../dist/index.html`](../dist/index.html) (`43.6 KB`).

## Resultados de pruebas bloqueantes

| ID | Prueba | Estado | Evidencia / Métrica |
| :--- | :--- | :--- | :--- |
| `QA-01` | Carga limpia | PASS | `< 2 s`, `0` console errors, `0` page errors, `0` 404 |
| `QA-02` | Inicio real | PASS | Arranque por clic real en `#btn-start` → `screen="playing"` |
| `QA-03` | Jugabilidad real | PASS | Input real de `Space` (mantener/soltar): radio varió de `0.18` a `0.725`, recolectó cristales y puntuó (alcanzó `7.700 pts`, `×7` racha, `20` cristales en la partida completa) |
| `QA-04` | Fin de partida y reinicio | PASS | Alcanzó `gameover` genuino por 3 grietas y reinició limpiamente (`score=0`, `integrity=3`, `timeRemaining > 175s`) |
| `QA-05` | Rendimiento | PASS | **59.7 FPS medios** en Chromium headless |
| `QA-06` | Evidencia visual | PASS | 5 capturas inspeccionadas manualmente; sin texto cortado ni solapamientos en escritorio ni móvil |
| `QA-07` | Audio y mute | PASS | Botón visible `Audio: ON/OFF [M]`, toggle limpio, `0` excepciones de `AudioContext` |
| `QA-08` | Regla < 5 min | PASS | Duración estrictamente acotada a `180 s` (3:00) |

## Evidencias visuales

- Pantalla inicial (`960×600`): [`screenshots/01-title.png`](screenshots/01-title.png)
- Partida activa (`960×600`): [`screenshots/02-gameplay.png`](screenshots/02-gameplay.png)
- Acción intermedia (`960×600`): [`screenshots/03-action.png`](screenshots/03-action.png)
- Fin de partida (`960×600`): [`screenshots/04-gameover.png`](screenshots/04-gameover.png)
- Responsive móvil (`390×844`): [`screenshots/05-mobile.png`](screenshots/05-mobile.png)

## Conclusión de QA
Build **APROBADA** para pasar a aprobación humana (Fase 1) y despliegue en itch.io mediante `pipelines/butler/deploy_itch.sh`.
