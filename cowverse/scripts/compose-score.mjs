#!/usr/bin/env node
/**
 * COWVERSE launch film — score synthesised entirely in code (no samples).
 * Reads the film timeline so every hit lands on a visual event, writes public/audio/cowverse-score.wav.
 *   node scripts/compose-score.mjs
 */
import { writeFileSync, mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { CLICKS, DESIGN_EVENTS, DURATION, EVENTS, FPS, SHOTS } from "../motion/film/timeline.js";

const SR = 44100;
const LEN = DURATION / FPS + 1.5;
const N = Math.ceil(LEN * SR);
const L = new Float32Array(N), R = new Float32Array(N); // dry bus
const RL = new Float32Array(N), RR = new Float32Array(N); // reverb send
const s = (f) => f / FPS; // frame → seconds
const BPM = 100, BEAT = 60 / BPM;

// deterministic randomness
let seed = 20261119;
const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const midi = (n) => 440 * Math.pow(2, (n - 69) / 12);

function put(i, l, r, send = 0) {
  if (i < 0 || i >= N) return;
  L[i] += l; R[i] += r;
  if (send) { RL[i] += l * send; RR[i] += r * send; }
}
const panLR = (p) => [Math.cos((p + 1) * Math.PI / 4), Math.sin((p + 1) * Math.PI / 4)];

/* ---------------- instruments ---------------- */

/** Warm pad: detuned saws through a moving one-pole low-pass, slow envelope. */
function pad(t0, dur, notes, gain = 0.06, { attack = 1.2, release = 1.8, cutoff = 900, send = 0.6 } = {}) {
  const i0 = Math.floor(t0 * SR), n = Math.floor((dur + release) * SR);
  const voices = [];
  for (const m of notes) for (const d of [-7, 0, 6]) voices.push({ f: midi(m) * Math.pow(2, d / 1200), ph: rnd(), pan: (rnd() - 0.5) * 0.9 });
  let lpL = 0, lpR = 0;
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    const env = Math.min(1, t / attack) * (t > dur ? Math.exp(-(t - dur) / (release / 3)) : 1);
    let l = 0, r = 0;
    for (const v of voices) {
      v.ph += v.f / SR; v.ph -= Math.floor(v.ph);
      const saw = 2 * v.ph - 1;
      const [pl, pr] = panLR(v.pan);
      l += saw * pl; r += saw * pr;
    }
    const c = cutoff * (0.75 + 0.25 * Math.sin(t * 0.7));
    const a = 1 - Math.exp(-2 * Math.PI * c / SR);
    lpL += a * (l - lpL); lpR += a * (r - lpR);
    const g = gain * env / voices.length * 3;
    put(i0 + k, lpL * g, lpR * g, send);
  }
}

/** Soft pluck: sine + octave partial with exponential decay and a tiny pitch drop. */
function pluck(t0, m, gain = 0.12, pan = 0, decay = 0.35, send = 0.35) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(decay * 5 * SR), f = midi(m);
  const [pl, pr] = panLR(pan);
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    const env = Math.min(1, t / 0.004) * Math.exp(-t / decay);
    const ph = 2 * Math.PI * f * t * (1 - 0.002 * Math.exp(-t * 40));
    const v = (Math.sin(ph) + 0.35 * Math.sin(2 * ph) + 0.12 * Math.sin(3 * ph)) * env * gain;
    put(i0 + k, v * pl, v * pr, send);
  }
}

function kick(t0, gain = 0.5) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(0.5 * SR);
  let ph = 0;
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    const f = 45 + 95 * Math.exp(-t * 28);
    ph += 2 * Math.PI * f / SR;
    const v = Math.sin(ph) * Math.exp(-t * 7) * gain;
    put(i0 + k, v, v, 0.05);
  }
}

function noiseBurst(t0, dur, gain, { hp = 6000, pan = 0, send = 0.1, shape = 30 } = {}) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(dur * SR);
  let prev = 0, hpOut = 0;
  const a = Math.exp(-2 * Math.PI * hp / SR);
  const [pl, pr] = panLR(pan);
  for (let k = 0; k < n; k++) {
    const x = rnd() * 2 - 1;
    hpOut = a * (hpOut + x - prev); prev = x;
    const v = hpOut * Math.exp(-(k / SR) * shape) * gain;
    put(i0 + k, v * pl, v * pr, send);
  }
}

