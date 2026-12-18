#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DIST = path.resolve(__dirname, "../dist");
fs.mkdirSync(DIST, { recursive: true });
const src = path.join(__dirname, "index.html");
const dst = path.join(DIST, "index.html");
fs.copyFileSync(src, dst);
console.log(`Built ${dst} (${(fs.statSync(dst).size / 1024).toFixed(1)} KB)`);
