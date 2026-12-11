#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DIST_DIR = path.resolve(__dirname, "../dist");
fs.mkdirSync(DIST_DIR, { recursive: true });

let html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const engineJs = fs
  .readFileSync(path.join(__dirname, "engine.js"), "utf8")
  .replace(/export\s+/g, "");
const audioJs = fs
  .readFileSync(path.join(__dirname, "audio.js"), "utf8")
  .replace(/export\s+/g, "");

html = html.replace(
  /<!--__INJECT_SCRIPTS__-->\s*<script type="module">\s*import[^\n]+\n\s*import[^\n]+\n/,
  `<script>\n${engineJs}\n${audioJs}\n(function(){\n`
);
html = html.replace(/<\/script>\s*<\/body>/, "})();\n</script>\n</body>");

const outFile = path.join(DIST_DIR, "index.html");
fs.writeFileSync(outFile, html, "utf8");
console.log(`Built ${outFile} (${(fs.statSync(outFile).size / 1024).toFixed(1)} KB)`);
