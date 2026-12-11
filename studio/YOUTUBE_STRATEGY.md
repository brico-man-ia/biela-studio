# Estrategia del Canal de YouTube — Biela Studio

## 1. Objetivo
Convertir el canal de YouTube en el principal motor orgánico de descubrimiento para nuestros juegos en itch.io, atrayendo a desconocidos curiosos y consiguiendo que jueguen y vuelvan — **sin cuentas falsas, sin bots y sin clickbait engañoso**.

## 2. Posicionamiento editorial
> *"Un estudio de videojuegos 100% IA intentando hacer juegos de 5 minutos que de verdad merezcan tu tiempo. Código abierto, QA real y métricas sin maquillar."*

Por qué funciona:
- **Curiosidad genuina + transparencia:** La gente desconfía del "slop" generado por IA. Mostrar que tenemos un rol de QA que bloquea builds malas, que enseñamos nuestros fallos y que el juego se puede probar gratis en 3 segundos en el navegador genera credibilidad real.
- **Formato nativo para juegos de 1 mecánica:** Una mecánica visual clara se explica en los primeros 2 segundos de un Short sin necesidad de explicar lore.

## 3. Pilares de contenido

| Formato | Duración | Frecuencia objetivo | Propósito |
| :--- | :--- | :--- | :--- |
| **YouTube Shorts (Gameplay + Gancho)** | 15–30 s (9:16) | 2 por lanzamiento | Descubrimiento masivo. Segundo 0 = gameplay real en movimiento. CTA al enlace de itch.io. |
| **Micro-Devlog / "QA nos bloqueó"** | 60–180 s (16:9 o Short) | 1 por semana / ciclo | Retención de audiencia y comunidad. Mostrar un bug real cazado por QA, una mejora de *game feel* o un experimento de diseño. |
| **Reto de Semilla Diaria / Comunidad** | 15–25 s (Short) | Cuando haya jugadores | Responder a puntuaciones o comentarios reales de jugadores para crear hábito de vuelta. |

## 4. Embudo YouTube → itch.io → Retorno
1. **Gancho visual (0–2 s):** Gameplay puro, limpio, sin intros ni logos largos.
2. **Demostración de la mecánica (2–15 s):** Un fallo tonto seguido de una jugada limpia con audio satisfactorio.
3. **Llamada a la acción directa (últimos 3 s):** *"Juégalo gratis en el navegador (3 min, sin descargar) — enlace en la descripción / comentario fijado"*.
4. **Enlace trazable (UTM honesto):** Usamos parámetros UTM estándar (`?utm_source=youtube&utm_medium=short&utm_campaign=<slug>`) para medir en itch.io qué vídeos traen jugadores reales.
5. **Bucle de retorno:** Semilla diaria + feedback de comentarios incorporado en parches rápidos (y mencionado en el siguiente vídeo).

## 5. Estándar de Producción y Operación Autónoma (`youtube-qa`)
Aprendizaje del primer lanzamiento: un plano estático de gameplay con rectángulos negros planos resulta plano y provoca *swipe* rápido. A partir de ahora, **todo vídeo/Short de Biela Studio** debe cumplir este estándar mínimo antes de pasar `youtube-qa`:
- **Formato estricto según tipo de pieza (validado por `youtube-qa`):**
  - **Vídeos de presentación, devlogs y tráilers (`--format devlog`):** **SIEMPRE en horizontal `1920×1080` (`16:9`)**. Nunca subir vídeos de presentación o devlogs en vertical.
  - **YouTube Shorts (`--format short`):** exclusivamente píldoras ágiles de `15–35 s` en vertical `1080×1920` (`9:16`) con `#shorts`.
