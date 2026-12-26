// Часы страницы под управлением съёмки: кадры, таймеры, анимации CSS и ролики идут шагами.
// free — всё идёт само (объёмные сцены при этом не рисуются), hold — страница стоит и двигается только по shot().
(() => {
  const real = { now: performance.now.bind(performance), raf: requestAnimationFrame.bind(window), later: setTimeout.bind(window), Date };
  const born = Date.now(), frames = new Map(), timers = new Map(), dropped = new Set();
  let T = 0, mode = 'free', off = false, blind = false, ids = 1, was = real.now();

  performance.now = () => T;
  window.Date = class extends real.Date { constructor(...a) { if (a.length) super(...a); else super(born + T); } static now() { return born + T; } };
  window.requestAnimationFrame = (f) => { frames.set(++ids, f); return ids; };
  window.cancelAnimationFrame = (id) => { frames.delete(id); dropped.add(id); };
  const add = (f, ms, every, a) => { timers.set(++ids, { at: T + Math.max(0, +ms || 0), every, f, a }); return ids; };
  window.setTimeout = (f, ms, ...a) => add(f, ms, 0, a);
  window.setInterval = (f, ms, ...a) => add(f, ms, Math.max(4, +ms || 4), a);
  window.clearTimeout = window.clearInterval = (id) => { timers.delete(id); };
  const safe = (f, ...a) => { try { f(...a); } catch (e) { console.error('кадр: ' + (e.stack || e)); } };

  // Ролики и песня: место считает эта страница, настоящая перемотка нужна только снятому кадру.
  const M = HTMLMediaElement.prototype, own = Object.getOwnPropertyDescriptor(M, 'currentTime'), reel = new Map();
  const of = (m) => { let s = reel.get(m); if (!s) reel.set(m, s = { on: false, t: null, said: 0 }); return s; };
  const say = (m, ...names) => names.forEach((n) => queueMicrotask(() => m.dispatchEvent(new Event(n))));
  M.play = function () { const s = of(this); if (!s.on) { s.on = true; if (s.t === null) s.t = own.get.call(this); if (this.preload !== 'auto') this.preload = 'auto'; say(this, 'play', 'playing'); } return Promise.resolve(); };
  M.pause = function () { const s = of(this); if (s.on) { s.on = false; say(this, 'pause'); } };
  Object.defineProperty(M, 'paused', { configurable: true, get() { return !of(this).on; } });
  Object.defineProperty(M, 'currentTime', { configurable: true, get() { return of(this).t ?? own.get.call(this); }, set(v) { of(this).t = +v; if (mode === 'free' || this.tagName === 'AUDIO') say(this, 'seeked'); } });
  const run = (dt) => {
    for (const [m, s] of reel) {
      if (!s.on || s.t === null || m.readyState < 2) continue;
      const long = m.duration || 1e9; s.t += (dt / 1000) * m.playbackRate;
      if (s.t >= long) { if (m.loop) s.t %= long; else { s.t = long; s.on = false; say(m, 'pause', 'ended'); } }
      if ((s.said += dt) > 240) { s.said = 0; say(m, 'timeupdate'); }
    }
  };
  /** Все ролики показывают ровно тот кадр, который положен по часам. */
  const settle = async () => {
    const jobs = [];
    for (const [m, s] of reel) {
      if (m.tagName !== 'VIDEO' || s.t === null || m.readyState < 1 || !m.getAttribute('src')) continue;
      const t = Math.min(s.t, (m.duration || 1e9) - 0.03);
      if (Math.abs(own.get.call(m) - t) < 0.004) continue;
      jobs.push(new Promise((ok) => {
        let left = 2; const one = () => { if (!--left) ok(); };
        m.addEventListener('seeked', one, { once: true }); if (m.requestVideoFrameCallback) m.requestVideoFrameCallback(one); else one();
        real.later(ok, 4000); own.set.call(m, t);
      }));
    }
    if (jobs.length) await Promise.all(jobs);
    return jobs.length;
  };

  // Объёмные сцены рисуются только в снятом кадре. Заготовки (в текстуры) делаются всегда.
  for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) {
    if (!C) continue;
    const P = C.prototype, bind = P.bindFramebuffer;
    P.bindFramebuffer = function (t, f) { if (t !== this.READ_FRAMEBUFFER || t === this.FRAMEBUFFER) this.__to = f; bind.call(this, t, f); };
    for (const n of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced']) { const f = P[n]; if (f) P[n] = function (...a) { if (off && !this.__to) return; f.apply(this, a); }; }
  }

  // Анимации CSS.
  const held = new Map(), over = new WeakSet();
  const animate = (dt) => {
    for (const a of document.getAnimations()) {
      if (over.has(a)) continue;
      if (!held.has(a)) { const at = +(a.currentTime ?? 0); a.pause(); a.currentTime = at; held.set(a, at); continue; }
      if (!dt) continue;
      const at = held.get(a) + dt * a.playbackRate, end = a.effect ? a.effect.getComputedTiming().endTime : 0;
      if (at >= end) { held.delete(a); over.add(a); a.finish(); } else { a.currentTime = at; held.set(a, at); }
    }
  };
  const release = () => { for (const a of held.keys()) if (a.playState === 'paused') a.play(); held.clear(); };

  const clocks = (end) => {
    for (let n = 0; n < 4000; n++) {
      let id = 0, t = null; for (const [i, x] of timers) if (x.at <= end && (!t || x.at < t.at)) { id = i; t = x; }
      if (!t) break;
      T = Math.max(T, t.at); if (t.every) t.at += t.every; else timers.delete(id);
      if (typeof t.f === 'function') safe(t.f, ...t.a);
    }
    T = end;
  };
  const paint = () => { const batch = [...frames]; frames.clear(); dropped.clear(); for (const [id, f] of batch) if (!dropped.has(id)) safe(f, T); };
  const step = (dt) => { run(dt); clocks(T + dt); if (mode === 'hold') animate(dt); paint(); if (mode === 'hold') animate(0); };

  const loop = () => { real.raf(loop); const n = real.now(), d = Math.min(80, n - was); was = n; if (mode === 'free') { off = blind; for (let left = d; left > 0.5; left -= 17) step(Math.min(17, left)); off = false; } };
  real.raf(loop);

  window.__clock = {
    get now() { return T; },
    free(dark = true) { release(); mode = 'free'; blind = dark; was = real.now(); },
    hold() { mode = 'hold'; blind = false; animate(0); },
    /** Один кадр ролика: полшага вслепую, полшага с рисунком. */
    async shot(dt) {
      off = true; step(dt / 2); off = false;
      run(dt / 2); await settle(); clocks(T + dt / 2); animate(dt / 2); paint(); animate(0); await settle();
      await new Promise((ok) => real.raf(() => real.raf(ok)));
    },
    /** Шаг без рисунка: для чернового монтажа. */
    pass(dt) { off = true; step(dt / 2); step(dt / 2); off = false; },
    /** Целый шаг: страница видит именно такой промежуток между кадрами. */
    whole(dt) { off = true; step(dt); off = false; },
    media: () => [...reel].map(([m, s]) => [m.tagName, m.id || m.className, s.on, s.t === null ? null : +s.t.toFixed(2), +own.get.call(m).toFixed(2), m.readyState]),
    animations: () => held.size,
    /** Настоящая пауза: странице нужно догрузить картинки. */
    rest: (ms) => new Promise((ok) => real.later(ok, ms)),
  };
})();
