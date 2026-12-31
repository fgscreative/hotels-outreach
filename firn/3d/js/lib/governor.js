// Resolution governor v2 (0.35, branch perf-governor-v2).
//
// The canvas's pixel count moves along fixed steps (100 / 85 / 70 / 60 / 50 %
// of the profile's ratio). Down quickly, up slowly, and it notices when going
// down did not help.
//
// The logic comes from the studio's perf kit (8 Dec 2026, itself read off the
// UnrealTwin viewer) with the fixes of the review of the same day:
//   • the target is the interval this loop can really reach (the display's
//     tick × the ticks one frame takes under the fps cap), never a constant:
//     a 90 Hz phone under a 60 cap draws every 22 ms and is not slow
//   • only intervals between two frames drawn back to back are fed in (the
//     runtime sees to that), and a window is one second of drawn time, so a
//     pause between two scroll bursts is never counted as a slow frame
//   • windows marked busy (models loading, grains growing, pipelines
//     compiling) decide nothing
//   • "did it help?" is asked only when the answer comes promptly: on a
//     scroll-driven page the scene a few seconds later is a different scene
//   • after a raise that was taken back at once, raising waits (a timed
//     memory in place of the old controller's permanent one)
//   • a step is taken only when it would really change the pixel count (the
//     pixel floor may already hold the canvas)
//
// 0.35.1 (branch first-light-perf), from Geode Habits' governor (PERFORMANCE.md 6.6):
//   • a window with a compile spike (one frame over max(45 ms, 2.5 × target)) is judged without its
//     spikes: the first time a shader or a chapter appears is not the scene's cost
//   • deferApply: a decided step is only a proposal until the runtime applies it (it waits for the
//     scroll to rest, since a step rebuilds every buffer); frames in between decide nothing, and the
//     "did it help?" clock starts when the step is applied
//
// Plain values in, plain values out: tested in Node (test/governor.test.mjs).

export const STEPS = [1, 0.85, 0.7, 0.6, 0.5];

const DEFAULTS = {
  minScale: 0.5,          // 0.7 on phones
  targetMs: 1000 / 60,    // set by the runtime every frame (targetInterval)
  windowMs: 1000,         // of drawn time
  maxFrameMs: 250,        // longer = a hitch (tab switch, GC): ignored
  slowFactor: 1.1,
  slowWindows: 2,
  helpedFactor: 0.9,      // a step helped when the frame OR the GPU time fell by 10 %
  checkWithinMs: 3000,    // the window after a step must close this soon, or the question is dropped
  raiseAfterMs: 8000,     // of drawn time with headroom
  probeAfterMs: 20000,    // without a GPU reading: on-target this long, then try one step up
  settleMs: 500,          // ignore frames right after a change (buffers are rebuilt)
  gpuIdleShare: 0.75,     // 0.5 on phones
  blockMs: 30000,         // after a step down that did not help; doubles up to maxBlockMs
  maxBlockMs: 120000,
  spikeMs: 45,            // a frame over max(spikeMs, spikeFactor × target) is a spike (a compile, a first appearance)
  spikeFactor: 2.5,
  deferApply: false,      // true: moveTo only proposes; the runtime calls applied(now) when the step is really drawn
  gpuTrustFactor: 2,      // 0.35.3: a wall-clock GPU reading above this × the frame time is a queue, not a cost: ignored
  maxReversals: 4,        // 0.35.3: after this many changes of direction, no more raises this visit (Igloo); 0 = off
};

export class Governor {
  constructor(options = {}) {
    this.o = { ...DEFAULTS, ...options };
    this.lowestStep = STEPS.findIndex((s) => s <= this.o.minScale + 1e-6);
    if (this.lowestStep < 0) this.lowestStep = STEPS.length - 1;
    this.reset();
  }

  get scale() { return STEPS[this.step]; }
  /** The scale one step further down (what the runtime tests against the pixel floor). */
  get lower() { return STEPS[Math.min(this.lowestStep, this.step + 1)]; }

  reset() {
    this.step = 0;
    this.slowCount = 0;
    this.fastMs = 0;
    this.check = null;          // { fromStep, beforeMs, beforeGpu, by } after a step down
    this.blockedUntil = 0;      // no steps down before this
    this.blockMs = this.o.blockMs;
    this.raiseBlockedUntil = 0; // no steps up before this
    this.raiseBlockMs = this.o.blockMs;
    this.raisedAt = -Infinity;
    this.settleUntil = 0;
    this.last = null;           // the last closed window: { ms, gpu, busy }
    this.pending = false;       // deferApply: a step decided, not yet drawn
    this.log = [];
    this.lastDir = 0;           // 0.35.3: +1 down, −1 up (the last step's direction)
    this.reversals = 0;
    this.settled = false;       // 0.35.3: true after maxReversals: lowering only
    this.gpuDistrusted = 0;     // 0.35.3: windows whose GPU reading was ignored
    this.clearWindow();
  }