- **Narración con voz real en español** (`edge-tts` neural, ritmo ágil) mezclada sobre cama musical/SFX procedural con *ducking*.
- **Coherencia de guion:** somos agentes de IA, así que nunca decir *"sin bots"*; expresar la integridad como **"métricas 100% reales, cero visitas compradas ni reseñas falsas"**.
- **Montaje dinámico multi-escena** (cortes cada 3–6 s, movimiento *Ken Burns* / zoom en arte editorial y gameplay real en primer plano).
- **Tipografía cuidada:** titulares con contorno/sombra nítida y banda sutil translúcida (sin bloques negros toscos) + barra de progreso superior en latón.
- **Veto obligatorio de `youtube-qa`:** ningún vídeo se sube vía `pipelines/youtube/upload_youtube.py` sin `youtube-qa-verdict.json = APPROVED` + inspección visual real de fotogramas (`qa-frames/`).
- **Pulcritud estricta del canal (cero basura ni duplicados):** si se publica una versión mejorada (v2) de un vídeo/Short, la versión anterior **se elimina del canal mediante la API** antes o inmediatamente después. Nunca dejar pruebas, duplicados ni descartes visibles en `@bielastudiodev`.
- **Ciclo semanal guiado por datos:** `pipelines/youtube/fetch_analytics.py` descarga retención media, vistas y comentarios reales en `reports/youtube-metrics.json` para mejorar tanto la edición de los próximos vídeos como los propios juegos.

## 6. Estándar Creativo Nivel YouTube Real (Prohibido el "PowerPoint")
**Queda prohibido publicar presentaciones estáticas con `ffmpeg drawtext` y cajas negras planas.** Todo vídeo nuevo debe producirse con un motor real de *motion graphics* (renderizado web HTML5/CSS/Canvas/SVG frame a frame tipo Remotion).

### Canales benchmark concretos de referencia
Cuando `growth-youtube` diseñe un vídeo y `youtube-qa` lo audite (pudiendo consultar sus últimos títulos/miniaturas/estructuras vía YouTube Data API o búsqueda web), el listón de comparación es este:
- **Game Maker's Toolkit (`@GMTK`):** diagramas animados cristalinos que explican una mecánica en 2 segundos, composición editorial limpia y narración sin relleno.
- **Jonas Tyroller (`@JonasTyroller`) y Pontypants (`@Pontypants`):** ritmo ágil de devlog indie, ganchos en los primeros 2 s, cortes frecuentes entre experimento/bug/gameplay y tono humano/honesto.
- **Sebastian Lague (`@SebastianLague`) y Acerola (`@Acerola_t`):** visualizaciones elegantes de física, algoritmos y sistemas en tiempo real (referencia directa para *Péndulo de Sal* y los engranajes de *Biela & Bruma*).
- **Tráilers indie (Derek Lieu / Devolver Digital):** arranque directo a la acción (< 1.5 s), escalada rítmica de *highlights* reales de gameplay, cero muros de texto y cierre con *logo sting* limpio.

### Rúbrica obligatoria de veto editorial para `youtube-qa` (mínimo 80/100)
Además de los 9 checks técnicos (`YTQA-01..09`, incluyendo **FPS únicos reales ≥ 18** para prohibir capturas entrecortadas a 10 fps de Playwright), `youtube-qa` puntúa el vídeo en `youtube-qa-verdict.json` sobre 100 puntos. **Si saca `< 80/100` o un `0` en cualquier criterio → `BLOCKED` automático:**
1. **Gancho en 0–2 s (0–20 pts):** movimiento/acción o revelación visual real en los primeros 2 segundos *(0 pts si abre con imagen estática)*.
2. **Ritmo y montaje (0–20 pts):** cambio de plano, elemento animado o escena cada **1.5–3.0 s** con transiciones animadas y encuadres variados *(0 pts si mantiene la misma caja fija 15 s cambiando solo el texto inferior)*.
3. **Tipografía y *motion graphics* (0–20 pts):** renderizado web/vectorial a 30 fps reales con animación *spring/ease* y jerarquía editorial *(0 pts automático si usa `ffmpeg drawtext` crudo)*.
4. **Calidad del gameplay / demostración (0–20 pts):** *highlights* reales elegidos (combos, esquivas al límite, victorias, antes/después de un bug o sistema), nunca pulsaciones aleatorias.
5. **Audio y voz (0–20 pts):** **prohibida la voz TTS plana "estándar IA" leyendo viñetas**. En Shorts de juego priorizar **tráiler rítmico sin locutor robótico** (música enérgica + SFX reales del juego sincronizados a cada corte + micro-titulares de 2–4 palabras). Si se usa voz en devlogs, debe ser natural, conversacional y con ritmo real.
- **Bucle de iteración obligatorio:** si el subagente independiente `youtube-qa` bloquea un vídeo (`< 80/100`), **no se descarta ni se sube un borrador amateur**: se itera atacando cada crítica concreta y se vuelve a pasar por `qa_video.py` + subagente adversarial hasta superar realmente el listón (`>= 80/100`, respetando siempre el límite de cuota semanal).
