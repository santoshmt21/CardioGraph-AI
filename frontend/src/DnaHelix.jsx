import { useEffect, useRef, useState } from "react";
import "./DnaHelix.css";

// B-DNA model. Units are nanometres; the helix radius is 1 nm.
const N = 40;
const RISE = 0.34;
const TWIST = (2 * Math.PI) / 10.5;
const GROOVE = 2.4;
const R = 1;
const COMP = { teal: "orange", orange: "teal", steel: "steel" };
const DEFAULT_VIEW = { pitch: 0.3, tilt: -0.62, zoom: 1 };

// Seeded random so the bead pattern is identical on every load.
function mulberry32(seed) {
  return () => {
    seed |= 0;
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(7);
const NODES = Array.from({ length: N }, () => {
  const r = rand();
  const a = r < 0.32 ? "teal" : r < 0.6 ? "orange" : "steel";
  return { a, b: COMP[a], ra: 0.17 + rand() * 0.08, rb: 0.17 + rand() * 0.08 };
});

const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const hex = (h) => {
  h = h.trim().replace("#", "");
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16));
};
const mix = (c, d, t) => c.map((v, i) => Math.round(v + (d[i] - v) * t));
const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a.toFixed(3)})`;
const tone = (c) => ({
  base: c,
  hi: mix(c, [255, 255, 255], 0.6),
  lo: mix(c, [0, 0, 0], 0.4),
});

export default function DnaHelix({ minimal = false }) {
  const rootRef = useRef(null);
  const stageRef = useRef(null);
  const canvasRef = useRef(null);

  const [auto, setAuto] = useState(
    () => !window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
  const [speed, setSpeed] = useState(0.5);
  const [dof, setDof] = useState(true);

  // Mutable animation state lives in a ref so dragging never re-renders React.
  const S = useRef({
    yaw: 0,
    yawVel: 0,
    ...DEFAULT_VIEW,
    auto,
    speed,
    dof,
    dragging: false,
  });
  useEffect(() => {
    S.current.auto = auto;
  }, [auto]);
  useEffect(() => {
    S.current.speed = speed;
  }, [speed]);
  useEffect(() => {
    S.current.dof = dof;
  }, [dof]);

  useEffect(() => {
    const cv = canvasRef.current;
    const stage = stageRef.current;
    const ctx = cv.getContext("2d");
    const st = S.current;
    st.yawVel = st.auto ? st.speed : 0;

    // Palette comes from the CSS variables, so light and dark themes just work.
    const css = getComputedStyle(rootRef.current);
    let pal = {};
    const readPalette = () => {
      pal = {
        teal: tone(hex(css.getPropertyValue("--dna-teal"))),
        orange: tone(hex(css.getPropertyValue("--dna-orange"))),
        steel: tone(hex(css.getPropertyValue("--dna-steel"))),
      };
    };
    readPalette();
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    mq.addEventListener("change", readPalette);
    const mo = new MutationObserver(readPalette);
    mo.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["class", "data-theme"],
    });

    let W = 1;
    let H = 1;
    let dpr = 1;
    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = stage.getBoundingClientRect();
      W = Math.max(1, Math.round(rect.width));
      H = Math.max(1, Math.round(rect.height));
      cv.width = Math.round(W * dpr);
      cv.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    const ro = new ResizeObserver(() => {
      resize();
      draw();
    });
    ro.observe(stage);

    function sphere(x, y, r, t, b, a) {
      const rr = r * (1 + b * 0.6);
      if (rr < 0.4) return;
      const g = ctx.createRadialGradient(x - rr * 0.3, y - rr * 0.35, rr * 0.05, x, y, rr);
      const core = a * (1 - 0.3 * b);
      g.addColorStop(0, rgba(t.hi, core));
      g.addColorStop(0.5, rgba(t.base, core));
      g.addColorStop(0.86, rgba(mix(t.lo, t.base, b), a * (1 - 0.5 * b)));
      g.addColorStop(1, rgba(t.lo, a * (1 - b)));
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, rr, 0, Math.PI * 2);
      ctx.fill();
    }

    function halo(x, y, r, t, b, a) {
      const rr = r * 2.8;
      const g = ctx.createRadialGradient(x, y, r * 0.4, x, y, rr);
      g.addColorStop(0, rgba(t.base, 0.34 * a * (1 - 0.4 * b)));
      g.addColorStop(1, rgba(t.base, 0));
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, rr, 0, Math.PI * 2);
      ctx.fill();
    }

    function strokeLine(it) {
      ctx.strokeStyle = rgba(it.c, it.a * (1 - 0.35 * it.b));
      ctx.lineWidth = it.w * (1 + it.b * 0.8);
      ctx.beginPath();
      ctx.moveTo(it.x1, it.y1);
      ctx.lineTo(it.x2, it.y2);
      ctx.stroke();
    }

    function draw() {
      const cy = Math.cos(st.yaw), sy = Math.sin(st.yaw);
      const cp = Math.cos(st.pitch), sp = Math.sin(st.pitch);
      const ct = Math.cos(st.tilt), sTilt = Math.sin(st.tilt);
      const unit = 0.085 * Math.hypot(W, H) * st.zoom;
      const cam = 16;

      // Model point -> screen point with depth, blur amount and fade.
      const proj = (x, y, z) => {
        const X = x * cy + z * sy;
        const Z = -x * sy + z * cy;
        const Y2 = y * cp - Z * sp;
        const Z2 = y * sp + Z * cp;
        const X3 = X * ct - Y2 * sTilt;
        const Y3 = X * sTilt + Y2 * ct;
        const f = cam / (cam - Z2);
        const b = st.dof ? clamp((Math.abs(Z2) - 0.6) / 3.2, 0, 1) : 0;
        const fade = Z2 < 0 ? 1 - 0.5 * Math.min(1, -Z2 / 3.5) : 1;
        return {
          x: W / 2 + X3 * unit * f,
          y: H / 2 - Y3 * unit * f,
          z: Z2,
          s: unit * f,
          b,
          a: fade * (1 - 0.25 * b),
        };
      };

      const items = [];
      const addLine = (p, q, w, c) =>
        items.push({
          k: 0, z: (p.z + q.z) / 2,
          x1: p.x, y1: p.y, x2: q.x, y2: q.y,
          w: (w * (p.s + q.s)) / 2, c,
          a: (p.a + q.a) / 2, b: (p.b + q.b) / 2,
        });
      const addBead = (p, r, t, glow) =>
        items.push({ k: 1, z: p.z, x: p.x, y: p.y, r: r * p.s, t, b: p.b, a: p.a, glow });
      const lerp3 = (p, q, t) =>
        proj(
          p.m[0] + (q.m[0] - p.m[0]) * t,
          p.m[1] + (q.m[1] - p.m[1]) * t,
          p.m[2] + (q.m[2] - p.m[2]) * t
        );

      const A = [];
      const B = [];
      for (let i = 0; i < N; i++) {
        const y = (i - (N - 1) / 2) * RISE;
        const ang = i * TWIST;
        const ma = [R * Math.cos(ang), y, R * Math.sin(ang)];
        const mb = [R * Math.cos(ang + GROOVE), y, R * Math.sin(ang + GROOVE)];
        A.push({ ...proj(ma[0], ma[1], ma[2]), m: ma });
        B.push({ ...proj(mb[0], mb[1], mb[2]), m: mb });
      }

      const steel = pal.steel.base;
      for (let j = 0; j < N; j++) {
        const n = NODES[j];
        const pa = A[j];
        const pb = B[j];
        const mid = proj((pa.m[0] + pb.m[0]) / 2, pa.m[1], (pa.m[2] + pb.m[2]) / 2);
        // Base pair: two half rungs, one per strand colour, each with a small bead.
        addLine(pa, mid, 0.045, pal[n.a].base);
        addLine(pb, mid, 0.045, pal[n.b].base);
        addBead(lerp3(pa, pb, 0.3), 0.075, pal[n.a], false);
        addBead(lerp3(pa, pb, 0.7), 0.075, pal[n.b], false);
        // Backbone nodes.
        addBead(pa, n.ra, pal[n.a], n.a === "orange");
        addBead(pb, n.rb, pal[n.b], n.b === "orange");
        if (j < N - 1) {
          addLine(pa, A[j + 1], 0.05, steel);
          addLine(pb, B[j + 1], 0.05, steel);
          addBead(lerp3(pa, A[j + 1], 0.5), 0.085, pal.steel, false);
          addBead(lerp3(pb, B[j + 1], 0.5), 0.085, pal.steel, false);
        }
      }

      // Painter's algorithm: far items first.
      items.sort((p, q) => p.z - q.z);
      ctx.clearRect(0, 0, W, H);
      ctx.lineCap = "round";
      for (const it of items) {
        if (it.k === 0) {
          strokeLine(it);
        } else {
          if (it.glow) halo(it.x, it.y, it.r, it.t, it.b, it.a);
          sphere(it.x, it.y, it.r, it.t, it.b, it.a);
        }
      }
    }

    resize();

    // Animation loop.
    let raf = 0;
    let last = performance.now();
    const frame = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (!st.dragging) {
        st.yaw += st.yawVel * dt;
        const target = st.auto ? st.speed : 0;
        st.yawVel += (target - st.yawVel) * Math.min(1, dt * 1.8);
      }
      draw();
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);

    // Pointer input: one pointer rotates, two pointers pinch to zoom.
    const ptrs = new Map();
    let lastX = 0, lastY = 0, lastT = 0, pinch0 = 0, zoom0 = 1;

    const onDown = (e) => {
      cv.setPointerCapture(e.pointerId);
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (ptrs.size === 1) {
        st.dragging = true;
        lastX = e.clientX;
        lastY = e.clientY;
        lastT = performance.now();
        st.yawVel = 0;
      } else if (ptrs.size === 2) {
        const [p, q] = [...ptrs.values()];
        pinch0 = Math.hypot(p.x - q.x, p.y - q.y);
        zoom0 = st.zoom;
      }
    };
    const onMove = (e) => {
      if (!ptrs.has(e.pointerId)) return;
      ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (ptrs.size === 2) {
        const [p, q] = [...ptrs.values()];
        const d = Math.hypot(p.x - q.x, p.y - q.y);
        if (pinch0 > 0) st.zoom = clamp((zoom0 * d) / pinch0, 0.5, 2.5);
        return;
      }
      const now = performance.now();
      const dt = Math.max(0.001, (now - lastT) / 1000);
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      st.yaw += dx * 0.009;
      st.pitch = clamp(st.pitch + dy * 0.006, -1.3, 1.3);
      st.yawVel = st.yawVel * 0.6 + ((dx * 0.009) / dt) * 0.4;
      lastX = e.clientX;
      lastY = e.clientY;
      lastT = now;
    };
    const onUp = (e) => {
      ptrs.delete(e.pointerId);
      if (ptrs.size === 0) {
        st.dragging = false;
        st.yawVel = clamp(st.yawVel, -6, 6);
      } else if (ptrs.size === 1) {
        const p = [...ptrs.values()][0];
        lastX = p.x;
        lastY = p.y;
        lastT = performance.now();
      }
    };
    const onWheel = (e) => {
      e.preventDefault();
      st.zoom = clamp(st.zoom * Math.exp(-e.deltaY * 0.0015), 0.5, 2.5);
    };

    cv.addEventListener("pointerdown", onDown);
    cv.addEventListener("pointermove", onMove);
    cv.addEventListener("pointerup", onUp);
    cv.addEventListener("pointercancel", onUp);
    cv.addEventListener("wheel", onWheel, { passive: false });

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      mo.disconnect();
      mq.removeEventListener("change", readPalette);
      cv.removeEventListener("pointerdown", onDown);
      cv.removeEventListener("pointermove", onMove);
      cv.removeEventListener("pointerup", onUp);
      cv.removeEventListener("pointercancel", onUp);
      cv.removeEventListener("wheel", onWheel);
    };
  }, []);

  const onKeyDown = (e) => {
    const st = S.current;
    let handled = true;
    if (e.key === "ArrowLeft") st.yaw -= 0.15;
    else if (e.key === "ArrowRight") st.yaw += 0.15;
    else if (e.key === "ArrowUp") st.pitch = clamp(st.pitch - 0.08, -1.3, 1.3);
    else if (e.key === "ArrowDown") st.pitch = clamp(st.pitch + 0.08, -1.3, 1.3);
    else if (e.key === "+" || e.key === "=") st.zoom = clamp(st.zoom * 1.1, 0.5, 2.5);
    else if (e.key === "-") st.zoom = clamp(st.zoom / 1.1, 0.5, 2.5);
    else if (e.key === " ") setAuto((a) => !a);
    else handled = false;
    if (handled) e.preventDefault();
  };

  const resetView = () => {
    Object.assign(S.current, DEFAULT_VIEW);
  };

  return (
    <div className={`dna${minimal ? " dna--minimal" : ""}`} ref={rootRef}>
      {!minimal && (
        <header className="dna__head">
          <h1>Double Helix</h1>
          <p>B-form DNA, 10.5 base pairs per turn, 0.34 nm rise per pair</p>
        </header>
      )}

      <div className="dna__stage" ref={stageRef}>
        <canvas
          ref={canvasRef}
          tabIndex={0}
          onKeyDown={onKeyDown}
          aria-label="Rotating 3D DNA double helix. Drag or use arrow keys to rotate, plus and minus to zoom, space to pause the spin."
        />
        {!minimal && <p className="dna__hint">Drag to rotate · scroll or pinch to zoom</p>}
      </div>

      {!minimal && (
        <div className="dna__controls">
          <button type="button" aria-pressed={auto} onClick={() => setAuto((a) => !a)}>
            Spin
          </button>
          <label className="dna__speed">
            Speed
            <input
              type="range"
              min="0.1"
              max="2"
              step="0.05"
              value={speed}
              onChange={(e) => setSpeed(parseFloat(e.target.value))}
            />
          </label>
          <button type="button" aria-pressed={dof} onClick={() => setDof((d) => !d)}>
            Depth blur
          </button>
          <button type="button" onClick={resetView}>
            Reset view
          </button>
          <span className="dna__stat">
            {N} base pairs · {(N / 10.5).toFixed(1)} turns · {(N * RISE).toFixed(1)} nm long
          </span>
        </div>
      )}
    </div>
  );
}
