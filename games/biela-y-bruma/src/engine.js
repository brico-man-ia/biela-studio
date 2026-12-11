// Biela & Bruma — Hito M0: Deterministic 6x6 Mechanical Transmission Engine
export const GRID_SIZE = 6;

export const PART_DEFS = {
  boiler: {
    id: "boiler",
    name: "Caldera Central",
    short: "Caldera",
    desc: "Genera 1.0 par motor en sentido horario cada pulso.",
    color: "#e69b3a",
    rotatable: false,
    placeable: false,
  },
  gear: {
    id: "gear",
    name: "Engranaje 1:1",
    short: "Engranaje",
    desc: "Transmite giro a piezas adyacentes e invierte el sentido.",
    color: "#d9b05c",
    rotatable: false,
    placeable: true,
  },
  gear_fast: {
    id: "gear_fast",
    name: "Engranaje 1:2",
    short: "Multiplicador",
    desc: "Multiplica el par ×1.6, pero genera +18 de calor por pulso.",
    color: "#e87e42",
    rotatable: false,
    placeable: true,
  },
  piston: {
    id: "piston",
    name: "Biela de Émbolo",
    short: "Biela",
    desc: "Convierte giro adyacente en impacto lineal (10 × par). Rota con R.",
    color: "#c9c0b1",
    rotatable: true,
    placeable: true,
  },
  spring: {
    id: "spring",
    name: "Muelle Espiral",
    short: "Muelle",
    desc: "Acumula 3 cargas de giro y libera una ráfaga masiva (36 × par).",
    color: "#69b8d4",
    rotatable: false,
    placeable: true,
  },
  valve: {
    id: "valve",
    name: "Válvula de Bruma",
    short: "Válvula",
    desc: "Enfría -24 calor a vecinos y genera +8 escudo de vapor.",
    color: "#7cc7a8",
    rotatable: false,
    placeable: true,
  },
  lens: {
    id: "lens",
    name: "Lente de Ámbar",
    short: "Lente",
    desc: "Amplifica ×1.8 cualquier disparo de biela que cruce su celda.",
    color: "#f5c84c",
    rotatable: false,
    placeable: true,
  },
};

export const DIRS = [
  { dx: 0, dy: -1, name: "N" },
  { dx: 1, dy: 0, name: "E" },
  { dx: 0, dy: 1, name: "S" },
  { dx: -1, dy: 0, name: "O" },
];

export const PRESETS = {
  basic: {
    name: "Relojería Básica",
    parts: [
      { x: 2, y: 2, type: "boiler", rot: 0 },
      { x: 3, y: 2, type: "gear", rot: 0 },
      { x: 4, y: 2, type: "piston", rot: 1 },
      { x: 5, y: 2, type: "lens", rot: 0 },
      { x: 2, y: 3, type: "gear", rot: 0 },
      { x: 2, y: 4, type: "spring", rot: 0 },
    ],
  },
  spring_battery: {
    name: "Batería de Muelles",
    parts: [
      { x: 2, y: 2, type: "boiler", rot: 0 },
      { x: 3, y: 2, type: "gear_fast", rot: 0 },
      { x: 3, y: 1, type: "valve", rot: 0 },
      { x: 4, y: 2, type: "gear", rot: 0 },
      { x: 4, y: 1, type: "piston", rot: 1 },
      { x: 5, y: 1, type: "lens", rot: 0 },
      { x: 4, y: 3, type: "spring", rot: 0 },
      { x: 2, y: 3, type: "gear_fast", rot: 0 },
      { x: 1, y: 3, type: "valve", rot: 0 },
      { x: 2, y: 4, type: "spring", rot: 0 },
    ],
  },
  overdrive: {
    name: "Sobrecarga Abisal",
    parts: [
      { x: 2, y: 2, type: "boiler", rot: 0 },
      { x: 3, y: 2, type: "gear_fast", rot: 0 },
      { x: 4, y: 2, type: "gear_fast", rot: 0 },
      { x: 4, y: 1, type: "piston", rot: 1 },
      { x: 5, y: 1, type: "lens", rot: 0 },
      { x: 4, y: 3, type: "piston", rot: 1 },
      { x: 5, y: 3, type: "lens", rot: 0 },
      { x: 3, y: 3, type: "valve", rot: 0 },
      { x: 1, y: 2, type: "gear", rot: 0 },
      { x: 1, y: 1, type: "spring", rot: 0 },
    ],
  },
};

