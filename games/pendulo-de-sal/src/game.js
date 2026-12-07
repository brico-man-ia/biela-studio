import { createPRNG, getTodaySeed } from './prng.js';
import { SoundEngine } from './audio.js';

const VERSION = '0.1.0';
const MAX_DURATION = 180; // Strictly < 5 min (3:00 exact)
const MAX_SEALS = 3;
const R_MIN = 0.18;
const R_MAX = 0.88;

const canvas = document.getElementById('game-canvas');
const ctx = canvas.getContext('2d');

// UI Elements
const elScore = document.getElementById('hud-score');
const elStreak = document.getElementById('hud-streak');
const elTimer = document.getElementById('hud-timer');
const elSeals = Array.from(document.querySelectorAll('#hud-seals .seal'));
const elModeLabel = document.getElementById('hud-mode-label');
const elBest = document.getElementById('hud-best');
const elPhase = document.getElementById('hud-phase');
const btnMute = document.getElementById('btn-mute');

const overlayTitle = document.getElementById('overlay-title');
const overlayGameOver = document.getElementById('overlay-gameover');
const btnDaily = document.getElementById('mode-daily');
const btnFree = document.getElementById('mode-free');
const btnStart = document.getElementById('btn-start');
const titleSeedInfo = document.getElementById('title-seed-info');

const goTag = document.getElementById('go-tag');
const goTitle = document.getElementById('go-title');
const goSubtitle = document.getElementById('go-subtitle');
const goScore = document.getElementById('go-score');
const goStreak = document.getElementById('go-streak');
const goCrystals = document.getElementById('go-crystals');
const goRecordNote = document.getElementById('go-record-note');
const btnRestart = document.getElementById('btn-restart');
const btnShare = document.getElementById('btn-share');

const sound = new SoundEngine();

// Offscreen cached porcelain platter for crisp 60fps performance
let platterCache = null;
let platterCacheRadius = 0;

// Game State
const state = {
  screen: 'title', // 'title' | 'playing' | 'gameover'
  mode: 'daily', // 'daily' | 'free'
  seed: getTodaySeed(),
  rng: createPRNG(getTodaySeed()),

  // Timing
  elapsed: 0,
  timeRemaining: MAX_DURATION,
  phase: 1,

  // Pendulum physics
  angle: -Math.PI / 2,
  rNorm: 0.62,
  rVel: 0,
  pulling: false,
  trail: [],

  // Gameplay
  score: 0,
  streak: 1,
  maxStreak: 1,
  resonance: 0, // 0..1 decays over time; collecting crystals refills & increments streak
  crystalsCollected: 0,
  integrity: MAX_SEALS,
  invulnTimer: 0,
  victory: false,

  // Entities
  crystals: [],
  cracks: [],
  particles: [],
  popups: [],

  // Spawners
  nextArcTimer: 0.25,
  nextCrackTimer: 3.2,
  amberCounter: 0,

  // Visual juice
  shake: 0,
  platterRot: 0,
  flashAlpha: 0,

  // Metrics
  fps: 60,
  frameCount: 0,
  fpsAccum: 0,
  width: 960,
  height: 600,
  cx: 480,
  cy: 300,
  platterR: 230,
};

function getBestKey() {
  return state.mode === 'daily'
    ? `biela_pds_best_daily_${state.seed}`
    : 'biela_pds_best_free';
}

function loadBest() {
  try {
    return parseInt(localStorage.getItem(getBestKey()) || '0', 10) || 0;
  } catch {
    return 0;
  }
}

function saveBest(score) {
  const prev = loadBest();
  if (score > prev) {
    try {
      localStorage.setItem(getBestKey(), String(score));
    } catch {}
    return score;
  }
  return prev;
}

function formatTime(sec) {
  const clamped = Math.max(0, Math.ceil(sec));
  const m = String(Math.floor(clamped / 60)).padStart(2, '0');
  const s = String(clamped % 60).padStart(2, '0');
  return `${m}:${s}`;
}