  setTarget(ms) { if (ms > 0 && Number.isFinite(ms)) this.o.targetMs = ms; }
  clearWindow() { this.win = { frames: 0, ms: 0, gpuMs: 0, gpuN: 0, busy: false, spikes: 0, spikeMs: 0 }; }

  /** deferApply: the step proposed last is drawn from now on. */
  applied(now) {
    if (!this.pending) return;
    this.pending = false;
    this.settleUntil = now + this.o.settleMs;
    if (this.check) this.check.by = now + this.o.settleMs + this.o.checkWithinMs;
    this.clearWindow();
  }

  /**
   * Call for every frame drawn right after another drawn frame.
   *   frameMs   time since the previous drawn frame
   *   now       performance.now()
   *   gpuMs     optional GPU time of one frame
   *   busy      true while assets load, grains grow or pipelines compile
   *   canLower  false when one step down would not remove pixels (floor reached)
   * Returns the new scale when it changes, otherwise null.
   */
  sample(frameMs, now, { gpuMs, busy = false, canLower = true } = {}) {
    if (this.pending || !(frameMs > 0) || frameMs > this.o.maxFrameMs || now < this.settleUntil) { this.clearWindow(); return null; }
    const w = this.win;
    w.frames += 1; w.ms += frameMs; w.busy ||= busy;
    if (frameMs > Math.max(this.o.spikeMs, this.o.spikeFactor * this.o.targetMs)) { w.spikes += 1; w.spikeMs += frameMs; }
    if (Number.isFinite(gpuMs)) { w.gpuMs += gpuMs; w.gpuN += 1; }
    if (w.ms < this.o.windowMs) return null;
    // spikes are left out of the average (a window that is all spikes is a slow scene, not a spike)
    const calm = w.frames - w.spikes;
    const avgMs = w.spikes && calm >= Math.max(3, w.frames * 0.5) ? (w.ms - w.spikeMs) / calm : w.ms / w.frames;
    const avgGpu = w.gpuN ? w.gpuMs / w.gpuN : null, spanMs = w.ms, wasBusy = w.busy;
    this.clearWindow();
    this.last = { ms: avgMs, gpu: avgGpu, busy: wasBusy };
    return this.decide(avgMs, avgGpu, now, { busy: wasBusy, canLower, spanMs });
  }

  decide(avgMs, avgGpu, now, { busy = false, canLower = true, spanMs = this.o.windowMs } = {}) {
    const o = this.o;
    // 0.35.3 (LUCERRÁ Lab's check): a wall-clock GPU reading far above the frame time measures frames waiting in
    // the queue, not the GPU's work; leave it out, and the frame time decides (as without any reading)
    if (avgGpu != null && o.gpuTrustFactor > 0 && avgGpu > avgMs * o.gpuTrustFactor) { avgGpu = null; this.gpuDistrusted++; }
    if (this.last) this.last.gpuTrusted = avgGpu != null;
    // a busy window says nothing about the scene: no step, and a pending question is dropped
    if (busy) { this.check = null; this.slowCount = 0; this.fastMs = 0; return null; }

    // 1. Did the last step down help?
    if (this.check) {
      const c = this.check; this.check = null;
      if (now <= c.by) {
        const frameHelped = avgMs <= c.beforeMs * o.helpedFactor;
        const gpuHelped = avgGpu != null && c.beforeGpu != null && avgGpu <= c.beforeGpu * o.helpedFactor;
        if (!frameHelped && !gpuHelped) {
          this.blockedUntil = now + this.blockMs;
          this.blockMs = Math.min(this.blockMs * 2, o.maxBlockMs);
          return this.moveTo(c.fromStep, now, 'step down did not help: cost is not pixels');
        }
      }
    }

    // 2. Too slow: lower, unless blocked or nothing is left to take away.
    if (avgMs > o.targetMs * o.slowFactor) {
      this.fastMs = 0;
      this.slowCount += 1;
      if (this.slowCount < o.slowWindows || now < this.blockedUntil || this.step >= this.lowestStep || !canLower) return null;
      this.slowCount = 0;
      // slow right after a raise: that size is too much for now
      if (now - this.raisedAt < 5000) {
        this.raiseBlockedUntil = now + this.raiseBlockMs;
        this.raiseBlockMs = Math.min(this.raiseBlockMs * 2, o.maxBlockMs);
        return this.moveTo(this.step + 1, now, `slow after the raise: ${avgMs.toFixed(1)} ms`);
      }
      this.check = { fromStep: this.step, beforeMs: avgMs, beforeGpu: avgGpu, by: now + o.settleMs + o.checkWithinMs };
      return this.moveTo(this.step + 1, now, `slow: ${avgMs.toFixed(1)} ms against ${o.targetMs.toFixed(1)}`);
    }
    this.slowCount = 0;

    // 3. Headroom: raise after a steady stretch of it.
    if (this.step > 0 && now >= this.raiseBlockedUntil && !this.settled) {
      const grow = STEPS[this.step - 1] / STEPS[this.step];
      const onTarget = avgMs <= o.targetMs * 1.05;
      // with a GPU reading: would the GPU still have room at the next size up? (cost ∝ area)
      const roomy = avgGpu != null ? onTarget && avgGpu * grow * grow < avgMs * o.gpuIdleShare : avgMs * grow * grow < o.targetMs * 0.9;
      if (roomy) {
        this.fastMs += spanMs;
        if (this.fastMs >= o.raiseAfterMs) { this.fastMs = 0; this.raisedAt = now; return this.moveTo(this.step - 1, now, 'headroom'); }
        return null;
      }
      // no GPU reading and frames locked to the display: after a long on-target stretch, try
      if (avgGpu == null && onTarget) {
        this.fastMs += spanMs;
        if (this.fastMs >= o.probeAfterMs) { this.fastMs = 0; this.raisedAt = now; return this.moveTo(this.step - 1, now, 'on target for long: trying one step up'); }
        return null;
      }
    }
    this.fastMs = 0;
    return null;
  }