/** Band-pass noise sweep (state-variable filter) — wind, risers, whooshes. */
function sweep(t0, dur, f0, f1, gain, { q = 1.4, send = 0.5, curve = 1 } = {}) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(dur * SR);
  let low = 0, band = 0;
  for (let k = 0; k < n; k++) {
    const u = k / n;
    const f = f0 * Math.pow(f1 / f0, Math.pow(u, curve));
    const F = 2 * Math.sin(Math.PI * Math.min(f, SR / 6) / SR);
    const x = rnd() * 2 - 1;
    low += F * band; const high = x - low - band / q; band += F * high;
    const env = Math.sin(Math.PI * Math.min(1, u * 1.05)) ** 1.5;
    const v = band * env * gain;
    put(i0 + k, v * (0.8 + 0.2 * Math.sin(u * 9)), v * (0.8 + 0.2 * Math.cos(u * 7)), send);
  }
}

/** Bell / chime: inharmonic partials. */
function bell(t0, m, gain = 0.1, pan = 0, decay = 1.6) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(decay * 4 * SR), f = midi(m);
  const parts = [[1, 1], [2.76, 0.45], [5.4, 0.22], [8.93, 0.1]];
  const [pl, pr] = panLR(pan);
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    let v = 0;
    for (const [r, a] of parts) v += Math.sin(2 * Math.PI * f * r * t) * a * Math.exp(-t / (decay / r ** 0.6));
    v *= Math.min(1, t / 0.002) * gain;
    put(i0 + k, v * pl, v * pr, 0.6);
  }
}

function click(t0, gain = 0.18) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(0.05 * SR);
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    const v = Math.sin(2 * Math.PI * 1750 * t) * Math.exp(-t * 140) * gain;
    put(i0 + k, v, v, 0.15);
  }
}

/** Rising tone glide (morph swell / scan riser). */
function glide(t0, dur, m0, m1, gain = 0.08, send = 0.5) {
  const i0 = Math.floor(t0 * SR), n = Math.floor(dur * SR);
  let ph = 0;
  for (let k = 0; k < n; k++) {
    const u = k / n;
    const f = midi(m0 + (m1 - m0) * u * u);
    ph += 2 * Math.PI * f / SR;
    const env = Math.sin(Math.PI * u) ** 2;
    const v = (Math.sin(ph) + 0.3 * Math.sin(ph * 2.01)) * env * gain;
    put(i0 + k, v, v * 0.95, send);
  }
}

function impact(t0, gain = 0.6) {
  kick(t0, gain);
  noiseBurst(t0, 0.6, gain * 0.35, { hp: 900, send: 0.5, shape: 6 });
  pad(t0, 0.2, [26, 38], gain * 0.6, { attack: 0.005, release: 1.4, cutoff: 300, send: 0.3 });
}

/* ---------------- arrangement ---------------- */

const CH = {
  Dmaj7: [50, 54, 57, 61], Bm7: [47, 50, 54, 57], Gmaj7: [43, 47, 50, 54], A6: [45, 49, 52, 54],
  Em7: [40, 47, 50, 55], Dm: [38, 50, 53, 57], Bb: [46, 50, 53, 58], Dbig: [38, 50, 54, 57, 62, 66],
};
const PENTA = [62, 64, 66, 69, 71, 74, 76, 78, 81];

// HOOK — airy pad, shimmer arps, riser into the dive
const hookEnd = s(SHOTS.hook[1]);
pad(0, 4.8, CH.Dmaj7, 0.05, { attack: 2.2, cutoff: 700 });
pad(4.8, 4.6, CH.Bm7, 0.05, { attack: 1.4, cutoff: 800 });
for (let t = 0.6; t < hookEnd - 0.8; t += BEAT / 2) pluck(t, PENTA[Math.floor(rnd() * PENTA.length)] + 12, 0.03 + rnd() * 0.02, (rnd() - 0.5) * 1.4, 0.5, 0.7);
sweep(s(EVENTS.diveIntoLab) - 1.4, 2.0, 300, 7000, 0.35, { curve: 2, send: 0.4 });
impact(hookEnd, 0.55);

// SETUP — pad progression, heartbeat pulse, wind when the snow diorama rises
const setupEnd = s(SHOTS.setup[1]);
[["Gmaj7", 0], ["Dmaj7", 1], ["Em7", 2], ["A6", 3]].forEach(([c, i]) => pad(hookEnd + i * 3.5, 3.6, CH[c], 0.05, { attack: 0.9, cutoff: 950 }));
for (let t = hookEnd + BEAT * 2; t < setupEnd; t += BEAT * 2) kick(t, 0.18);
sweep(s(EVENTS.snowRise) - 0.3, 6.5, 500, 1400, 0.16, { q: 0.8, curve: 1 });
sweep(s(EVENTS.snowRise) + 4, 7, 900, 500, 0.12, { q: 0.8, curve: 1 });

