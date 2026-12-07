// 100% Procedural Web Audio API synthesizer — Ceramic bowl, glass chimes, linen tension, porcelain crack.
// Strictly lazy-initialized on user interaction; zero external assets.

const PENTATONIC_HZ = [
  293.66, // D4
  329.63, // E4
  392.00, // G4
  440.00, // A4
  493.88, // B4
  587.33, // D5
  659.25, // E5
  783.99, // G5
  880.00, // A5
];

export class SoundEngine {
  constructor() {
    this.ctx = null;
    this.muted = false;
    this.tensionOsc = null;
    this.tensionGain = null;
  }

  unlock() {
    if (this.muted) return;
    try {
      if (!this.ctx) {
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return;
        this.ctx = new AudioCtx();
      }
      if (this.ctx.state === 'suspended') {
        this.ctx.resume().catch(() => {});
      }
    } catch {
      // Safe fallback in restricted environments
    }
  }

  setMuted(muted) {
    this.muted = Boolean(muted);
    if (this.muted && this.tensionGain && this.ctx) {
      try {
        this.tensionGain.gain.setTargetAtTime(0, this.ctx.currentTime, 0.03);
      } catch {}
    }
  }

  toggleMute() {
    this.setMuted(!this.muted);
    return this.muted;
  }

  playCrystal(streak = 1, isAmber = false) {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    const idx = Math.min(Math.max(0, streak - 1), PENTATONIC_HZ.length - 1);
    const freq = PENTATONIC_HZ[idx] * (isAmber ? 1.5 : 1.0);

    // Primary glass/ceramic sine + gentle overtone
    const osc = this.ctx.createOscillator();
    const overtone = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    const overGain = this.ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(freq, now);
    overtone.type = 'triangle';
    overtone.frequency.setValueAtTime(freq * 2.756, now); // ceramic bowl partial

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(isAmber ? 0.18 : 0.13, now + 0.012);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + (isAmber ? 0.65 : 0.36));

    overGain.gain.setValueAtTime(0.0001, now);
    overGain.gain.exponentialRampToValueAtTime(0.035, now + 0.008);
    overGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.14);

    osc.connect(gain);
    overtone.connect(overGain);
    overGain.connect(gain);
    gain.connect(this.ctx.destination);

    osc.start(now);
    overtone.start(now);
    osc.stop(now + 0.7);
    overtone.stop(now + 0.2);
  }

  playCrackHit() {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;

    // Short filtered noise burst (ceramic snap) + low thud
    const bufferSize = Math.floor(this.ctx.sampleRate * 0.14);
    const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (bufferSize * 0.22));
    }

    const noise = this.ctx.createBufferSource();
    noise.buffer = buffer;

    const filter = this.ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(1450, now);
    filter.Q.setValueAtTime(2.0, now);

    const nGain = this.ctx.createGain();
    nGain.gain.setValueAtTime(0.24, now);
    nGain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);

    noise.connect(filter);
    filter.connect(nGain);
    nGain.connect(this.ctx.destination);
    noise.start(now);

    const thud = this.ctx.createOscillator();
    const tGain = this.ctx.createGain();
    thud.type = 'triangle';
    thud.frequency.setValueAtTime(155, now);
    thud.frequency.exponentialRampToValueAtTime(52, now + 0.18);
    tGain.gain.setValueAtTime(0.2, now);
    tGain.gain.exponentialRampToValueAtTime(0.001, now + 0.2);
    thud.connect(tGain);
    tGain.connect(this.ctx.destination);
    thud.start(now);
    thud.stop(now + 0.22);
  }

  playEnd(victory) {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    const notes = victory ? [392.0, 493.88, 587.33, 783.99] : [329.63, 293.66, 220.0];
    notes.forEach((hz, i) => {
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(hz, now + i * 0.11);
      gain.gain.setValueAtTime(0.0001, now + i * 0.11);
      gain.gain.exponentialRampToValueAtTime(0.11, now + i * 0.11 + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.11 + 0.7);
      osc.connect(gain);
      gain.connect(this.ctx.destination);
      osc.start(now + i * 0.11);
      osc.stop(now + i * 0.11 + 0.75);
    });
  }

  updateTension(pulling, rNorm) {
    if (this.muted || !this.ctx || this.ctx.state !== 'running') return;
    try {
      if (!this.tensionOsc) {
        this.tensionOsc = this.ctx.createOscillator();
        this.tensionGain = this.ctx.createGain();
        this.tensionOsc.type = 'sine';
        this.tensionOsc.frequency.value = 110;
        this.tensionGain.gain.value = 0;
        this.tensionOsc.connect(this.tensionGain);
        this.tensionGain.connect(this.ctx.destination);
        this.tensionOsc.start();
      }
      const now = this.ctx.currentTime;
      const targetGain = pulling ? 0.022 : 0.0;
      const targetFreq = 115 + (1 - rNorm) * 140;
      this.tensionOsc.frequency.setTargetAtTime(targetFreq, now, 0.05);
      this.tensionGain.gain.setTargetAtTime(targetGain, now, 0.04);
    } catch {}
  }
}