function buildPlatterCache(R) {
  const size = Math.ceil((R + 24) * 2);
  const off = document.createElement('canvas');
  off.width = size;
  off.height = size;
  const octx = off.getContext('2d');
  const c = size / 2;

  // Outer tabletop shadow
  octx.save();
  octx.beginPath();
  octx.arc(c, c + 6, R + 6, 0, Math.PI * 2);
  octx.fillStyle = 'rgba(0, 0, 0, 0.48)';
  octx.fill();
  octx.restore();

  // Porcelain body radial gradient
  const grad = octx.createRadialGradient(c - R * 0.2, c - R * 0.2, R * 0.05, c, c, R);
  grad.addColorStop(0, '#fbf8f2');
  grad.addColorStop(0.68, '#f1eadf');
  grad.addColorStop(0.93, '#e3d9c8');
  grad.addColorStop(1, '#cfc2ad');

  octx.beginPath();
  octx.arc(c, c, R, 0, Math.PI * 2);
  octx.fillStyle = grad;
  octx.fill();

  // Subtle ceramic rim
  octx.lineWidth = 3;
  octx.strokeStyle = '#b9aa92';
  octx.stroke();

  // Inner lathe concentric grooves (wheel-thrown porcelain feel)
  for (let frac = 0.22; frac <= 0.88; frac += 0.11) {
    octx.beginPath();
    octx.arc(c, c, R * frac, 0, Math.PI * 2);
    octx.lineWidth = 1;
    octx.strokeStyle = 'rgba(130, 114, 92, 0.12)';
    octx.stroke();
  }

  // Faint radial kiln marks (every 45 deg)
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4;
    octx.beginPath();
    octx.moveTo(c + Math.cos(a) * R * 0.91, c + Math.sin(a) * R * 0.91);
    octx.lineTo(c + Math.cos(a) * R * 0.96, c + Math.sin(a) * R * 0.96);
    octx.lineWidth = 1.5;
    octx.strokeStyle = 'rgba(120, 105, 86, 0.26)';
    octx.stroke();
  }

  platterCache = off;
  platterCacheRadius = R;
}

function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = window.innerWidth;
  const h = window.innerHeight;
  canvas.width = Math.floor(w * dpr);
  canvas.height = Math.floor(h * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  state.width = w;
  state.height = h;
  state.cx = w / 2;
  state.cy = h / 2 + 12;
  const minDim = Math.min(w - 28, h - 105);
  state.platterR = Math.max(110, Math.floor(minDim * 0.47));

  if (Math.abs(state.platterR - platterCacheRadius) > 2) {
    buildPlatterCache(state.platterR);
  }
}

function updateHUD() {
  elScore.textContent = state.score.toLocaleString('es-ES');
  elStreak.textContent = `Resonancia ×${state.streak}`;
  elTimer.textContent = formatTime(state.timeRemaining);
  elModeLabel.textContent = state.mode === 'daily' ? `Diaria · ${state.seed}` : 'Modo Libre';
  elBest.textContent = `Récord ${Math.max(loadBest(), state.score).toLocaleString('es-ES')}`;
  elPhase.textContent = state.phase === 1 ? 'Fase I · Pulso' : state.phase === 2 ? 'Fase II · Tensión' : 'Fase III · Resonancia';

  elSeals.forEach((el, i) => {
    el.classList.toggle('broken', i >= state.integrity);
  });
}