// DESIGN — groove: kick, offbeat hats, pluck arpeggio; swell + click on every trait change
const designStart = s(SHOTS.design[0]), expStart = s(SHOTS.experiment[0]);
const prog4 = ["Dmaj7", "Bm7", "Gmaj7", "A6"];
for (let bar = 0, t = designStart; t < expStart; bar++, t += BEAT * 4) {
  const ch = CH[prog4[bar % 4]];
  pad(t, BEAT * 4, ch, 0.04, { attack: 0.3, release: 0.8, cutoff: 1300, send: 0.5 });
  for (let b = 0; b < 4; b++) {
    if (b % 2 === 0) kick(t + b * BEAT, 0.32);
    noiseBurst(t + b * BEAT + BEAT / 2, 0.06, 0.06, { hp: 7000, pan: 0.3 });
    for (let e = 0; e < 2; e++) pluck(t + b * BEAT + e * BEAT / 2, ch[(b * 2 + e) % ch.length] + 24, 0.05, e ? 0.4 : -0.4, 0.22, 0.3);
  }
}
for (const e of DESIGN_EVENTS) {
  glide(s(e.frame) - 0.1, 0.9, 62, 74 + e.level * 3, 0.07);
  bell(s(e.frame) + 0.05, 74 + e.level * 5, 0.06, 0.2, 1.0);
}
for (const f of CLICKS) click(s(f));

// EXPERIMENT — scan riser, result chime, calmer bed
const scanStart = s(EVENTS.startClick), scanEnd = s(EVENTS.scanEnd), report = s(EVENTS.reportIn);
sweep(scanStart, scanEnd - scanStart + 0.2, 200, 9000, 0.3, { curve: 1.6, q: 2 });
glide(scanStart, scanEnd - scanStart + 0.2, 45, 69, 0.07);
for (let t = scanStart; t < scanEnd; t += BEAT / 2) click(t, 0.05);
[62, 66, 69, 74, 78].forEach((m, i) => bell(report + 0.6 + i * 0.09, m, 0.07, (i - 2) * 0.3, 1.8));
pad(report, s(SHOTS.experiment[1]) - report, CH.Dmaj7, 0.045, { attack: 0.8, cutoff: 1100 });
for (let t = report + 1.2; t < s(SHOTS.experiment[1]) - 0.3; t += BEAT) pluck(t, CH.Dmaj7[Math.floor(rnd() * 4)] + 24, 0.035, (rnd() - 0.5), 0.4, 0.6);

// REVEAL — dark drone, heartbeat, light materialises (big swell), highlight chime, montage hits
const rv = s(SHOTS.reveal[0]), mat = s(EVENTS.revealMaterialise), mont = s(EVENTS.montage), rvEnd = s(SHOTS.reveal[1]);
pad(rv, mat - rv, CH.Dm, 0.05, { attack: 0.6, release: 1.2, cutoff: 500 });
pad(rv + 2.5, mat - rv - 2.5, CH.Bb, 0.035, { attack: 1.2, release: 1.0, cutoff: 500 });
for (let t = rv + 0.4; t < mat - 0.3; t += 0.85) { kick(t, 0.22); kick(t + 0.22, 0.14); }
sweep(mat - 2.2, 2.4, 200, 6000, 0.28, { curve: 2.2 });
impact(mat, 0.45);
pad(mat, mont - mat, CH.Dmaj7.map((m) => m + 12), 0.055, { attack: 0.25, cutoff: 1800, send: 0.8 });
for (let i = 0; i < 24; i++) bell(mat + 0.1 + i * 0.11, PENTA[i % PENTA.length] + 12, 0.025, (rnd() - 0.5) * 1.6, 1.2);
bell(s(EVENTS.revealHighlight), 81, 0.08, 0, 2.2);
[["Gmaj7", 0], ["A6", 1], ["Dbig", 2]].forEach(([c, i]) => pad(mont + i * 1.6, i === 2 ? rvEnd - mont - 3.2 : 1.6, CH[c].map((m) => m + 12), 0.06, { attack: 0.15, release: 1.4, cutoff: 2200, send: 0.7 }));
[EVENTS.montage + 20, EVENTS.montage + 40, EVENTS.montage + 46].forEach((f, i) => { kick(s(f), 0.4); bell(s(f), [69, 74, 78][i], 0.07, (i - 1) * 0.5, 1.6); });

