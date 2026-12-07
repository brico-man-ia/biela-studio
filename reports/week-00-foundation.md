# Informe Semanal — Semana 00: Fundación (2026-12-07)

## 1. Resumen ejecutivo
- **Hito:** Constitución de **Biela Studio** y creación del meta-repositorio público [`brico-man-ia/biela-studio`](https://github.com/brico-man-ia/biela-studio).
- **Estado de Fase 1:** Pendiente de aprobación humana del nombre del estudio y selección del primer concepto de juego antes de iniciar desarrollo.
- **Consumo estimado de cuota semanal:** ~2% / 20% máximo permitido (sesión de configuración inicial y estructura del meta-repo; sin lanzar subagentes pesados todavía).

## 2. Qué decidimos y por qué

| Área | Decisión | Por qué |
| :--- | :--- | :--- |
| Identidad | Proponer **Biela Studio** | Nombre corto, original, válido en español e inglés y ligado a la idea de "una sola mecánica simple que genera movimiento continuo". |
| Tecnología base | **HTML5 Canvas + Web Audio API** sin dependencias pesadas | Cero fricción para desconocidos en itch.io (juegan en 2 s sin descargar), builds ligeras (<1 MB), audio y arte 100% procedurales y totalmente verificables por QA con Playwright. |
| Catálogo inicial | Proponer 3 conceptos de 1 mecánica y < 5 min (*Péndulo de Sal*, *Corte de Luz*, *Eco de Cal*) | Todos cumplen originalidad total, se entienden en <10 s y son muy visuales para YouTube Shorts. Recomendamos arrancar con *Péndulo de Sal* por su control de 1 botón y semilla diaria. |
| Roles y QA | 5 roles formales con **QA gatekeeper con poder de veto** en código (`deploy_itch.sh`) | Evita publicar "slop" roto. El despliegue con `butler` se bloquea automáticamente si `qa-verdict.json` no está en `APPROVED`. |
| Distribución | Pipeline `butler` + declaración explícita de IA | Cumple las políticas de itch.io, automatiza entregas incrementales y mantiene transparencia total. |
| YouTube | Posicionamiento de transparencia radical + Shorts de gameplay desde el segundo 0 | Diferencia el canal frente a contenido genérico, alinea el relato con el experimento real y crea un embudo medible hacia itch.io mediante UTM. |

## 3. Estado de QA
- Entorno verificado en VM: `node v22.23.5`, `python3 3.12.16`, `google-chrome` y `playwright` disponibles para ejecutar pruebas reales con capturas.
- Builds probadas esta semana: `0` (a la espera de elegir el primer concepto).

## 4. Métricas reales (Baseline = 0)
- **itch.io:** Cuenta pendiente de creación (`0` juegos, `0` partidas).
- **YouTube:** Canal pendiente de conexión/primer vídeo (`0` vídeos, `0` vistas).
- **GitHub:** `1` meta-repositorio inicializado (`brico-man-ia/biela-studio`).

## 5. Decisiones aprobadas y estado actual (Fase 1)
1. **Nombre aprobado:** **Biela Studio**.
2. **Primer juego aprobado:** **Péndulo de Sal** (*Salt Pendulum*) — en desarrollo y pruebas QA reales.
3. **Rol añadido:** **Product Manager (`product-manager`)** incorporado a [`studio/ROLES.md`](../studio/ROLES.md) para investigar bucles de retención y vueltas de tuerca originales.
4. **Pendiente tras veredicto QA `APPROVED`:** Creación de cuenta en itch.io (para `butler`) y canal de YouTube por el fundador humano.
