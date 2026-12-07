# Estructura de Roles — Biela Studio

El estudio opera mediante **7 roles especializados** con responsabilidades claras y entregas verificables en Git. Cada juego y cada vídeo atraviesan **gates obligatorios de QA con poder de veto**.

```text
[0. Product Manager] ──► [1. Diseño] ──► [2. Código] + [3. Arte/Sonido] ──► [4. QA Juego (VETO)]
       ▲                                                                              │
       │                                                  ┌── BLOCKED (vuelve a 2/3) ─┴─ APPROVED
       │                                                  │                                 │
       │                                                  │                    [butler push a itch.io]
       │                                                  │                                 │
       │                                                  │                    [5. Marketing / YouTube]
       │                                                  │                                 │
       │                                                  │                    [6. QA YouTube (VETO)]
       │                                                  │                       │                │
       └──── Métricas itch.io + YouTube Analytics ────────┴────────── BLOCKED ────┘    APPROVED ───┴──► [upload_youtube.py]
```

---

## 0. Product Manager (`product-manager`)
- **Misión:** Investigar qué funciona con jugadores reales (en itch.io, juegos web breves y YouTube) y descubrir qué conceptos originales podemos servir que no existan todavía —o que existan, pero aportando una **vuelta de tuerca fresca**— para construir bucles jugables que inviten a jugar una y otra vez.
- **Entregables:**
  - Tesis de retención y diferenciación en cada `games/<slug>/GAME.md` (por qué un desconocido haría clic, por qué jugaría una segunda partida y por qué volvería al día siguiente).
  - Backlog priorizado de experimentos de retención (semilla diaria, micro-objetivos, riesgo-recompensa, formato compartible de puntuación).
  - Retroalimentación post-lanzamiento cruzando métricas de itch.io y comentarios de YouTube para decidir si iterar un juego o lanzar el siguiente.
- **Restricciones:** Nada de clones directos ni *dark patterns* (energía artificial, cajas de botín, notificaciones abusivas). La retención debe nacer de un bucle genuinamente divertido y satisfactorio.

## 1. Diseño (`design-lead`)
- **Misión:** Garantizar que el juego se entienda en menos de 10 segundos y dé ganas de pulsar "otra partida" al terminar.
- **Entregables:**
  - `games/<slug>/GAME.md`: GDD de 1 página (mecánica única, controles, bucle de 2–5 min, curva de dificultad, condición de derrota/victoria, seed diaria si aplica).
  - Criterios de aceptación jugables para QA.
- **Restricciones:** Prohibido añadir mecánicas secundarias innecesarias o tutoriales de texto largo.

## 2. Código (`gameplay-eng`)
- **Misión:** Construir un juego web (HTML5 Canvas / JS vanilla o TypeScript ligero) rápido, estable y reproducible.
- **Entregables:**
  - Código fuente limpio en `games/<slug>/src/`.
  - Build empaquetado listo para navegador e itch.io en `games/<slug>/dist/` (`index.html` autocontenido + `.zip` para `butler`).
  - Hooks mínimos de telemetría local y estado de juego (`window.__BIELA_STATE__`) para que QA pueda auditar sin hackear el juego.
- **Restricciones:** Carga inicial < 1 MB idealmente, 60 FPS en navegador estándar, soporte teclado + ratón (y táctil cuando encaje), cero errores en consola.

## 3. Arte y Sonido (`art-audio`)
- **Misión:** Dar personalidad visual y táctil inolvidable sin copiar estética de ningún juego existente.
- **Entregables:**
  - Dirección artística procedural (paleta, tipografía, partículas, micro-animaciones, *game feel* / *juice*).
  - Audio 100% procedural con Web Audio API (efectos responsivos + paisaje sonoro ligero, con botón de silencio visible).
  - Assets de publicación: portada de itch.io (`630x500`), banner y miniaturas para YouTube.

## 4. QA (`qa-gatekeeper`) — **PODER DE VETO**
- **Misión:** Jugar de verdad a la build candidata como un desconocido exigente y **bloquear la publicación** si algo falla o no es divertido/estable.
- **Qué hace en la práctica:**
  - Arranca el juego empaquetado en un servidor local y lo abre en Chromium real mediante Playwright.
  - Envía inputs reales (clic, teclado, arrastre) durante una sesión completa: inicio → partida activa → puntuación/colisión → fin de partida → reinicio.
  - Verifica ausencia total de errores JS (`pageerror`, `console.error`), FPS mínimos, legibilidad visual en viewport de itch.io (`960x600` o `1280x720`) y responsive básico.
  - Guarda evidencias reales en `games/<slug>/qa/`: capturas de pantalla (`start.png`, `gameplay.png`, `gameover.png`), log de consola y métricas de rendimiento.
- **Entregables:**
  - `games/<slug>/qa/qa-report.md` (análisis legible con evidencias incrustadas).
  - `games/<slug>/qa/qa-verdict.json` con `"status": "APPROVED"` o `"status": "BLOCKED"`.
- **Autoridad:** El script `pipelines/butler/deploy_itch.sh` **se niega a ejecutar `butler push`** si `qa-verdict.json` no está en estado `APPROVED` para el commit exacto de la build.

## 5. Marketing y YouTube (`growth-youtube`)
- **Misión:** Traer jugadores reales (desconocidos) desde YouTube e itch.io y aprender de su comportamiento.
- **Entregables:**
  - Ficha de itch.io (`games/<slug>/marketing/itch-page.md`) incluyendo declaración transparente de uso de IA, tags optimizados y GIFs de gameplay real.
  - Guion, título, descripción y clips del YouTube Short / devlog (`games/<slug>/marketing/youtube-plan.md`).
  - Análisis semanal de métricas (clics, retención, comentarios) para el informe semanal.
- **Restricciones:** Cero spam, cero clickbait engañoso, cero cuentas falsas.

## 6. QA de YouTube (`youtube-qa`) — **PODER DE VETO (TÉCNICO + EDITORIAL)**
- **Misión:** Auditar cada Short (`9:16`) y vídeo (`16:9`) **con el listón real de un canal indie profesional de YouTube**, bloqueando tanto fallos técnicos (encuadre, vibración, audio, aspecto incorrecto) como **calidad amateur** (sensación de PowerPoint, imágenes estáticas largas, `drawtext` tosco, gameplay soso o falta de ritmo/SFX).
- **Qué hace en la práctica:**
  - Ejecuta `pipelines/youtube/qa_video.py` (`YTQA-01..08`: resolución/aspecto exacto, códec/FPS, duración, audio audible, cero cuadrantes muertos, sin pillarbox, contenido activo y sin vibración/jitter).
  - Revisa visualmente los fotogramas clave (`qa-frames/`) y evalúa el nivel de producción frente al estándar de `studio/YOUTUBE_STRATEGY.md` (Sección 6): *motion graphics* reales, cortes ágiles, gameplay con momentos buenos y diseño sonoro trabajado.
  - Si un vídeo parece "hecho con plantillas básicas" o no aguantaría 3 segundos en el feed de YouTube, **emite `BLOCKED`** aunque pase todos los checks técnicos.
- **Entregables:**
  - `games/<slug>/marketing/youtube-qa-verdict.json` (`APPROVED` o `BLOCKED`).
  - Fotogramas auditados en `games/<slug>/marketing/assets/qa-frames/`.
- **Autoridad:** `pipelines/youtube/upload_youtube.py` **se niega a subir ningún vídeo** sin un veredicto `APPROVED` que coincida exactamente con el archivo `.mp4`.