  moveTo(step, now, why) {
    step = Math.max(0, Math.min(this.lowestStep, step));
    if (step === this.step) return null;
    const dir = step > this.step ? 1 : -1;
    if (this.lastDir && dir !== this.lastDir) {
      this.reversals++;
      if (this.o.maxReversals > 0 && this.reversals >= this.o.maxReversals && !this.settled) { this.settled = true; why += `; ${this.reversals} reversals: no more raises this visit`; }
    }
    this.lastDir = dir;
    this.step = step;
    this.settleUntil = now + this.o.settleMs;
    if (this.o.deferApply) this.pending = true;
    this.clearWindow();
    this.log.push({ t: Math.round(now), scale: this.scale, why });
    if (this.log.length > 60) this.log.shift();
    return this.scale;
  }

  snapshot(now = 0) {
    return {
      scale: this.scale, pending: this.pending, targetMs: this.o.targetMs, window: this.last,
      blockedForMs: Math.max(0, Math.round(this.blockedUntil - now)), raiseBlockedForMs: Math.max(0, Math.round(this.raiseBlockedUntil - now)),
      reversals: this.reversals, settled: this.settled, gpuDistrusted: this.gpuDistrusted,
      log: this.log.slice(),
    };
  }
}

// ── the display's tick ───────────────────────────────────────────────────────
// requestAnimationFrame ticks arrive at the display's rate while nothing heavy
// is drawn; behind a heavy frame they can arrive late. So the estimate prefers
// ticks that followed a tick without drawing, and falls back to all ticks.
export function createTickClock({ keep = 90, maxGapMs = 70 } = {}) {
  const idle = [], any = [];
  let last = null;
  const p10 = (a) => [...a].sort((x, y) => x - y)[Math.floor((a.length - 1) * 0.1)];
  return {
    /** every requestAnimationFrame tick; drewBefore: the tick before this one drew a frame */
    tick(now, drewBefore) {
      const prev = last; last = now;
      if (prev === null) return;
      const dt = now - prev;
      if (!(dt > 2) || dt > maxGapMs) return;
      const a = drewBefore ? any : idle;
      a.push(dt); if (a.length > keep) a.shift();
      if (!drewBefore) { any.push(dt); if (any.length > keep) any.shift(); }
    },
    /** ms per display tick, or null while unknown */
    get ms() { return idle.length >= 20 ? p10(idle) : any.length >= 30 ? p10(any) : null; },
    get sure() { return idle.length >= 20; },
  };
}

// The interval between two frames this loop can reach at best, on average: the display's tick, the fps
// cap's interval (since 0.35.1 the cap is a pacer that holds the cap's rate on any refresh rate: 60 on a
// 90 Hz screen alternates one and two ticks), and never less than the profile's target rate.
export function targetInterval(tickMs, fpsCap = 0, targetFps = 60) {
  const v = tickMs > 0 ? tickMs : 1000 / 60;
  return Math.max(v, fpsCap > 0 ? 1000 / fpsCap : 0, 1000 / (targetFps || 60));
}

// ── the pacer (0.35.1) ───────────────────────────────────────────────────────
// Holds a frame rate below the display's on any refresh rate. The rule before 0.35.1 skipped a tick when
// less than 1000 / cap − 2 ms had passed, so a 60 cap gave 45 fps at 90 Hz, 48 at 144 Hz, 37.5 at 75 Hz.
// Here a frame is due at a fixed rhythm (next += interval) and a tick may take it when it is at most 40 % of
// a tick early; a long gap (a pause, a hidden tab) starts the rhythm again instead of catching up.
export function createPacer() {
  let next = -Infinity;
  return {
    due(now, intervalMs, tickMs) {
      if (!(intervalMs > 0)) return true;
      const slack = 0.4 * (tickMs > 0 ? tickMs : 1000 / 60);
      if (now < next - slack) return false;
      next = now - next > intervalMs ? now + intervalMs : next + intervalMs;
      return true;
    },
    reset() { next = -Infinity; },
  };
}
