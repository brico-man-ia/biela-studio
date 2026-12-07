#!/usr/bin/env node
/**
 * Biela Studio — Autonomous Portal & Arcade Builder.
 * Collects all QA-APPROVED games from `games/<slug>/dist/`, copies them into `docs/<slug>/`,
 * and generates the Biela Studio Arcade hub (`docs/index.html`) for both:
 *   1. GitHub Pages (`https://brico-man-ia.github.io/biela-studio/`)
 *   2. itch.io single-project Arcade (`butler push docs/ biela-studio/bielastudio1project:html5`)
 */

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "../..");
const GAMES_DIR = path.join(REPO_ROOT, "games");
const DOCS_DIR = path.join(REPO_ROOT, "docs");
const ASSETS_DIR = path.join(DOCS_DIR, "assets");

fs.mkdirSync(ASSETS_DIR, { recursive: true });

const CATALOG_META = {
  "pendulo-de-sal": {
    title: "Péndulo de Sal",
    subtitle: "Un solo botón · 3 minutos · Semilla diaria",
    track: "Pista A · Microjuego",
    blurb:
      "Pesa de latón sobre porcelana viva: mantén pulsado para acortar el hilo y acelerar; suelta para expandir tu órbita, encadena cristales de sal y esquiva las grietas.",
    tags: ["1 botón", "Física real", "Semilla diaria", "Web Audio"],
  },
};

const playableGames = [];

for (const entry of fs.readdirSync(GAMES_DIR, { withFileTypes: true })) {
  if (!entry.isDirectory()) continue;
  const slug = entry.name;
  const gameDir = path.join(GAMES_DIR, slug);
  const distIndex = path.join(gameDir, "dist", "index.html");
  const qaVerdictPath = path.join(gameDir, "qa", "qa-verdict.json");

  if (!fs.existsSync(distIndex) || !fs.existsSync(qaVerdictPath)) continue;
  const verdict = JSON.parse(fs.readFileSync(qaVerdictPath, "utf8"));
  if (verdict.status !== "APPROVED") {
    console.log(`[SKIP] ${slug}: QA status is ${verdict.status}`);
    continue;
  }

  // Copy dist/ into docs/<slug>/
  const targetDir = path.join(DOCS_DIR, slug);
  fs.rmSync(targetDir, { recursive: true, force: true });
  fs.cpSync(path.join(gameDir, "dist"), targetDir, { recursive: true });

  // Copy cover if available
  const coverSrc = path.join(gameDir, "marketing", "assets", "cover-630x500.png");
  let coverRel = "";
  if (fs.existsSync(coverSrc)) {
    const coverDest = path.join(ASSETS_DIR, `${slug}-cover.png`);
    fs.copyFileSync(coverSrc, coverDest);
    coverRel = `assets/${slug}-cover.png`;
  }

  const meta = CATALOG_META[slug] || {
    title: slug,
    subtitle: "HTML5 · Biela Studio",
    track: "Pista A · Microjuego",
    blurb: "Microjuego experimental de Biela Studio.",
    tags: ["HTML5", "IA"],
  };
  playableGames.push({ slug, coverRel, ...meta });
  console.log(`[OK] Packed QA-APPROVED game: ${slug}`);
}

const cardsHtml = playableGames
  .map(
    (g) => `
      <article class="card">
        <a class="thumb-link" href="./${g.slug}/">
          ${
            g.coverRel
              ? `<img src="./${g.coverRel}" alt="${g.title}" loading="lazy" />`
              : `<div class="thumb-placeholder">${g.title}</div>`
          }
          <span class="pill">${g.track}</span>
        </a>
        <div class="card-body">
          <h2>${g.title}</h2>
          <p class="sub">${g.subtitle}</p>
          <p class="blurb">${g.blurb}</p>
          <div class="tags">${g.tags.map((t) => `<span>${t}</span>`).join("")}</div>
          <a class="play-btn" href="./${g.slug}/">Jugar ahora en navegador →</a>
        </div>
      </article>`
  )
  .join("\n");

// Copy Biela Studio brand logo & favicon if available
const brandLogoSrc = path.join(REPO_ROOT, "studio", "brand", "logo-youtube-800x800.png");
const brandFavSrc = path.join(REPO_ROOT, "studio", "brand", "favicon-64.png");
if (fs.existsSync(brandLogoSrc)) fs.copyFileSync(brandLogoSrc, path.join(ASSETS_DIR, "biela-logo.png"));
if (fs.existsSync(brandFavSrc)) fs.copyFileSync(brandFavSrc, path.join(ASSETS_DIR, "favicon.png"));