// TECH — light, curious sequence + typing ticks + step blips
const tech = s(SHOTS.tech[0]), techEnd = s(SHOTS.tech[1]);
for (let bar = 0, t = tech; t < techEnd; bar++, t += BEAT * 4) {
  const ch = CH[prog4[(bar + 1) % 4]];
  pad(t, BEAT * 4, ch, 0.035, { attack: 0.2, release: 0.6, cutoff: 1600 });
  for (let b = 0; b < 8; b++) pluck(t + b * BEAT / 2, ch[b % ch.length] + 24 + (b % 3 === 0 ? 12 : 0), 0.045, b % 2 ? 0.5 : -0.5, 0.18, 0.25);
  kick(t, 0.25); kick(t + BEAT * 2, 0.2);
}
for (let f = SHOTS.tech[0] + 20; f < SHOTS.tech[0] + 80; f += 2) click(s(f), 0.03 + 0.02 * rnd());
[84, 106, 128, 150].forEach((d, i) => bell(s(SHOTS.tech[0] + d), 74 + i * 2, 0.04, 0.3, 0.8));
sweep(s(EVENTS.techLineup) - 0.8, 1.2, 400, 5000, 0.2, { curve: 2 });

// END — logo chord, long tail
const endT = s(EVENTS.logo);
sweep(endT - 1.0, 1.2, 300, 8000, 0.25, { curve: 2 });
impact(endT, 0.4);
pad(endT, s(SHOTS.end[1]) - endT, CH.Dbig, 0.07, { attack: 0.05, release: 2.5, cutoff: 2400, send: 0.9 });
[62, 66, 69, 74, 78, 81, 86].forEach((m, i) => bell(endT + i * 0.07, m, 0.05, (i - 3) * 0.25, 2.6));

/* ---------------- reverb (Schroeder) + master ---------------- */

function reverb(input, delays, ap) {
  const out = new Float32Array(N);
  for (const [d, fb] of delays) {
    const buf = new Float32Array(d); let idx = 0, lp = 0;
    for (let i = 0; i < N; i++) {
      const y = buf[idx];
      lp = lp * 0.3 + y * 0.7;
      buf[idx] = input[i] + lp * fb;
      out[i] += y;
      idx = (idx + 1) % d;
    }
  }
  for (const [d, g] of ap) {
    const buf = new Float32Array(d); let idx = 0;
    for (let i = 0; i < N; i++) {
      const b = buf[idx]; const x = out[i];
      const y = -g * x + b;
      buf[idx] = x + g * y;
      out[i] = y;
      idx = (idx + 1) % d;
    }
  }
  return out;
}
const wetL = reverb(RL, [[1557, 0.84], [1617, 0.83], [1491, 0.85], [1422, 0.84]], [[225, 0.5], [556, 0.5]]);
const wetR = reverb(RR, [[1617, 0.84], [1557, 0.83], [1422, 0.85], [1491, 0.84]], [[341, 0.5], [441, 0.5]]);

let peak = 0;
for (let i = 0; i < N; i++) {
  L[i] = Math.tanh((L[i] + wetL[i] * 0.22) * 1.1);
  R[i] = Math.tanh((R[i] + wetR[i] * 0.22) * 1.1);
  peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
}
const norm = 0.89 / peak;
const fadeOut = Math.floor(1.2 * SR);
const pcm = Buffer.alloc(N * 4);
for (let i = 0; i < N; i++) {
  const f = Math.min(1, i / (0.05 * SR)) * Math.min(1, (N - i) / fadeOut);
  pcm.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i] * norm * f)) * 32767), i * 4);
  pcm.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i] * norm * f)) * 32767), i * 4 + 2);
}
const header = Buffer.alloc(44);
header.write("RIFF", 0); header.writeUInt32LE(36 + pcm.length, 4); header.write("WAVE", 8);
header.write("fmt ", 12); header.writeUInt32LE(16, 16); header.writeUInt16LE(1, 20); header.writeUInt16LE(2, 22);
header.writeUInt32LE(SR, 24); header.writeUInt32LE(SR * 4, 28); header.writeUInt16LE(4, 32); header.writeUInt16LE(16, 34);
header.write("data", 36); header.writeUInt32LE(pcm.length, 40);

const out = resolve(dirname(fileURLToPath(import.meta.url)), "../public/audio/cowverse-score.wav");
mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, Buffer.concat([header, pcm]));
console.log(`score → ${out} (${LEN.toFixed(1)} s, peak normalised from ${peak.toFixed(2)})`);
