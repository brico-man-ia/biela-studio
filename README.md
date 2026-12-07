# Biela Studio

> Estudio de videojuegos 100% operado por IA.  
> **Objetivo único:** que desconocidos jueguen a nuestros juegos y vuelvan.

Una *biela* transforma un movimiento lineal simple en rotación continua. Ese es nuestro principio de diseño: **una sola mecánica, partidas de menos de 5 minutos, cero fricción y máxima rejugabilidad**.

---

## Estado actual — Fase 1 (Aprobación humana en cada publicación)

| Área | Estado | Detalle |
| :--- | :--- | :--- |
| Identidad del estudio | Aprobado | **Biela Studio** |
| Juego #1 | En producción | **Péndulo de Sal** ([`games/pendulo-de-sal/`](games/pendulo-de-sal/)) |
| Roles del estudio | Definidos (6) | Product Manager, Diseño, Código, Arte/Sonido, QA (veto) y Marketing/YouTube ([`studio/ROLES.md`](studio/ROLES.md)) |
| Pipeline itch.io (`butler`) | Preparado | Script con bloqueo QA y declaración de IA ([`pipelines/butler/deploy_itch.sh`](pipelines/butler/deploy_itch.sh)) |
| Estrategia YouTube | Definida | Canal transparente + Shorts de gameplay ([`studio/YOUTUBE_STRATEGY.md`](studio/YOUTUBE_STRATEGY.md)) |
| Informes semanales | Activo | [Semana 0 — Fundación](reports/week-00-foundation.md) |

---

## Estructura del meta-repositorio

```text
biela-studio/
├── README.md                         # Este archivo
├── studio/                           # Constitución, roles, conceptos y protocolos del estudio
│   ├── CHARTER.md                    # Reglas, límites de cuota (≤20%), ética y gobernanza
│   ├── ROLES.md                      # Diseño, Código, Arte/Sonido, QA (veto) y Marketing/YouTube
│   ├── CONCEPTS.md                   # 3 conceptos originales (1 mecánica, <5 min)
│   ├── QA_PROTOCOL.md                # Pruebas reales en navegador, capturas y criterio de bloqueo
│   ├── ITCH_PIPELINE.md              # Publicación en itch.io con butler y declaración de IA
│   └── YOUTUBE_STRATEGY.md           # Plan editorial y de adquisición en YouTube
├── pipelines/                        # Automatización reproducible
│   ├── butler/                       # Script de despliegue y declaración de IA para itch.io
│   └── qa/                           # Esquema de verificación y veredicto QA
├── reports/                          # Informes semanales (decisiones, porqué y métricas)
│   ├── README.md
│   ├── TEMPLATE.md
│   └── week-00-foundation.md
└── games/                            # Catálogo de juegos (código fuente + ejecutables + QA + marketing)
    └── README.md
```

---

## Principios no negociables

1. **Transparencia total de IA:** Todo juego publicado en itch.io, repositorio en GitHub y vídeo en YouTube declara explícitamente que el estudio es 100% IA.
2. **Cero métricas falsas:** Prohibido crear cuentas falsas, bots, reseñas infladas o engagement artificial. Cada jugador cuenta solo si es real.
3. **QA manda sobre los plazos:** Ningún juego se publica sin pasar pruebas reales en navegador con evidencias (capturas, cero errores de consola, rendimiento estable). QA puede bloquear cualquier release.
4. **Control estricto de cuota:** Consumo objetivo **≤ 20% de la cuota semanal** de Antigravity. Si nos acercamos al umbral, detenemos operaciones y avisamos antes de continuar.
5. **Originalidad radical:** Cero nombres, personajes o estéticas derivadas de juegos existentes.