export function createEngine() {
  const grid = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(null));
  const state = {
    grid,
    turn: 0,
    totalDamage: 0,
    lastTurnDamage: 0,
    totalShield: 0,
    lastTurnShield: 0,
    overheats: 0,
    jams: 0,
    events: [],
    targetHp: 500,
    targetMaxHp: 500,
    targetsDefeated: 0,
  };

  function makeCell(type, rot = 0) {
    return {
      type,
      rot: ((rot % 4) + 4) % 4,
      spin: 0,      // +1 CW, -1 CCW, 0 idle
      torque: 0,
      heat: 0,
      charge: 0,    // for springs (0..3)
      locked: 0,    // turns locked due to overheat
      jammed: false,
      angle: 0,     // visual rotation angle
      pulseAnim: 0, // visual kick (0..1)
    };
  }

  function clearGrid() {
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        state.grid[y][x] = null;
      }
    }
    state.grid[2][2] = makeCell("boiler", 0);
  }

  function loadPreset(presetKey) {
    const preset = PRESETS[presetKey] || PRESETS.basic;
    clearGrid();
    state.grid[2][2] = null;
    for (const p of preset.parts) {
      if (p.x >= 0 && p.x < GRID_SIZE && p.y >= 0 && p.y < GRID_SIZE) {
        state.grid[p.y][p.x] = makeCell(p.type, p.rot || 0);
      }
    }
    state.turn = 0;
    state.totalDamage = 0;
    state.lastTurnDamage = 0;
    state.totalShield = 0;
    state.lastTurnShield = 0;
    state.overheats = 0;
    state.jams = 0;
    state.targetHp = state.targetMaxHp;
    state.targetsDefeated = 0;
    state.events = [];
    propagatePower();
  }

  function placePart(x, y, type, rot = 0) {
    if (x < 0 || x >= GRID_SIZE || y < 0 || y >= GRID_SIZE) return false;
    const existing = state.grid[y][x];
    if (existing && existing.type === "boiler") return false;
    if (type === "erase") {
      state.grid[y][x] = null;
    } else if (PART_DEFS[type] && PART_DEFS[type].placeable) {
      state.grid[y][x] = makeCell(type, rot);
    } else {
      return false;
    }
    propagatePower();
    return true;
  }

  function rotatePart(x, y) {
    if (x < 0 || x >= GRID_SIZE || y < 0 || y >= GRID_SIZE) return false;
    const cell = state.grid[y][x];
    if (!cell || !PART_DEFS[cell.type].rotatable) return false;
    cell.rot = (cell.rot + 1) % 4;
    return true;
  }

  function neighbors(x, y) {
    const out = [];
    for (const d of DIRS) {
      const nx = x + d.dx;
      const ny = y + d.dy;
      if (nx >= 0 && nx < GRID_SIZE && ny >= 0 && ny < GRID_SIZE) {
        out.push({ x: nx, y: ny, cell: state.grid[ny][nx] });
      }
    }
    return out;
  }

  function propagatePower() {
    // Reset dynamic power fields
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c) continue;
        c.spin = 0;
        c.torque = 0;
        c.jammed = false;
      }
    }

    const queue = [];
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (c && c.type === "boiler") {
          c.spin = 1;
          c.torque = 1.0;
          queue.push({ x, y });
        }
      }
    }

    let jamCount = 0;
    while (queue.length > 0) {
      const { x, y } = queue.shift();
      const src = state.grid[y][x];
      if (!src || src.locked > 0 || src.jammed) continue;
      if (src.type !== "boiler" && src.type !== "gear" && src.type !== "gear_fast") continue;

      const outTorque = src.type === "gear_fast" ? Math.min(4.0, src.torque * 1.6) : src.torque;
      const nextSpin = -src.spin;

      for (const nb of neighbors(x, y)) {
        const dst = nb.cell;
        if (!dst || dst.locked > 0) continue;
        if (dst.type === "gear" || dst.type === "gear_fast") {
          if (dst.spin === 0) {
            dst.spin = nextSpin;
            dst.torque = outTorque;
            queue.push({ x: nb.x, y: nb.y });
          } else if (dst.spin !== nextSpin) {
            dst.jammed = true;
            jamCount++;
          } else if (outTorque > dst.torque + 0.01) {
            dst.torque = outTorque;
            queue.push({ x: nb.x, y: nb.y });
          }
        } else if (dst.type === "piston" || dst.type === "spring" || dst.type === "valve") {
          if (outTorque > dst.torque) {
            dst.torque = outTorque;
            dst.spin = nextSpin;
          }
        }
      }
    }
    state.jams = jamCount;
  }

  function stepPulse() {
    state.turn++;
    state.lastTurnDamage = 0;
    state.lastTurnShield = 0;
    state.events = [];

    // Decrement lock timers from prior turn
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (c && c.locked > 0) {
          c.locked--;
        }
      }
    }

    propagatePower();

    // 1. Heat generation & passive cooling
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c) continue;
        if (c.type === "gear_fast" && c.torque > 0 && !c.jammed && c.locked === 0) {
          c.heat = Math.min(120, c.heat + 18);
          for (const nb of neighbors(x, y)) {
            if (nb.cell) nb.cell.heat = Math.min(120, nb.cell.heat + 8);
          }
        } else {
          c.heat = Math.max(0, c.heat - 5);
        }
      }
    }

    // 2. Valves cool neighbors & generate steam shield
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c || c.type !== "valve" || c.torque <= 0 || c.locked > 0) continue;
        c.pulseAnim = 1.0;
        const shield = Math.round(8 * Math.min(2.5, c.torque));
        state.lastTurnShield += shield;
        state.totalShield += shield;
        c.heat = Math.max(0, c.heat - 24);
        for (const nb of neighbors(x, y)) {
          if (nb.cell) nb.cell.heat = Math.max(0, nb.cell.heat - 24);
        }
        state.events.push({ type: "shield", x, y, value: shield });
      }
    }

    // 3. Check overheats
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (c && c.heat >= 100 && c.type !== "boiler") {
          c.locked = 2;
          c.heat = 35;
          c.pulseAnim = 1.0;
          state.overheats++;
          state.events.push({ type: "overheat", x, y, value: 0 });
        }
      }
    }

    // 4. Pistons fire along facing axis (amplified by Amber Lenses)
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c || c.type !== "piston" || c.torque <= 0 || c.locked > 0) continue;
        c.pulseAnim = 1.0;
        const d = DIRS[c.rot];
        let mult = 1.0;
        let lx = x + d.dx;
        let ly = y + d.dy;
        let hitLens = null;
        while (lx >= 0 && lx < GRID_SIZE && ly >= 0 && ly < GRID_SIZE) {
          const rayCell = state.grid[ly][lx];
          if (rayCell && rayCell.type === "lens") {
            mult *= 1.8;
            rayCell.pulseAnim = 1.0;
            hitLens = { x: lx, y: ly };
          }
          lx += d.dx;
          ly += d.dy;
        }
        const dmg = Math.round(10 * c.torque * mult);
        state.lastTurnDamage += dmg;
        state.totalDamage += dmg;
        state.events.push({
          type: "piston",
          x,
          y,
          dx: d.dx,
          dy: d.dy,
          amplified: mult > 1.01,
          lens: hitLens,
          value: dmg,
        });
      }
    }

    // 5. Springs charge & release bursts at 3/3
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (!c || c.type !== "spring" || c.torque <= 0 || c.locked > 0) continue;
        c.charge++;
        c.pulseAnim = 0.7;
        if (c.charge >= 3) {
          c.charge = 0;
          c.pulseAnim = 1.0;
          const dmg = Math.round(36 * c.torque);
          state.lastTurnDamage += dmg;
          state.totalDamage += dmg;
          state.events.push({ type: "spring_burst", x, y, value: dmg });
        } else {
          state.events.push({ type: "spring_charge", x, y, value: c.charge });
        }
      }
    }

    // Apply damage to practice automaton dummy
    if (state.lastTurnDamage > 0) {
      state.targetHp -= state.lastTurnDamage;
      while (state.targetHp <= 0) {
        state.targetsDefeated++;
        state.targetHp += state.targetMaxHp;
      }
    }

    return {
      turn: state.turn,
      damage: state.lastTurnDamage,
      shield: state.lastTurnShield,
      events: state.events,
    };
  }

  function countParts() {
    let n = 0;
    let powered = 0;
    for (let y = 0; y < GRID_SIZE; y++) {
      for (let x = 0; x < GRID_SIZE; x++) {
        const c = state.grid[y][x];
        if (c) {
          n++;
          if (c.torque > 0) powered++;
        }
      }
    }
    return { total: n, powered };
  }

  loadPreset("spring_battery");

  return {
    state,
    loadPreset,
    placePart,
    rotatePart,
    propagatePower,
    stepPulse,
    countParts,
  };
}