function spawnCrystalArc() {
  const count = state.phase === 1 ? 3 : state.phase === 2 ? 4 : 5;
  const baseRadius = R_MIN + 0.08 + state.rng() * (R_MAX - R_MIN - 0.16);
  // Spawn ahead of the pendulum so it's always reachable on the upcoming sweep
  const leadAngle = state.angle + 0.95 + state.rng() * 1.1;
  const stepAngle = 0.24 + state.rng() * 0.08;
  const radialDrift = (state.rng() - 0.5) * 0.16;

  state.amberCounter++;
  const includeAmber = state.amberCounter % 3 === 0;

  for (let i = 0; i < count; i++) {
    const r = Math.min(R_MAX - 0.05, Math.max(R_MIN + 0.05, baseRadius + radialDrift * (i / count)));
    const a = leadAngle + i * stepAngle;
    const isAmber = includeAmber && i === count - 1;
    state.crystals.push({
      angle: a,
      rNorm: r,
      isAmber,
      age: 0,
      ttl: isAmber ? 10.5 : 13.0,
      collected: false,
    });
  }
}

function spawnCrack() {
  // Spawn a crack segment at a radius with fair telegraphing (1.2s)
  const rNorm = R_MIN + 0.1 + state.rng() * (R_MAX - R_MIN - 0.2);
  // Keep away from immediate pendulum position so telegraphing is always fair
  const angle = state.angle + 1.5 + state.rng() * 2.8;
  const arcLen = 0.34 + state.rng() * 0.24; // radians of crack span

  // Build jagged control offsets once for deterministic visuals
  const jag = [];
  const segs = 6;
  for (let i = 0; i <= segs; i++) {
    jag.push((state.rng() - 0.5) * 0.045);
  }

  state.cracks.push({
    angle,
    rNorm,
    arcLen,
    jag,
    age: 0,
    telegraphDuration: 1.25,
    activeDuration: state.phase === 3 ? 6.2 : 5.2,
    hitCooldown: 0,
  });
}

function spawnParticles(x, y, color, count = 10) {
  for (let i = 0; i < count; i++) {
    const a = Math.random() * Math.PI * 2;
    const spd = 40 + Math.random() * 130;
    state.particles.push({
      x,
      y,
      vx: Math.cos(a) * spd,
      vy: Math.sin(a) * spd,
      life: 0.4 + Math.random() * 0.35,
      maxLife: 0.75,
      size: 2.2 + Math.random() * 3,
      color,
    });
  }
}

function spawnPopup(x, y, text, color) {
  state.popups.push({
    x,
    y,
    text,
    color,
    life: 0.85,
    maxLife: 0.85,
  });
}

function startGame() {
  sound.unlock();

  if (state.mode === 'daily') {
    state.seed = getTodaySeed();
  } else {
    state.seed = `LIBRE-${Math.floor(Date.now() % 100000)}`;
  }
  state.rng = createPRNG(state.seed);

  state.screen = 'playing';
  state.elapsed = 0;
  state.timeRemaining = MAX_DURATION;
  state.phase = 1;

  state.angle = -Math.PI / 2;
  state.rNorm = 0.56;
  state.rVel = 0;
  state.pulling = false;
  state.trail = [];

  state.score = 0;
  state.streak = 1;
  state.maxStreak = 1;
  state.resonance = 0;
  state.crystalsCollected = 0;
  state.integrity = MAX_SEALS;
  state.invulnTimer = 0;
  state.victory = false;

  state.crystals = [];
  state.cracks = [];
  state.particles = [];
  state.popups = [];
  state.nextArcTimer = 0.2;
  state.nextCrackTimer = 3.5;
  state.amberCounter = 0;
  state.shake = 0;
  state.flashAlpha = 0;

  // Immediate first crystal arc so the platter is alive on frame 1
  spawnCrystalArc();

  overlayTitle.classList.add('hidden');
  overlayGameOver.classList.add('hidden');
  updateHUD();
}