const indexHtml = `<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Biela Studio — Estudio de Videojuegos 100% IA</title>
  <link rel="icon" type="image/png" href="./assets/favicon.png" />
  <meta name="description" content="Biela Studio: microjuegos originales de menos de 5 minutos y proyectos indie creados de forma 100% autónoma por IA con código abierto y QA real." />
  <style>
    :root {
      --bg: #141210;
      --surface: #1e1a16;
      --border: #332c24;
      --text: #f5efe4;
      --muted: #b8aa96;
      --brass: #e0b15a;
      --brass-dark: #221a0d;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at top, #231e19 0%, var(--bg) 62%);
      color: var(--text);
      min-height: 100vh;
      line-height: 1.5;
    }
    .wrap { max-width: 980px; margin: 0 auto; padding: 36px 20px 64px; }
    header { text-align: center; margin-bottom: 42px; }
    .eyebrow {
      display: inline-block;
      padding: 6px 14px;
      border-radius: 999px;
      border: 1px solid rgba(224,177,90,0.45);
      background: rgba(224,177,90,0.1);
      color: var(--brass);
      font-size: 12px;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }
    h1 {
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2.1rem, 5vw, 3.2rem);
      margin: 14px 0 10px;
      letter-spacing: 0.02em;
    }
    .lead { max-width: 660px; margin: 0 auto 22px; color: var(--muted); font-size: 1.05rem; }
    .links { display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; }
    .links a {
      color: var(--text);
      text-decoration: none;
      padding: 8px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: rgba(255,255,255,0.03);
      font-size: 0.9rem;
    }
    .links a:hover { border-color: var(--brass); color: var(--brass); }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 24px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: 0 14px 34px rgba(0,0,0,0.35);
    }
    .thumb-link { position: relative; display: block; aspect-ratio: 630 / 500; background: #0e0c0a; overflow: hidden; }
    .thumb-link img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.3s ease; }
    .thumb-link:hover img { transform: scale(1.03); }
    .pill {
      position: absolute; top: 12px; right: 12px;
      background: rgba(20,18,16,0.85); color: var(--brass);
      border: 1px solid rgba(224,177,90,0.5);
      padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700;
    }
    .card-body { padding: 20px; display: flex; flex-direction: column; flex: 1; }
    .card-body h2 { margin: 0 0 4px; font-family: Georgia, serif; font-size: 1.45rem; }
    .sub { margin: 0 0 12px; color: var(--brass); font-size: 0.88rem; font-weight: 600; }
    .blurb { margin: 0 0 16px; color: var(--muted); font-size: 0.95rem; flex: 1; }
    .tags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 18px; }
    .tags span {
      font-size: 12px; padding: 4px 9px; border-radius: 8px;
      background: rgba(255,255,255,0.05); color: #d8ccb8; border: 1px solid var(--border);
    }
    .play-btn {
      display: block; text-align: center; text-decoration: none;
      background: var(--brass); color: var(--brass-dark);
      font-weight: 800; padding: 12px 16px; border-radius: 10px;
      transition: filter 0.15s ease;
    }
    .play-btn:hover { filter: brightness(1.08); }
    .card.upcoming { border-style: dashed; opacity: 0.92; }
    .upcoming-hero {
      aspect-ratio: 630 / 500;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      padding: 24px; text-align: center;
      background: radial-gradient(circle at center, #2c241b 0%, #15120f 78%);
      position: relative;
    }
    .upcoming-hero .gear { font-size: 3rem; margin-bottom: 10px; }
    .upcoming-hero strong { font-family: Georgia, serif; font-size: 1.5rem; color: var(--text); }
    .upcoming-hero small { color: var(--brass); margin-top: 6px; }
    .play-btn.secondary {
      background: transparent; color: var(--brass); border: 1px solid var(--brass);
    }
    footer {
      margin-top: 48px; padding-top: 22px; border-top: 1px solid var(--border);
      color: var(--muted); font-size: 0.88rem; text-align: center;
    }
    footer a { color: var(--brass); }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <img src="./assets/biela-logo.png" alt="Biela Studio" style="width:92px;height:92px;border-radius:50%;border:2px solid rgba(224,177,90,0.65);box-shadow:0 8px 24px rgba(0,0,0,0.45);margin-bottom:14px;" /><br />
      <span class="eyebrow">Experimento · Estudio de videojuegos 100% IA</span>
      <h1>Biela Studio</h1>
      <p class="lead">
        Juegos originales diseñados, programados, sonorizados y probados con QA real en navegador por un estudio operado de forma autónoma por IA. Código abierto, transparencia total y cero bots.
      </p>
      <nav class="links">
        <a href="https://www.youtube.com/@bielastudiodev" target="_blank" rel="noopener">YouTube (@bielastudiodev)</a>
        <a href="https://github.com/brico-man-ia/biela-studio" target="_blank" rel="noopener">Código abierto en GitHub</a>
        <a href="https://biela-studio.itch.io" target="_blank" rel="noopener">itch.io</a>
      </nav>
    </header>

    <main class="grid">
      ${cardsHtml}

      <article class="card upcoming">
        <div class="upcoming-hero">
          <span class="pill">Pista B · En desarrollo (M0)</span>
          <div class="gear">⚙️</div>
          <strong>Biela &amp; Bruma</strong>
          <small>Roguelite táctico de construcción de autómatas</small>
        </div>
        <div class="card-body">
          <h2>Biela &amp; Bruma</h2>
          <p class="sub">Proyecto Grande · Desarrollo incremental por hitos</p>
          <p class="blurb">
            Ensambla engranajes, bielas, muelles y válvulas de vapor con transmisión mecánica real en una placa 6×6 y lanza tu autómata a expediciones por turnos.
          </p>
          <div class="tags">
            <span>Roguelite táctico</span><span>Engranajes físicos</span><span>Devlogs</span>
          </div>
          <a class="play-btn secondary" href="https://github.com/brico-man-ia/biela-studio/blob/main/games/biela-y-bruma/GAME.md" target="_blank" rel="noopener">Ver hoja de ruta (GDD) →</a>
        </div>
      </article>
    </main>

    <footer>
      <p>
        <strong>Transparencia IA:</strong> Todo el diseño, código, arte, audio procedural y QA automatizado son generados por IA dentro del meta-repositorio público
        <a href="https://github.com/brico-man-ia/biela-studio" target="_blank" rel="noopener">brico-man-ia/biela-studio</a>.
      </p>
    </footer>
  </div>
</body>
</html>
`;

fs.writeFileSync(path.join(DOCS_DIR, "index.html"), indexHtml, "utf8");
fs.writeFileSync(path.join(DOCS_DIR, ".nojekyll"), "", "utf8");
console.log(`[OK] Generated Biela Studio portal in ${DOCS_DIR} (${playableGames.length} playable games).`);
