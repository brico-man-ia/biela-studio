# Péndulo de Sal (*Salt Pendulum*) — Producto y Diseño

- **Slug:** `pendulo-de-sal`
- **Versión objetivo:** `0.1.0`
- **Duración de partida:** Máximo **180 segundos (3:00)** — cumple estrictamente < 5 min.
- **Plataforma:** Web HTML5 (PC teclado/ratón + móvil táctil), jugable en navegador en itch.io.

---

## 1. Tesis del Product Manager (`product-manager`)

### Qué funciona en juegos web breves (y qué está saturado)
- **Qué engancha a desconocidos en itch.io y YouTube Shorts:**
  - Controles de **1 solo botón** que se entienden mirando 2 segundos de gameplay sin leer tutoriales.
  - Física analógica con inercia real (donde equivocarte se siente "culpa mía, casi lo logro" y dispara el impulso de *"una más"*).
  - Retos diarios deterministas con puntuación compartible en comentarios.
- **Qué está saturado (y evitamos):**
  - Estética genérica de "círculos neón sobre fondo negro" con muerte súbita al primer roce.
  - Partidas sin arco de cierre (endless infinito que se vuelve monótono tras 2 minutos).

### Nuestra vuelta de tuerca fresca
1. **Estética táctil de cerámica y taller:** Plato giratorio de porcelana marfil, pesa de latón cepillado, sal mineral luminosa y grietas de tinta carbón. Destaca al instante en un feed lleno de neón.
2. **Conservación del momento angular como palanca de riesgo-recompensa:** Acortar el hilo no solo cambia tu radio, también **acelera tu órbita**; soltarlo te expande y te da barrido ancho y más pausado. Con un solo botón controlas radio *y* cadencia.
3. **Bucle de retención en 3 capas:**
   - *Micro-bucle (segundos):* Encadenar cristales en arcos armónicos sube el multiplicador (`x1` → `x8`) y hace ascender la escala pentatónica de cuencos de vidrio.
   - *Medio-bucle (3 minutos):* 3 sellos de porcelana (un fallo duele porque rompe la racha y agrieta un sello, pero no corta la partida de golpe). Tres fases de intensidad (Calma → Corriente → Clímax mineral) hasta el cierre exacto a los 180 s.
   - *Macro-bucle (volver mañana):* **Semilla Diaria determinista (`YYYY-MM-DD`)** idéntica para todos los jugadores + botón de copiar resumen para picarse en los comentarios de itch.io y YouTube, junto a un **Modo Libre** para practicar.

---

## 2. Game Design Document (`design-lead`)

### Mecánica única
- **Input:** Mantener pulsado `ESPACIO`, clic izquierdo o tocar la pantalla **recoge el hilo** (radio menor, velocidad angular mayor). Soltar **extiende el hilo** por inercia centrífuga (radio mayor, velocidad angular menor).
- **Teclas auxiliares:** `M` silencia/activa audio, `R` reinicia al instante tras acabar.

### Entidades en el plato giratorio
1. **Pesa de latón (jugador):** Orbita alrededor del pivote central entre `R_min` (18% del radio del plato) y `R_max` (88% del radio del plato). Deja una estela mineral cuya intensidad refleja el multiplicador actual.
2. **Cristales de Sal (objetivo principal):** Brotan en arcos de 3 a 5 cristales a radios coherentes. Recogerlos suma `100 × multiplicador` puntos y recarga el medidor de resonancia.
3. **Cristal Ámbar (riesgo-recompensa):** Aparece periódicamente cerca del borde o próximo a una grieta. Vale `300 × multiplicador` puntos y restaura resonancia completa.
4. **Grietas de porcelana (peligro justo):** Primero se **telegrafían durante 1.2 s** como una línea fina pulsante (inofensiva) antes de abrirse. Tocar una grieta abierta rompe el multiplicador (`x1`), consume **1 de los 3 sellos de porcelana** y otorga 1.1 s de invulnerabilidad breve para evitar doble golpe injusto.

### Curva de 180 segundos
- **0:00 – 0:45 (Fase I — Pulso):** Arcos limpios, pocas grietas lentas. El jugador interioriza la física en 10 segundos.
- **0:45 – 1:45 (Fase II — Tensión):** Alternancia rápida entre radios internos y externos, cristales ámbar y grietas que exigen cambiar de carril.
- **1:45 – 3:00 (Fase III — Resonancia):** Mayor densidad de arcos y grietas bien espaciadas; oportunidad de batir récords con `x6`–`x8`.
- **Fin de partida:** Al agotarse los **180 s** (victoria completa: *"Plato Completado"*) o al perder los **3 sellos** (*"Porcelana Quebrada"*).

### Criterios de aceptación para QA (`qa-gatekeeper`)
- `QA-01`: Carga en `< 2 s`, 0 errores de consola o página.
- `QA-02`: Arranque real desde pantalla inicial con clic o `Espacio`.
- `QA-03`: Durante ≥ 15 s de inputs reales (pulsar/soltar), cambia el radio de la pesa, se recolectan cristales y aumenta la puntuación.
- `QA-04`: Al llegar a fin de partida (por 0 sellos o fin de tiempo), muestra pantalla final con puntuación, botón de copiar resultado y reinicio limpio con reset total.
- `QA-05`: Rendimiento fluido sin bloqueos.
- `QA-06`: Capturas reales verificadas en `960x600` (itch.io) y `390x844` (móvil) sin texto cortado ni canvas vacío.
- `QA-07`: Botón de mute visible y `AudioContext` seguro tras gesto de usuario.
- `QA-08`: Duración máxima estrictamente acotada a 180 s (< 5 min).
