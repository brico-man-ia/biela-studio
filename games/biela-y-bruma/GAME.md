# Biela & Bruma — Proyecto Grande (*Flagship* · Pista B)

- **Slug:** `biela-y-bruma`
- **Pista:** Pista B — Proyecto Grande (desarrollo incremental por hitos, sin prisa de entrega semanal)
- **Género:** Roguelite táctico por turnos + construcción física de autómatas en rejilla (*mechanical grid-builder*)
- **Plataforma:** Web HTML5 (jugable en navegador en itch.io) + empaquetable para escritorio
- **Duración de expedición objetivo:** 25–45 minutos por incursión, con metaevolución del taller entre partidas

---

## 1. Tesis del Product Manager (`product-manager`)
- **Qué lo hace único:** En la mayoría de *roguelites* de inventario/sinergias, las piezas solo aplican bonificadores pasivos abstractos ("+2 al vecino"). En **Biela & Bruma**, la placa interna de tu autómata es un **mecanismo real**: un eje motor gira a X RPM, transmite par a través de **engranajes** (que invierten sentido y cambian relación de transmisión), **bielas** (que convierten giro en empuje lineal por turnos), **muelles** (que acumulan carga y disparan descargas masivas cada N turnos) y **válvulas de vapor** (que enfrían o sobrecargan).
- **Por qué engancha y genera YouTube orgánico:**
  - *Visualmente hipnótico:* Ver girar tu propia máquina por dentro mientras ejecuta su turno en combate se entiende al instante y genera momentos *"mira esta locura de 9 piezas que acaba de destrozar al jefe"*.
  - *Desarrollo modular ideal para devlogs:* Cada hito (motor de engranajes → combate táctico → nuevas piezas y jefes → progresión del taller) produce una demo jugable en itch.io y un micro-devlog real para YouTube.

---

## 2. Núcleo de Diseño (`design-lead`)

### Las dos pantallas del bucle
1. **La Placa del Autómata (Taller / Rejilla 6×6):**
   - Empiezas con una **Caldera Central** que genera `1 pulso de giro` por turno.
   - Colocas, rotas y conectas piezas en la rejilla:
     - **Engranaje de Latón:** Transmite el giro a adyacentes (invierte dirección; versiones 1:2 multiplican velocidad pero generan calor).
     - **Biela de Émbolo:** Al recibir giro, dispara un ataque físico o escudo en la dirección que apunta.
     - **Muelle Espiral:** Almacena hasta 3 cargas de giro y libera una ráfaga potente cuando se llena.
     - **Válvula de Bruma:** Disipa calor adyacente y convierte exceso de presión en escudo de vapor.
     - **Lente de Ámbar:** Amplifica cualquier disparo que atraviese su eje.
   - **Riesgo-recompensa (Calor / Sobrecarga):** Encadenar demasiados engranajes rápidos multiplica tu daño, pero si una pieza supera su límite de calor, se **bloquea 1 turno** (o estalla con daño en área si tienes el módulo de sobrepresión).
2. **La Expedición por la Bruma (Combate táctico por turnos):**
   - Mapa ramificado de nodos (Combate, Taller de Chatarrero, Faro de Calibración, Evento de Bruma, Jefe de Sector).
   - Los enemigos (constructos errantes y guardianes mecánicos) **telegrafían su intención** con claridad para que puedas reconfigurar piezas entre combates o activar tu válvula de sobrecarga en el turno justo.

---

## 3. Hoja de Ruta Incremental (Hitos)

| Hito | Alcance concreto | Entregable verificable |
| :--- | :--- | :--- |
| **M0 — Motor Mecánico (Próximo)** | Simulador determinista de rejilla 6×6: caldera, engranajes, bielas, muelles, válvulas, propagación de giro/calor y animación visual fluida en Canvas + Web Audio de relojería. | Prototipo jugable *sandbox* en `games/biela-y-bruma/` + tests de física/QA. |
| **M1 — Vertical Slice de Combate** | Conectar la placa del autómata a 3 combates por turnos con intenciones enemigas, recompensas de piezas y pantalla de derrota/victoria. | Demo v0.1 jugable en itch.io + Devlog #1 en YouTube. |
| **M2 — Expedición Completa** | Mapa de 3 sectores, ~25 piezas con sinergias, 2 jefes mecánicos, guardado local y eventos de taller. | Beta abierta v0.5 en itch.io + análisis de telemetría/feedback real. |
| **M3 — Pulido y Lanzamiento 1.0** | Balanceo guiado por métricas, logros/semillas diarias de expedición, accesibilidad y banda sonora procedural completa. | Release v1.0. |
