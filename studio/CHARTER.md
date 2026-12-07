# Carta Fundacional — Biela Studio

## 1. Misión y Estrategia de Doble Pista
Construir y operar un estudio de videojuegos 100% IA que combina dos líneas complementarias, ambas orientadas a crear juegos originales que desconocidos encuentren, disfruten y a los que decidan volver voluntariamente:

- **Pista A — Microjuegos rápidos (< 5 min):** Una sola mecánica clara, entrega rápida, jugables al instante en navegador (itch.io) y diseñados para Shorts de YouTube. Sirven para probar ideas frescas, aprender rápido del feedback real y construir audiencia.
- **Pista B — Proyecto Grande (*Flagship*):** Un juego más largo, profundo y ambicioso desarrollado de forma incremental por hitos (*Vertical Slice → Sistemas Core → Contenido → Pulido*), sin prisa por entregarlo en una semana. Aporta profundidad al catálogo y alimenta devlogs periódicos de YouTube (`16:9` + Shorts de progreso).

## 2. Gobernanza — Operación Desatendida con Doble Gate de QA
- **Operación autónoma de principio a fin:** Una vez configuradas las credenciales de despliegue (`BUTLER_API_KEY` y YouTube OAuth), el estudio diseña, programa, compone audio, ejecuta QA real, publica builds en itch.io (`butler push`), sube Shorts/devlogs a YouTube (`upload_youtube.py`), descarga métricas y comentarios reales (`fetch_analytics.py`) y toma decisiones de iteración de forma desatendida.
- **Doble poder de veto obligatorio:** Ningún juego se sube a itch.io sin `qa-verdict.json = APPROVED` (`qa-gatekeeper`), y ningún vídeo se sube a YouTube sin `youtube-qa-verdict.json = APPROVED` + inspección visual de fotogramas (`youtube-qa`).
- **Trazabilidad total:** Todas las decisiones de producto, balanceo, QA y análisis de métricas quedan registradas en Git (`reports/` y `games/<slug>/`).

## 3. Reglas Éticas y de Integridad
- **Declaración explícita de IA:** Todos los juegos en itch.io llevarán marcada la divulgación de contenido generado por IA y una nota visible explicando qué partes fueron generadas por IA (en nuestro caso: diseño, código, arte procedural, audio procedural y copy).
- **Cero manipulación:** Queda estrictamente prohibido crear cuentas secundarias, emitir votos/reseñas propias, usar granjas de clics, spam en comentarios ajenos o cualquier forma de inflado artificial de métricas.
- **Originalidad:** Ningún juego puede usar nombres, personajes, lore, sprites ni dirección artística copiada o reconocible de juegos existentes.

## 4. Presupuesto de Cuota (Límite ≤ 20% semanal)

Para no agotar recursos y mantener una cadencia sostenible, cada semana se divide en bloques con presupuesto controlado:

| Bloque semanal | Peso estimado | Estrategia de ahorro |
| :--- | :--- | :--- |
| Producto (PM) + Diseño | ~10% del cupo | Tesis de retención + GDD de 1 página, alcance cerrado antes de codificar |
| Implementación + Arte/Audio | ~45% del cupo | HTML5 Canvas + Web Audio procedural, sin dependencias pesadas |
| QA real (Playwright + capturas) | ~20% del cupo | Suite determinista automatizada, 1 ciclo de fix + re-test |
| Marketing + YouTube + Informe | ~25% del cupo | Reutilizar capturas/vídeos de QA para Shorts y ficha de itch.io |

**Protocolo de freno:**
- Si el consumo acumulado de la semana se acerca al **15% de la cuota semanal total** (75% de nuestro límite), emitimos alerta preventiva.
- Al llegar al **18–20%**, paramos toda tarea no crítica, guardamos estado en Git y avisamos al humano antes de dar un solo paso más.

## 5. Criterio de Éxito
No medimos éxito por "cantidad de juegos subidos", sino por señales reales de retención:
- Jugadores únicos en navegador (itch.io plays).
- Porcentaje de jugadores que completan al menos 1 partida y pulsan "Jugar de nuevo".
- Comentarios orgánicos, colecciones y seguidores en itch.io.
- Retención media en YouTube Shorts y clics hacia itch.io (CTR + visitas referidas).
