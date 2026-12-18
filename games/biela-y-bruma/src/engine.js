// Biela & Bruma v0.2 — Streamlined 4x4 Mechanical Puzzle-Combat Engine
// Designed for 3-second clarity: Boiler -> Gear -> Cannon/Shield -> Overdrive.
export const GRID_SIZE = 4;

export const PARTS = {
  boiler: {
    id: "boiler",
    name: "Caldera",
    short: "Caldera",
    icon: "🔥",
    color: "#f0a038",
    desc: "Motor fijo. Envía energía a las casillas adyacentes.",
    placeable: false,
  },
  gear: {
    id: "gear",
    name: "Engranaje",
    short: "Engranaje",
    icon: "⚙️",
    color: "#e0b15a",
    desc: "Conecta y lleva la energía de la Caldera a piezas vecinas.",
    placeable: true,
  },
  cannon: {
    id: "cannon",
    name: "Cañón",
    short: "Cañón",
    icon: "💥",
    color: "#e87846",
    desc: "Con energía, dispara al enemigo (+12 daño × potencia).",
    placeable: true,
  },
  shield: {
    id: "shield",
    name: "Escudo",
    short: "Escudo",
    icon: "🛡️",
    color: "#69c9a8",
    desc: "Con energía, bloquea el ataque enemigo (+10 escudo × potencia).",
    placeable: true,
  },
  boost: {
    id: "boost",
    name: "Multiplicador ×2",
    short: "Turbo ×2",
    icon: "⚡",
    color: "#f7d459",
    desc: "Duplica la potencia (×2) de todo lo que pase por él.",
    placeable: true,
  },
};

export const LEVELS = [
  {
    id: 1,
    title: "Nivel 1 · Primer Chispazo",
    hint: "Coloca 1 Engranaje en la casilla iluminada para unir la Caldera con el Cañón y pulsa DISPARAR.",
    enemyName: "Centinela Oxidado",
    enemyHp: 24,
    enemyAtk: 6,
    playerHp: 30,
    inventory: { gear: 2, cannon: 1, shield: 0, boost: 0 },
    guideCell: { x: 1, y: 1 },
    initial: [
      { x: 0, y: 1, type: "boiler", fixed: true },
      { x: 2, y: 1, type: "cannon", fixed: true },
    ],
  },
  {
    id: 2,
    title: "Nivel 2 · Defensa de Vapor",
    hint: "Este enemigo pega fuerte (14). Conecta un Escudo junto a tus engranajes para bloquear su golpe.",
    enemyName: "Ariete de Bronce",
    enemyHp: 48,
    enemyAtk: 14,
    playerHp: 30,
    inventory: { gear: 3, cannon: 2, shield: 2, boost: 0 },
    guideCell: { x: 1, y: 2 },
    initial: [
      { x: 1, y: 1, type: "boiler", fixed: true },
      { x: 2, y: 1, type: "cannon", fixed: false },
    ],
  },
  {
    id: 3,
    title: "Nivel 3 · Multiplicador ×2",
    hint: "El Turbo ×2 duplica la potencia que pasa por él. Ponlo entre la Caldera y tus Cañones.",
    enemyName: "Torre Blindada",
    enemyHp: 85,
    enemyAtk: 16,
    playerHp: 35,
    inventory: { gear: 3, cannon: 2, shield: 2, boost: 1 },
    guideCell: { x: 1, y: 1 },
    initial: [
      { x: 0, y: 1, type: "boiler", fixed: true },
      { x: 2, y: 1, type: "cannon", fixed: false },
    ],
  },
  {
    id: 4,
    title: "Nivel 4 · Doble Cadena",
    hint: "Equilibra daño y escudo conectando dos ramas desde la Caldera central.",
    enemyName: "Coloso de Bruma",
    enemyHp: 130,
    enemyAtk: 22,
    playerHp: 40,
    inventory: { gear: 4, cannon: 3, shield: 2, boost: 2 },
    guideCell: null,
    initial: [
      { x: 1, y: 1, type: "boiler", fixed: true },
    ],
  },
  {
    id: 5,
    title: "Nivel 5 · Jefe: El Relojero Abisal",
    hint: "Combate final: encadena Multiplicadores ×2 para destrozar su coraza antes de que te derribe.",
    enemyName: "El Relojero Abisal",
    enemyHp: 210,
    enemyAtk: 28,
    playerHp: 45,
    inventory: { gear: 5, cannon: 3, shield: 3, boost: 2 },
    guideCell: null,
    initial: [
      { x: 1, y: 2, type: "boiler", fixed: true },
    ],
  },
];

const ORTHO = [
  { dx: 0, dy: -1 },
  { dx: 1, dy: 0 },
  { dx: 0, dy: 1 },
  { dx: -1, dy: 0 },
];

