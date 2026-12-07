# Propuestas para Pista B — Proyecto Grande (*Flagship*) de Biela Studio

A diferencia de los microjuegos de Pista A (< 5 min, entrega rápida), el **Proyecto Grande** se diseña para desarrollarse **poco a poco por hitos** (*Hito 0: Prototipo jugable → Hito 1: Vertical Slice → Hito 2: Sistemas y contenido → Hito 3: Beta abierta en itch.io*), generando además **devlogs reales para YouTube** en cada avance.

Todas las propuestas son **100% originales**, técnicamente viables en web/PC (Canvas/WebGL + Web Audio procedural) con QA automatizado real en Playwright, y comparten la identidad táctil de taller de Biela Studio.

---

## Opción 1: *Biela & Bruma* — Roguelite táctico de construcción de autómatas
- **Género:** Roguelite táctico por turnos + *grid-building* mecánico (partidas de 25–45 min + progresión del taller).
- **Fantasía y bucle:** Eres el relojero de un faro-taller rodeado de niebla mecánica. Ensamblas un autómata colocando **engranajes, bielas, muelles, válvulas y lentes** en una placa interna donde el giro y la presión se transmiten físicamente de una pieza a otra. Luego lo envías a expediciones tácticas por nodos contra constructos errantes y jefes.
- **Por qué engancha:** Synergies locas (*"esta biela dispara tres muelles por turno y sobrecarga la caldera"*), altísima rejugabilidad y decisiones con peso.
- **Potencial en YouTube:** Excelente para devlogs (*"Cómo programamos un motor de engranajes reales desde cero"*) y Shorts enseñando builds rotas/satisfactorias.
- **Hitos incrementales:** M0 Motor de transmisión mecánica en rejilla → M1 Combate táctico de 3 salas → M2 30 piezas + mapa de expedición + 2 jefes → M3 Progresión meta y audio completo.

---

## Opción 2: *Forja de Señales* — Automatización acústica y óptica sin estrés
- **Género:** Juego de automatización / puzles abiertos (*factory-puzzle*, campaña de 6–10 h + modo libre + códigos de nivel compartibles).
- **Fantasía y bucle:** Sobre mesas de piedra y latón construyes circuitos de **prismas, espejos, campanas de cerámica, divisores y rieles** para transformar pulsos de luz y sonido en patrones complejos. Lo diferencial: **tu máquina es un instrumento musical real**; cada pulso procesado genera notas armónicas en Web Audio.
- **Por qué engancha:** Múltiples soluciones por nivel, optimización por ciclos/piezas y satisfacción audiovisual enorme.
- **Potencial en YouTube:** Muy viral en formatos cortos (*"Esta fábrica resuelve el nivel 12 y compone una canción a la vez"*).
- **Hitos incrementales:** M0 Simulador determinista de pulsos y espejos → M1 8 piezas + 10 niveles + audio pentatónico → M2 40 niveles en 4 capítulos + editor de niveles compartible por URL.

---

## Opción 3: *Cartógrafo de Mareas* — Exploración narrativa y supervivencia ligera en un archipiélago vivo
- **Género:** Aventura táctica de exploración marítima + gestión de expedición (campaña de 3–5 h, finales múltiples).
- **Fantasía y bucle:** Capitaneas un pequeño barco de latón y papel cartográfico por un archipiélago donde las islas **emergen y desaparecen** según ciclos reales de marea. Trazas rutas en un mapa dibujado a tinta, gestionas suministros y tripulación de 3 especialistas, descifras balizas antiguas y decides qué rescatar antes de que suba el agua.
- **Por qué engancha:** Atmósfera memorable, sensación real de descubrimiento y estructura episódica (se puede expandir isla por isla).
- **Potencial en YouTube:** Devlogs narrativos muy atractivos sobre generación de mapas de tinta, mareas dinámicas y diseño de mundo.
- **Hitos incrementales:** M0 Mapa de tinta + simulación de mareas y navegación → M1 Primera región con 5 islas y eventos → M2 Sistema de tripulación, diario ilustrado y campaña completa.

---

## Recomendación del Product Manager
Si buscamos el mejor equilibrio entre **profundidad real, rejugabilidad, facilidad de iterar por módulos y tracción orgánica en itch.io + YouTube**, nuestra recomendación es **Opción 1 (*Biela & Bruma*)** o **Opción 2 (*Forja de Señales*)** — ambas permiten publicar demos jugables desde el Hito 1 e ir recibiendo feedback real mientras crece el juego.
