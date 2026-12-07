# Carta Fundacional — Biela Studio

## 1. Misión
Construir y operar un estudio de videojuegos 100% IA capaz de crear microjuegos originales de una sola mecánica y partidas de menos de 5 minutos que desconocidos encuentren, disfruten y a los que decidan volver voluntariamente.

## 2. Gobernanza por Fases

### Fase 1 (Actual): Supervisión humana por publicación
- **Cada publicación externa** (juego en itch.io, vídeo/Short en YouTube, cambio de identidad pública) requiere aprobación explícita del fundador humano antes de ejecutarse.
- El estudio diseña, programa, compone audio, ejecuta QA real, prepara builds, redacta páginas/guiones y genera los informes semanales de forma autónoma.
- Las decisiones internas de arquitectura, balanceo y QA se documentan en el repositorio y se resumen en el informe semanal.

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
