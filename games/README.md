# Catálogo de Juegos — Biela Studio

Cada juego vive en su propia carpeta `games/<slug>/` con esta estructura obligatoria para que tanto el equipo como cualquier investigador pueda auditar código fuente, ejecutable, pruebas reales de QA y materiales de marketing:

```text
games/<slug>/
├── GAME.md                  # GDD de 1 página (mecánica única, controles, bucle < 5 min)
├── src/                     # Código fuente completo (HTML/JS/CSS, audio/arte procedural)
├── dist/                    # Ejecutable web listo para itch.io (index.html + bundle .zip)
├── qa/                      # Evidencias reales de QA (Playwright)
│   ├── qa-verdict.json      # Veredicto formal: APPROVED o BLOCKED (leído por deploy_itch.sh)
│   ├── qa-report.md         # Informe con hallazgos, FPS, errores de consola y decisiones
│   ├── test_play.mjs        # Script automatizado que jugó la partida real
│   └── screenshots/         # Capturas reales (01-title.png, 02-gameplay.png, 04-gameover.png)
└── marketing/               # Materiales para itch.io y YouTube (aprobación humana en Fase 1)
    ├── itch-page.md         # Copy de la página + tags + declaración obligatoria de IA
    ├── youtube-plan.md      # Guion, título, descripción, UTM y clips del Short/devlog
    └── assets/              # Portada (630x500), GIFs y miniaturas
```

## Juegos publicados / en producción

| Juego | Slug | Estado | Mecánica | Duración |
| :--- | :--- | :--- | :--- | :--- |
| **Péndulo de Sal** (*Salt Pendulum*) | [`pendulo-de-sal`](pendulo-de-sal/GAME.md) | `QA APPROVED` (v0.1.0 — listo para publicación Fase 1) | 1 botón: acortar/alargar hilo de un péndulo | ≤ 3 min (180 s) |