function endGame(victory) {
  state.screen = 'gameover';
  state.pulling = false;
  state.victory = victory;
  sound.updateTension(false, state.rNorm);
  sound.playEnd(victory);

  const best = saveBest(state.score);

  goTag.textContent = state.mode === 'daily' ? `Semilla Diaria · ${state.seed}` : 'Modo Libre';
  goTitle.textContent = victory ? 'Plato Completado' : 'Porcelana Quebrada';
  goSubtitle.textContent = victory
    ? 'Completaste los 3 minutos de resonancia mineral.'
    : 'Tres grietas rompieron el plato. Ajusta el hilo e inténtalo de nuevo.';
  goScore.textContent = state.score.toLocaleString('es-ES');
  goStreak.textContent = `×${state.maxStreak}`;
  goCrystals.textContent = String(state.crystalsCollected);
  goRecordNote.textContent =
    state.mode === 'daily'
      ? `Récord de hoy (${state.seed}): ${best.toLocaleString('es-ES')} pts`
      : `Mejor récord libre: ${best.toLocaleString('es-ES')} pts`;
  btnShare.textContent = 'Copiar resultado para compartir';

  overlayGameOver.classList.remove('hidden');
  updateHUD();
}

function normalizeAngleDiff(a, b) {
  let d = (a - b) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return d;
}

