// Biela & Bruma — Procedural Clockwork & Steam Web Audio API Engine
export function createClockworkAudio() {
  let ctx = null;
  let muted = false;

  function ensureCtx() {
    if (muted) return null;
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function playTone(freq, dur, type = "sine", vol = 0.14, freqEnd = null) {
    const c = ensureCtx();
    if (!c) return;
    const now = c.currentTime;
    const osc = c.createOscillator();
    const gain = c.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (freqEnd) osc.frequency.exponentialRampToValueAtTime(freqEnd, now + dur);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(vol, now + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    osc.connect(gain).connect(c.destination);
    osc.start(now);
    osc.stop(now + dur + 0.02);
  }

  function playNoise(dur, vol = 0.09, cutoff = 1800) {
    const c = ensureCtx();
    if (!c) return;
    const now = c.currentTime;
    const len = Math.floor(c.sampleRate * dur);
    const buf = c.createBuffer(1, len, c.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
    const src = c.createBufferSource();
    src.buffer = buf;
    const filt = c.createBiquadFilter();
    filt.type = "bandpass";
    filt.frequency.value = cutoff;
    const gain = c.createGain();
    gain.gain.setValueAtTime(vol, now);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    src.connect(filt).connect(gain).connect(c.destination);
    src.start(now);
  }

  return {
    isMuted: () => muted,
    toggleMute: () => {
      muted = !muted;
      return muted;
    },
    playPlace: () => {
      playTone(520, 0.06, "triangle", 0.12, 680);
      playTone(1040, 0.04, "sine", 0.06);
    },
    playPulseTick: () => {
      playTone(860, 0.045, "triangle", 0.08, 420);
    },
    playPiston: (amplified = false) => {
      playTone(amplified ? 320 : 180, 0.14, "sawtooth", 0.11, 70);
      if (amplified) playTone(980, 0.18, "sine", 0.12, 1320);
    },
    playSpringBurst: () => {
      playTone(260, 0.28, "triangle", 0.16, 780);
      playTone(587.33, 0.32, "sine", 0.14, 1174.66);
    },
    playSteam: () => {
      playNoise(0.22, 0.08, 2600);
    },
    playOverheat: () => {
      playTone(140, 0.24, "square", 0.12, 82);
      playNoise(0.18, 0.1, 900);
    },
  };
}