export function createGame() {
  const state = {
    levelIdx: 0,
    grid: Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(null)),
    inventory: {},
    bonusParts: { gear: 0, cannon: 0, shield: 0, boost: 0 },
    turn: 0,
    playerHp: 30,
    playerMaxHp: 30,
    enemyHp: 24,
    enemyMaxHp: 24,
    enemyAtk: 6,
    enemyName: "",
    status: "playing", // playing | victory | defeat | campaign_clear
    previewDamage: 0,
    previewShield: 0,
    links: [], // visual power conduits [{x1,y1,x2,y2,power}]
    lastLog: "",
  };

  function makeCell(type, fixed = false) {
    return {
      type,
      fixed,
      power: 0,
      spin: 0,
      angle: 0,
      kick: 0,
    };
  }

  function loadLevel(idx, resetBonus = false) {
    if (resetBonus) state.bonusParts = { gear: 0, cannon: 0, shield: 0, boost: 0 };
    const lv = LEVELS[idx] || LEVELS[0];
    state.levelIdx = idx;
    state.grid = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(null));
    state.inventory = {
      gear: (lv.inventory.gear || 0) + (state.bonusParts.gear || 0),
      cannon: (lv.inventory.cannon || 0) + (state.bonusParts.cannon || 0),
      shield: (lv.inventory.shield || 0) + (state.bonusParts.shield || 0),
      boost: (lv.inventory.boost || 0) + (state.bonusParts.boost || 0),
    };
    state.turn = 0;
    state.playerHp = lv.playerHp;
    state.playerMaxHp = lv.playerHp;
    state.enemyHp = lv.enemyHp;
    state.enemyMaxHp = lv.enemyHp;
    state.enemyAtk = lv.enemyAtk;
    state.enemyName = lv.enemyName;
    state.status = "playing";
    state.lastLog = lv.hint;

    for (const p of lv.initial) {
      state.grid[p.y][p.x] = makeCell(p.type, !!p.fixed);
    }
    recomputePower();
  }

  function recomputePower() {
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c) continue;
        c.power = 0;
        c.spin = 0;
      }
    }
    state.links = [];

    const queue = [];
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (c && c.type === "boiler") {
          c.power = 1;
          c.spin = 1;
          queue.push({ x, y });
        }
      }
    }

    const seenLinks = new Set();
    while (queue.length > 0) {
      const { x, y } = queue.shift();
      const src = state.grid[y][x];
      if (!src) continue;
      if (src.type !== "boiler" && src.type !== "gear" && src.type !== "boost") continue;

      const outPower = src.type === "boost" ? Math.min(4, src.power * 2) : src.power;
      const nextSpin = -src.spin;

      for (const d of ORTHO) {
        const nx = x + d.dx;
        const ny = y + d.dy;
        if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
        const dst = state.grid[ny][nx];
        if (!dst || dst.type === "boiler") continue;

        const key = x < nx || (x === nx && y < ny) ? `${x},${y}-${nx},${ny}` : `${nx},${ny}-${x},${y}`;
        if (!seenLinks.has(key)) {
          seenLinks.add(key);
          state.links.push({ x1: x, y1: y, x2: nx, y2: ny, power: outPower });
        }

        if (outPower > dst.power) {
          dst.power = outPower;
          dst.spin = nextSpin;
          if (dst.type === "gear" || dst.type === "boost") {
            queue.push({ x: nx, y: ny });
          }
        }
      }
    }

    let dmg = 0;
    let shd = 0;
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c || c.power <= 0) continue;
        if (c.type === "cannon") dmg += 12 * c.power;
        if (c.type === "shield") shd += 10 * c.power;
      }
    }
    state.previewDamage = dmg;
    state.previewShield = shd;
  }

  function clickCell(x, y, selectedTool) {
    if (state.status !== "playing") return { changed: false };
    if (x < 0 || x >= GRID_SIZE || y < 0 || y >= GRID_SIZE) return { changed: false };
    const existing = state.grid[y][x];

    // Clicking an existing non-fixed piece removes it and refunds it to inventory
    if (existing) {
      if (existing.fixed) return { changed: false };
      state.inventory[existing.type] = (state.inventory[existing.type] || 0) + 1;
      state.grid[y][x] = null;
      recomputePower();
      return { changed: true, action: "removed", type: existing.type };
    }

    // Place selected tool if available in inventory
    if (!selectedTool || !PARTS[selectedTool] || !PARTS[selectedTool].placeable) return { changed: false };
    if ((state.inventory[selectedTool] || 0) <= 0) return { changed: false };

    state.inventory[selectedTool]--;
    state.grid[y][x] = makeCell(selectedTool, false);
    recomputePower();
    return { changed: true, action: "placed", type: selectedTool };
  }

  function fireTurn() {
    if (state.status !== "playing") return null;
    recomputePower();
    state.turn++;

    const dmg = state.previewDamage;
    const shd = state.previewShield;
    const firedCells = [];

    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (c && c.power > 0 && (c.type === "cannon" || c.type === "shield")) {
          c.kick = 1.0;
          firedCells.push({ x, y, type: c.type, value: c.type === "cannon" ? 12 * c.power : 10 * c.power });
        }
      }
    }

    state.enemyHp = Math.max(0, state.enemyHp - dmg);
    let incoming = 0;

    if (state.enemyHp <= 0) {
      state.status = state.levelIdx >= LEVELS.length - 1 ? "campaign_clear" : "victory";
      state.lastLog = `¡${state.enemyName} derrotado con ${dmg} de daño!`;
    } else {
      incoming = Math.max(0, state.enemyAtk - shd);
      state.playerHp = Math.max(0, state.playerHp - incoming);
      if (state.playerHp <= 0) {
        state.status = "defeat";
        state.lastLog = `Tu autómata ha caído. Reorganiza tus piezas e inténtalo de nuevo.`;
      } else {
        state.lastLog = `Disparaste ${dmg} daño · Bloqueaste ${Math.min(shd, state.enemyAtk)} · Recibiste ${incoming} daño.`;
      }
    }

    return { dmg, shd, incoming, firedCells, status: state.status };
  }

  function nextLevel(bonusPart = null) {
    if (bonusPart && state.bonusParts[bonusPart] !== undefined) {
      state.bonusParts[bonusPart]++;
    }
    if (state.levelIdx + 1 < LEVELS.length) {
      loadLevel(state.levelIdx + 1, false);
      return true;
    }
    loadLevel(0, true);
    return false;
  }

  loadLevel(0);

  return {
    state,
    loadLevel,
    clickCell,
    fireTurn,
    nextLevel,
    currentLevel: () => LEVELS[state.levelIdx],
  };
}
