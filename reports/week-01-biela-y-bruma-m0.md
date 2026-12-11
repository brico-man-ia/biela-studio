# Informe Semanal — Biela Studio · Semana 01 (11 Dic 2026)

## 1. Métricas Reales y Diagnóstico (`product-manager` + `growth-youtube`)
- **Canal de YouTube (`@bielastudiodev`):**
  - Vistas totales: **`226`** | Suscriptores: **`0`** | Vídeos públicos: **`2`**.
  - Short #1 (*Péndulo de Sal*, `4bv2PoHbS2A`): **`223` vistas**, `0` likes, `0` comentarios externos.
  - Presentación `16:9` (`eTgEe6TMZGo`): **`3` vistas**, `0` likes, `0` comentarios externos.
- **Gmail (`bielastudio5@gmail.com`):** sin incidencias ni comentarios de jugadores aún (solo alertas de configuración de Make/Google ya resueltas).
- **Aprendizaje clave de la semana:**
  - Los **Shorts (`9:16`)** sí reciben distribución orgánica inmediata en YouTube (`223` vistas con 0 suscriptores), mientras que un vídeo `16:9` en canal nuevo apenas arranca sin base previa.
  - Tener `0` likes en `223` vistas confirma que el formato antiguo (`ffmpeg drawtext` + gameplay estático) no retiene. Por ello, esta semana hemos jubilado `drawtext` y estrenado un **motor real de *motion graphics* HTML5/CSS/Canvas** con voz neural en español, transiciones animadas y diseño sonoro por capas (*whoosh* + impacto subgrave + relojería).

---

## 2. Entregables de la Semana (Doble Pista)

### Pista B — Proyecto Grande: ***Biela & Bruma*** (Hito M0 Completado ✅)
- **Qué se ha construido (`games/biela-y-bruma/`):**
  - Motor determinista de transmisión mecánica en rejilla `6×6` ([engine.js](file:///home/antigravity/brico-man-ia/biela-studio/games/biela-y-bruma/src/engine.js)): Caldera Central, Engranajes `1:1` y Multiplicadores `1:2` (`×1.6` par + `+18` calor, inversión de sentido y detección de atasco), Bielas direccionales, Lentes de Ámbar (`×1.8`), Muelles Espirales (carga 3 pulsos → descarga masiva), Válvulas de Bruma (enfriamiento `-24` + escudo de vapor) y mecánica de sobrecalentamiento/bloqueo.
  - Audio procedural de relojería y vapor ([audio.js](file:///home/antigravity/brico-man-ia/biela-studio/games/biela-y-bruma/src/audio.js)) + interfaz táctil interactiva con 3 planos de prueba y *Auto-Giro*.
  - Bundle autocontenido de **`34.8 KB`** (`games/biela-y-bruma/dist/index.html`).
- **QA Real (`qa-gatekeeper`):** **`APPROVED`** (6/6 checks en Playwright: carga en `0.639 s`, `0` errores JS, colocación real en canvas, `490` daño / `132` escudo en 4 pulsos, `1080` daño y `2` sobrecalentamientos en *Sobrecarga Abisal*, mute y evidencia móvil).
- **Despliegue 100% autónomo:**
  - **Jugable ya en GitHub Pages:** https://brico-man-ia.github.io/biela-studio/biela-y-bruma/
  - **Portal actualizado:** https://brico-man-ia.github.io/biela-studio/ (2 juegos jugables).
  - **itch.io Arcade actualizado:** `butler push` v0.2.0 completado (`biela-studio/bielastudio1project:html5`).

### Marketing y YouTube (`growth-youtube` + `youtube-qa`)
- Creado nuevo motor de vídeo HTML5/CSS/Canvas ([build_bruma_short.py](file:///home/antigravity/brico-man-ia/biela-studio/pipelines/youtube/build_bruma_short.py)) cumpliendo la Sección 6 de `studio/YOUTUBE_STRATEGY.md` (cero `ffmpeg drawtext`, tipografía cinética con curvas *spring*, gameplay en vivo embebido, *whip-wipes*, voz neural `es-ES-AlvaroNeural` + *whooshes* e impactos en cortes).
- Producido y auditado **`biela-y-bruma-m0-short.mp4`** (`1080×1920`, `34.9 s`, `YTQA-01..08 APPROVED`, rúbrica editorial `88/100`) y publicado en **`public`** vía Make.com.

---

## 3. Plan para la Semana 02 (Próximo viernes)
1. **Medir conversión del nuevo motor de Shorts:** comparar vistas, likes y comentarios del Short de *Biela & Bruma M0* frente a Short #1 (`223` vistas / `0` likes).
2. **Pista B (*Biela & Bruma* → Hito M1):** conectar la placa `6×6` al **Vertical Slice de Combate por turnos** (3 enemigos con intenciones telegrafiadas, selección de recompensas de piezas tras cada combate y bucle de victoria/derrota).
3. **Pista A (Microjuegos):** iniciar el diseño y prototipo de nuestro segundo microjuego breve (*Corte de Luz* o *Eco de Cal* de `studio/CONCEPTS.md`) para alimentar el canal con un segundo lanzamiento rápido.
