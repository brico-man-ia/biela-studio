#!/usr/bin/env node
// Reproducible bundler for Péndulo de Sal -> games/pendulo-de-sal/dist/index.html
// Produces a single self-contained HTML5 file (zero external assets, works in itch.io iframe & offline).

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const gameRoot = path.resolve(__dirname, '..');
const distDir = path.join(gameRoot, 'dist');

fs.mkdirSync(distDir, { recursive: true });

const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8');
const prng = fs.readFileSync(path.join(__dirname, 'prng.js'), 'utf8')
  .replace(/^export\s+/gm, '');
const audio = fs.readFileSync(path.join(__dirname, 'audio.js'), 'utf8')
  .replace(/^export\s+/gm, '');
const game = fs.readFileSync(path.join(__dirname, 'game.js'), 'utf8')
  .replace(/^import\s+.*?;?\s*$/gm, '');

const bundledJs = `(() => {\n'use strict';\n\n// --- prng.js ---\n${prng}\n\n// --- audio.js ---\n${audio}\n\n// --- game.js ---\n${game}\n})();`;

const outHtml = html.replace(
  '<script type="module" src="./game.js"></script>',
  `<script>\n${bundledJs}\n</script>`
);

const outFile = path.join(distDir, 'index.html');
fs.writeFileSync(outFile, outHtml, 'utf8');

const sizeKb = (Buffer.byteLength(outHtml, 'utf8') / 1024).toFixed(1);
console.log(`[build] Generated ${outFile} (${sizeKb} KB)`);