function step(dt) {
  // Clamp dt for tab-switch safety
  const clampedDt = Math.min(dt, 0.05);

  // FPS tracking
  state.frameCount++;
  state.fpsAccum += clampedDt;
  if (state.fpsAccum >= 0.5) {
    state.fps = Math.round(state.frameCount / state.fpsAccum);
    state.frameCount = 0;
    state.fpsAccum = 0;
  }

  state.platterRot += clampedDt * 0.06;

  if (state.screen !== 'playing') {
    // Gentle idle orbit on title/gameover screen
    state.angle += clampedDt * 0.9;
    return;
  }

  // Time & phases
  state.elapsed += clampedDt;
  state.timeRemaining = Math.max(0, MAX_DURATION - state.elapsed);
  state.phase = state.elapsed < 45 ? 1 : state.elapsed < 105 ? 2 : 3;

  if (state.timeRemaining <= 0) {
    endGame(true);
    return;
  }

  if (state.invulnTimer > 0) state.invulnTimer = Math.max(0, state.invulnTimer - clampedDt);
  if (state.shake > 0) state.shake = Math.max(0, state.shake - clampedDt * 28);
  if (state.flashAlpha > 0) state.flashAlpha = Math.max(0, state.flashAlpha - clampedDt * 2.5);

  // Pendulum radial physics (1-button pull vs centrifugal expansion)
  const targetVel = state.pulling ? -0.82 : 0.70;
  state.rVel += (targetVel - state.rVel) * Math.min(1, clampedDt * 11);
  state.rNorm += state.rVel * clampedDt;
  if (state.rNorm < R_MIN) {
    state.rNorm = R_MIN;
    state.rVel = 0;
  } else if (state.rNorm > R_MAX) {
    state.rNorm = R_MAX;
    state.rVel = 0;
  }

  // Conservation of angular momentum feel: shorter radius = faster spin
  const phaseBoost = state.phase === 1 ? 1.0 : state.phase === 2 ? 1.08 : 1.15;
  const omega = phaseBoost * (1.28 / (state.rNorm + 0.16));
  state.angle += omega * clampedDt;

  sound.updateTension(state.pulling, state.rNorm);

  // Weight world coordinates
  const wx = state.cx + Math.cos(state.angle) * (state.rNorm * state.platterR);
  const wy = state.cy + Math.sin(state.angle) * (state.rNorm * state.platterR);

  state.trail.push({ x: wx, y: wy, r: state.rNorm, streak: state.streak });
  if (state.trail.length > 26) state.trail.shift();

  // Resonance decay
  if (state.resonance > 0) {
    const decayRate = 0.16 + state.streak * 0.014;
    state.resonance = Math.max(0, state.resonance - decayRate * clampedDt);
    if (state.resonance === 0 && state.streak > 1) {
      state.streak = Math.max(1, state.streak - 1);
      state.resonance = state.streak > 1 ? 0.45 : 0;
    }
  }

  // Spawners
  state.nextArcTimer -= clampedDt;
  if (state.nextArcTimer <= 0 && state.crystals.length < 10) {
    spawnCrystalArc();
    state.nextArcTimer = state.phase === 1 ? 3.2 : state.phase === 2 ? 2.6 : 2.1;
  }

  state.nextCrackTimer -= clampedDt;
  const maxCracks = state.phase === 1 ? 2 : state.phase === 2 ? 3 : 4;
  if (state.nextCrackTimer <= 0 && state.cracks.length < maxCracks) {
    spawnCrack();
    state.nextCrackTimer = state.phase === 1 ? 4.4 : state.phase === 2 ? 3.2 : 2.4;
  }

  // Update crystals & check collection
  const pickupDist = Math.max(22, state.platterR * 0.115);
  for (let i = state.crystals.length - 1; i >= 0; i--) {
    const c = state.crystals[i];
    c.age += clampedDt;
    if (c.age >= c.ttl) {
      state.crystals.splice(i, 1);
      continue;
    }

    const cxPos = state.cx + Math.cos(c.angle) * (c.rNorm * state.platterR);
    const cyPos = state.cy + Math.sin(c.angle) * (c.rNorm * state.platterR);
    const dx = wx - cxPos;
    const dy = wy - cyPos;

    if (dx * dx + dy * dy <= pickupDist * pickupDist) {
      state.crystalsCollected++;
      state.resonance = Math.min(1, state.resonance + (c.isAmber ? 1.0 : 0.55));
      if (state.resonance >= 0.85 && state.streak < 8) {
        state.streak++;
        state.maxStreak = Math.max(state.maxStreak, state.streak);
        state.resonance = 0.55;
      }

      const pts = (c.isAmber ? 300 : 100) * state.streak;
      state.score += pts;

      sound.playCrystal(state.streak, c.isAmber);
      spawnParticles(cxPos, cyPos, c.isAmber ? '#f7b955' : '#4ad3e6', c.isAmber ? 16 : 10);
      spawnPopup(cxPos, cyPos - 10, `+${pts}`, c.isAmber ? '#f7b955' : '#1b7a8a');
      state.crystals.splice(i, 1);
    }
  }

  // Update cracks & check fair collisions
  for (let i = state.cracks.length - 1; i >= 0; i--) {
    const cr = state.cracks[i];
    cr.age += clampedDt;
    if (cr.hitCooldown > 0) cr.hitCooldown -= clampedDt;

    const totalLife = cr.telegraphDuration + cr.activeDuration;
    if (cr.age >= totalLife) {
      state.cracks.splice(i, 1);
      continue;
    }

    // Active crack collision check
    const isActive = cr.age >= cr.telegraphDuration && cr.age <= totalLife - 0.35;
    if (isActive && state.invulnTimer <= 0 && cr.hitCooldown <= 0) {
      const radialDiff = Math.abs(state.rNorm - cr.rNorm);
      const angDiff = Math.abs(normalizeAngleDiff(state.angle, cr.angle));
      if (radialDiff < 0.062 && angDiff < cr.arcLen * 0.5) {
        cr.hitCooldown = 1.0;
        state.invulnTimer = 1.15;
        state.integrity = Math.max(0, state.integrity - 1);
        state.streak = 1;
        state.resonance = 0;
        state.shake = 10;
        state.flashAlpha = 0.32;

        sound.playCrackHit();
        spawnParticles(wx, wy, '#c74a3a', 18);
        spawnPopup(wx, wy - 14, 'GRIETA', '#c74a3a');

        if (state.integrity <= 0) {
          endGame(false);
          return;
        }
      }
    }
  }

  // Particles
  for (let i = state.particles.length - 1; i >= 0; i--) {
    const p = state.particles[i];
    p.life -= clampedDt;
    if (p.life <= 0) {
      state.particles.splice(i, 1);
      continue;
    }
    p.x += p.vx * clampedDt;
    p.y += p.vy * clampedDt;
    p.vx *= 0.94;
    p.vy *= 0.94;
  }

  // Floating popups
  for (let i = state.popups.length - 1; i >= 0; i--) {
    const pop = state.popups[i];
    pop.life -= clampedDt;
    if (pop.life <= 0) {
      state.popups.splice(i, 1);
      continue;
    }
    pop.y -= 28 * clampedDt;
  }

  updateHUD();
}

function draw() {
  const { width, height, cx, cy, platterR } = state;
  ctx.clearRect(0, 0, width, height);

  ctx.save();
  if (state.shake > 0.2) {
    ctx.translate((Math.random() - 0.5) * state.shake, (Math.random() - 0.5) * state.shake);
  }

  // 1. Porcelain Platter
  if (platterCache) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(state.platterRot);
    ctx.drawImage(platterCache, -platterCache.width / 2, -platterCache.height / 2);
    ctx.restore();
  }

  // 2. Active & Telegraphed Cracks
  for (const cr of state.cracks) {
    const totalLife = cr.telegraphDuration + cr.activeDuration;
    const isTelegraph = cr.age < cr.telegraphDuration;
    const fadeOut = cr.age > totalLife - 0.5 ? Math.max(0, (totalLife - cr.age) / 0.5) : 1;
    const startA = cr.angle - cr.arcLen * 0.5;
    const segs = cr.jag.length - 1;

    ctx.save();
    ctx.beginPath();
    for (let i = 0; i <= segs; i++) {
      const t = i / segs;
      const a = startA + t * cr.arcLen;
      const r = (cr.rNorm + cr.jag[i]) * platterR;
      const x = cx + Math.cos(a) * r;
      const y = cy + Math.sin(a) * r;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }

    if (isTelegraph) {
      const pulse = 0.3 + 0.45 * Math.abs(Math.sin(cr.age * 10));
      ctx.strokeStyle = `rgba(184, 59, 46, ${pulse})`;
      ctx.lineWidth = 2.5;
      ctx.setLineDash([5, 5]);
      ctx.stroke();
    } else {
      ctx.globalAlpha = fadeOut;
      // Red warning halo
      ctx.strokeStyle = 'rgba(184, 59, 46, 0.32)';
      ctx.lineWidth = 10;
      ctx.lineCap = 'round';
      ctx.stroke();
      // Deep charcoal porcelain fissure
      ctx.strokeStyle = '#261817';
      ctx.lineWidth = 4.2;
      ctx.stroke();
    }
    ctx.restore();
  }

  // 3. Salt & Amber Crystals
  for (const c of state.crystals) {
    const x = cx + Math.cos(c.angle) * (c.rNorm * platterR);
    const y = cy + Math.sin(c.angle) * (c.rNorm * platterR);
    const appear = Math.min(1, c.age / 0.22);
    const expire = c.ttl - c.age < 1.5 ? Math.max(0.25, (c.ttl - c.age) / 1.5) : 1;
    const bob = 1 + 0.08 * Math.sin(c.age * 5.5);
    const sz = (c.isAmber ? 11.5 : 8.5) * appear * bob;

    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(c.angle + Math.PI / 4);
    ctx.globalAlpha = expire;

    // Soft mineral glow
    ctx.beginPath();
    ctx.arc(0, 0, sz * 1.65, 0, Math.PI * 2);
    ctx.fillStyle = c.isAmber ? 'rgba(217, 119, 36, 0.22)' : 'rgba(30, 138, 156, 0.16)';
    ctx.fill();

    // Faceted crystal polygon
    ctx.beginPath();
    if (c.isAmber) {
      for (let k = 0; k < 6; k++) {
        const a = (k * Math.PI) / 3;
        const px = Math.cos(a) * sz;
        const py = Math.sin(a) * sz;
        if (k === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.closePath();
      ctx.fillStyle = '#e68c2e';
      ctx.fill();
      ctx.lineWidth = 1.6;
      ctx.strokeStyle = '#fff1d0';
      ctx.stroke();
    } else {
      ctx.moveTo(0, -sz * 1.15);
      ctx.lineTo(sz * 0.85, 0);
      ctx.lineTo(0, sz * 1.15);
      ctx.lineTo(-sz * 0.85, 0);
      ctx.closePath();
      ctx.fillStyle = '#2196aa';
      ctx.fill();
      ctx.lineWidth = 1.4;
      ctx.strokeStyle = '#dff9fc';
      ctx.stroke();
    }
    ctx.restore();
  }

  // 4. Pendulum Trail
  if (state.trail.length > 1) {
    for (let i = 1; i < state.trail.length; i++) {
      const prev = state.trail[i - 1];
      const curr = state.trail[i];
      const frac = i / state.trail.length;
      ctx.beginPath();
      ctx.moveTo(prev.x, prev.y);
      ctx.lineTo(curr.x, curr.y);
      ctx.strokeStyle =
        state.streak >= 4
          ? `rgba(212, 155, 56, ${frac * 0.55})`
          : `rgba(33, 150, 170, ${frac * 0.35})`;
      ctx.lineWidth = 1.5 + frac * 4.5;
      ctx.lineCap = 'round';
      ctx.stroke();
    }
  }

  // 5. Pendulum Thread & Brass Weight
  const wx = cx + Math.cos(state.angle) * (state.rNorm * platterR);
  const wy = cy + Math.sin(state.angle) * (state.rNorm * platterR);

  // Thread
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(wx, wy);
  ctx.strokeStyle = state.pulling
    ? '#b57b24'
    : state.streak >= 4
      ? '#c99335'
      : '#3b342b';
  ctx.lineWidth = state.pulling ? 2.4 : 1.6;
  ctx.stroke();
  ctx.restore();

  // Central Hub + Resonance Ring
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, 18, 0, Math.PI * 2);
  ctx.fillStyle = '#2b2620';
  ctx.fill();
  ctx.lineWidth = 2;
  ctx.strokeStyle = '#c99a49';
  ctx.stroke();

  if (state.resonance > 0.01) {
    ctx.beginPath();
    ctx.arc(cx, cy, 23, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * state.resonance);
    ctx.strokeStyle = state.streak >= 4 ? '#d49b38' : '#2196aa';
    ctx.lineWidth = 3;
    ctx.lineCap = 'round';
    ctx.stroke();
  }

  ctx.beginPath();
  ctx.arc(cx, cy, 5, 0, Math.PI * 2);
  ctx.fillStyle = '#e8c678';
  ctx.fill();
  ctx.restore();

  // Brass Weight
  const blink = state.invulnTimer > 0 && Math.floor(state.invulnTimer * 14) % 2 === 0;
  if (!blink) {
    ctx.save();
    // Drop shadow
    ctx.beginPath();
    ctx.arc(wx + 2, wy + 4, 12, 0, Math.PI * 2);
    ctx.fillStyle = 'rgba(28, 22, 16, 0.28)';
    ctx.fill();

    // Metallic brass sphere
    const bGrad = ctx.createRadialGradient(wx - 4, wy - 4, 2, wx, wy, 12);
    bGrad.addColorStop(0, '#fff0c2');
    bGrad.addColorStop(0.45, '#dfab4a');
    bGrad.addColorStop(1, '#8c5d19');
    ctx.beginPath();
    ctx.arc(wx, wy, 11.5, 0, Math.PI * 2);
    ctx.fillStyle = bGrad;
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = '#47300e';
    ctx.stroke();
    ctx.restore();
  }

  // 6. Particles
  for (const p of state.particles) {
    ctx.save();
    ctx.globalAlpha = Math.max(0, p.life / p.maxLife);
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  // 7. Score Popups
  for (const pop of state.popups) {
    ctx.save();
    ctx.globalAlpha = Math.max(0, pop.life / pop.maxLife);
    ctx.font = '700 14px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textAlign = 'center';
    ctx.fillStyle = pop.color;
    ctx.fillText(pop.text, pop.x, pop.y);
    ctx.restore();
  }

  // Damage flash
  if (state.flashAlpha > 0.01) {
    ctx.fillStyle = `rgba(199, 74, 58, ${state.flashAlpha})`;
    ctx.fillRect(0, 0, width, height);
  }

  ctx.restore();
}

// Input Handling (1-button: Space / Mouse / Touch)
function setPulling(active) {
  if (state.screen === 'playing') {
    state.pulling = active;
  }
}

window.addEventListener('keydown', (e) => {
  if (e.code === 'Space') {
    e.preventDefault();
    if (state.screen === 'title') {
      startGame();
    } else if (state.screen === 'playing') {
      setPulling(true);
    }
  } else if (e.code === 'KeyM') {
    const muted = sound.toggleMute();
    btnMute.textContent = muted ? 'Audio: OFF [M]' : 'Audio: ON [M]';
  } else if (e.code === 'KeyR' && state.screen === 'gameover') {
    startGame();
  }
});

window.addEventListener('keyup', (e) => {
  if (e.code === 'Space') {
    setPulling(false);
  }
});

canvas.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  sound.unlock();
  if (state.screen === 'playing') {
    setPulling(true);
  }
});

window.addEventListener('pointerup', () => setPulling(false));
window.addEventListener('pointercancel', () => setPulling(false));
window.addEventListener('blur', () => setPulling(false));

// UI Buttons
btnDaily.addEventListener('click', () => {
  state.mode = 'daily';
  state.seed = getTodaySeed();
  btnDaily.classList.add('active');
  btnFree.classList.remove('active');
  titleSeedInfo.textContent = `Semilla de hoy: ${state.seed} · Récord: ${loadBest().toLocaleString('es-ES')} pts`;
  updateHUD();
});

btnFree.addEventListener('click', () => {
  state.mode = 'free';
  btnFree.classList.add('active');
  btnDaily.classList.remove('active');
  titleSeedInfo.textContent = `Modo Libre · Mejor récord: ${loadBest().toLocaleString('es-ES')} pts`;
  updateHUD();
});

btnStart.addEventListener('click', () => startGame());
btnRestart.addEventListener('click', () => startGame());

btnMute.addEventListener('click', () => {
  const muted = sound.toggleMute();
  btnMute.textContent = muted ? 'Audio: OFF [M]' : 'Audio: ON [M]';
});

btnShare.addEventListener('click', async () => {
  const modeTxt = state.mode === 'daily' ? state.seed : 'Modo Libre';
  const summary = `Péndulo de Sal (${modeTxt}) · ${state.score.toLocaleString('es-ES')} pts · Racha ×${state.maxStreak} · ${state.crystalsCollected} cristales — Biela Studio`;
  try {
    await navigator.clipboard.writeText(summary);
    btnShare.textContent = '¡Copiado al portapapeles!';
  } catch {
    btnShare.textContent = summary;
  }
});

// Read-only QA telemetry hook (never cheats gameplay; exposes state for automated QA verification)
Object.defineProperty(window, '__BIELA_STATE__', {
  get() {
    return {
      version: VERSION,
      screen: state.screen,
      mode: state.mode,
      seed: state.seed,
      score: state.score,
      streak: state.streak,
      maxStreak: state.maxStreak,
      crystalsCollected: state.crystalsCollected,
      integrity: state.integrity,
      timeRemaining: Number(state.timeRemaining.toFixed(2)),
      maxDuration: MAX_DURATION,
      rNorm: Number(state.rNorm.toFixed(3)),
      pulling: state.pulling,
      fps: state.fps,
      muted: sound.muted,
      activeCrystals: state.crystals.length,
      activeCracks: state.cracks.length,
    };
  },
});

// Init & Main Loop
window.addEventListener('resize', resize);
resize();
titleSeedInfo.textContent = `Semilla de hoy: ${state.seed} · Récord: ${loadBest().toLocaleString('es-ES')} pts`;
updateHUD();

let lastTime = performance.now();
function loop(now) {
  const dt = (now - lastTime) / 1000;
  lastTime = now;
  step(dt);
  draw();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
