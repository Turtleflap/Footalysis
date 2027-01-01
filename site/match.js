"use strict";
/* Brazil–Norway on a drawn pitch in 3D. Positions come from data/brazil-norway.js, measuring and explanations from read.js. */
const F = $("f"),
  TEAM = ["Brazil", "Norway"],
  KIT = ["#ffdf2b", "#ea3a45"],
  SHORTS = ["#2b5fd0", "#ffffff"],
  HI = "#91c5ff",
  KEYS = ["block", "behind", "length", "gap", "ball", "space"];
Object.assign(WORD, { 3: "On the run", 4: "High press" });
HEX[3] = HEX[1];
HEX[4] = HEX[0];
const TILT = (31 * Math.PI) / 180,
  CO = Math.cos(TILT),
  SI = Math.sin(TILT),
  LENSMM = 1.55,
  mixin = (a, b, w) => a + (b - a) * w;
let G,
  id,
  t = 0,
  on = false,
  prev = 0,
  note = null,
  seen = new Set(),
  lens = "block",
  W = 1200,
  H = 560,
  cam = null,
  rows = [],
  path1 = [],
  path2 = [],
  said = 0,
  hold = 0;

/* ---- the camera: it looks down at a point on the grass from the near side ---- */
function px(x, y, z = 0) {
  const d = LENSMM * cam.s,
    ry = y - cam.y + d * CO,
    rz = z - d * SI,
    k = (LENSMM * W) / (ry * CO - rz * SI);
  return [W / 2 + (x - cam.x) * k, H * 0.53 - (ry * SI + rz * CO) * k, k];
}
const S = { px, u: 1, big: 6 },
  P = Pen(S),
  q1 = (p) => p[0].toFixed(1) + " " + p[1].toFixed(1),
  poly = (a, closed = true) => "M" + a.map((p) => q1(px(...p))).join("L") + (closed ? "Z" : "");
const back = el("rect", { fill: "#15171b" }, F),
  L = {};
for (const k of ["turf", "dim", "art", "trail", "feet", "men", "ball", "note"])
  L[k] = el("g", { id: k }, F);
const T = {
  out: el("path", { fill: "#203043" }, L.turf),
  a: el("path", { fill: "#384e65" }, L.turf),
  b: el("path", { fill: "#3d546c" }, L.turf),
  line: el(
    "path",
    {
      fill: "none",
      stroke: "#fff",
      "stroke-opacity": 0.82,
      "stroke-width": 2,
      "stroke-linejoin": "round",
    },
    L.turf,
  ),
  net: el(
    "path",
    { fill: "none", stroke: "#fff", "stroke-opacity": 0.28, "stroke-width": 1 },
    L.turf,
  ),
  goal: el(
    "path",
    {
      fill: "none",
      stroke: "#fff",
      "stroke-width": 3,
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
    },
    L.turf,
  ),
};
const dim = el("rect", { fill: "#06131a", opacity: 0, style: "transition:opacity .3s" }, L.dim),
  arc = (cx, cy, r, a, b, n = 28) =>
    Array.from({ length: n + 1 }, (_, i) => {
      const w = a + ((b - a) * i) / n;
      return [cx + r * Math.cos(w), cy + r * Math.sin(w)];
    });
function turf() {
  T.out.setAttribute(
    "d",
    poly([
      [-66, -44],
      [66, -44],
      [66, 48],
      [-66, 48],
    ]),
  );
  const s = [[], []];
  for (let i = 0; i < 12; i++) {
    const x = -52.5 + i * 8.75;
    s[i % 2].push(
      poly([
        [x, -34],
        [x + 8.75, -34],
        [x + 8.75, 34],
        [x, 34],
      ]),
    );
  }
  T.a.setAttribute("d", s[0].join(""));
  T.b.setAttribute("d", s[1].join(""));
  let l =
      poly([
        [-52.5, -34],
        [52.5, -34],
        [52.5, 34],
        [-52.5, 34],
      ]) +
      poly(
        [
          [0, -34],
          [0, 34],
        ],
        false,
      ) +
      poly(arc(0, 0, 9.15, 0, 2 * Math.PI, 48)),
    n = "",
    g = "";
  const a = Math.acos(5.5 / 9.15);
  for (const k of [-1, 1]) {
    const X = 52.5 * k;
    l +=
      poly(
        [
          [X, -20.16],
          [X - 16.5 * k, -20.16],
          [X - 16.5 * k, 20.16],
          [X, 20.16],
        ],
        false,
      ) +
      poly(
        [
          [X, -9.16],
          [X - 5.5 * k, -9.16],
          [X - 5.5 * k, 9.16],
          [X, 9.16],
        ],
        false,
      ) +
      poly(arc(X - 11 * k, 0, 9.15, k > 0 ? Math.PI - a : -a, k > 0 ? Math.PI + a : a), false);
    g += poly(
      [
        [X, -3.66, 0],
        [X, -3.66, 2.44],
        [X, 3.66, 2.44],
        [X, 3.66, 0],
      ],
      false,
    );
    const B = X + 2 * k;
    for (let i = 0; i <= 8; i++) {
      const y = -3.66 + i * 0.915;
      n += poly(
        [
          [X, y, 2.44],
          [X + 0.8 * k, y, 2.44],
          [B, y, 0],
        ],
        false,
      );
    }
    for (const [x, z] of [
      [X + 0.8 * k, 2.44],
      [X + 1.2 * k, 1.63],
      [X + 1.6 * k, 0.81],
      [B, 0],
    ])
      n += poly(
        [
          [X, -3.66, z],
          [x, -3.66, z],
          [x, 3.66, z],
          [X, 3.66, z],
        ],
        false,
      );
  }
  T.line.setAttribute("d", l);
  T.goal.setAttribute("d", g);
  T.net.setAttribute("d", n);
}

/* ---- players: one-colour figures, a little larger than life so they can be seen ---- */
function figure(team) {
  const e = el("g", {}, L.men),
    foot = el("ellipse", { fill: "#06131a", "fill-opacity": 0.38 }, L.feet),
    ring = el("ellipse", { fill: KIT[team], stroke: KIT[team] }, L.feet),
    b = el("g", { "stroke-linecap": "round" }, e);
  const legs = [-0.13, 0.13].map((x) =>
      el(
        "path",
        { d: `M${x * 0.7} -.86L${x} -.04`, stroke: team ? "#1c2b52" : "#fff", "stroke-width": 0.17 },
        b,
      ),
    ),
    arms = [-0.27, 0.27].map((x) =>
      el("path", { d: `M${x} -1.42L${x * 1.35} -.98`, stroke: KIT[team], "stroke-width": 0.13 }, b),
    );
  el(
    "path",
    {
      d: "M-.2 -.98H.2L.24 -.62H.03L0 -.72L-.03 -.62H-.24Z",
      fill: SHORTS[team],
      stroke: SHORTS[team],
      "stroke-width": 0.05,
      "stroke-linejoin": "round",
    },
    b,
  );
  el(
    "path",
    {
      d: "M-.27 -1.45Q0 -1.58 .27 -1.45L.21 -.92H-.21Z",
      fill: KIT[team],
      stroke: KIT[team],
      "stroke-width": 0.09,
      "stroke-linejoin": "round",
    },
    b,
  );
  el(
    "path",
    { d: "M0 -1.53Q.14 -1.52 .27 -1.45L.21 -.92H0Z", fill: "#06131a", "fill-opacity": 0.14 },
    b,
  );
  el("circle", { cy: -1.72, r: 0.145, fill: "#1b2529" }, b);
  return { e, b, foot, ring, legs, arms };
}
function pose(f, p, run, hot, cold) {
  const a = px(...p),
    k = a[2],
    z = k * S.fig;
  f.b.setAttribute(
    "transform",
    `translate(${a[0].toFixed(1)} ${a[1].toFixed(1)}) scale(${z.toFixed(2)})`,
  );
  const w = Math.sin(run.phase) * Math.min(run.v / 6, 1) * 38;
  f.legs[0].setAttribute("transform", `rotate(${w.toFixed(1)} -.09 -.86)`);
  f.legs[1].setAttribute("transform", `rotate(${(-w).toFixed(1)} .09 -.86)`);
  f.arms[0].setAttribute("transform", `rotate(${(-w * 0.8).toFixed(1)} -.27 -1.42)`);
  f.arms[1].setAttribute("transform", `rotate(${(w * 0.8).toFixed(1)} .27 -1.42)`);
  for (const [n, v] of [
    ["cx", a[0] + z * 0.35],
    ["cy", a[1]],
    ["rx", z * 0.62],
    ["ry", z * 0.2],
  ])
    f.foot.setAttribute(n, v.toFixed(1));
  const r = z * (run.ball ? 0.86 : hot ? 0.74 : 0.56),
    mark = run.ball ? "#fff" : hot ? HI : KIT[run.team];
  for (const [n, v] of [
    ["cx", a[0]],
    ["cy", a[1]],
    ["rx", r],
    ["ry", r * 0.5],
  ])
    f.ring.setAttribute(n, v.toFixed(1));
  f.ring.setAttribute("fill-opacity", run.ball ? 0.4 : hot ? 0.55 : 0.22);
  f.ring.setAttribute("stroke-width", run.ball ? 4.5 : hot ? 3.5 : 2);
  f.ring.setAttribute("stroke", mark);
  f.ring.setAttribute("fill", mark);
  const o = (run.o * (cold && !run.ball ? 0.5 : 1)).toFixed(2);
  f.e.style.opacity = o;
  f.ring.style.opacity = o;
  f.foot.style.opacity = o;
  f.y = p[1];
}

/* ---- where everyone is now ---- */
// Positions are measured five times a second. Smooth the measuring noise, then join the points
// with curves, so that nobody changes speed in jumps.
function smoothTrack(p) {
  const n = p.length / 2,
    K = [6, 4, 1],
    at = (i, k) => p[2 * clamp(i, 0, n - 1) + k] / 10;
  return Array.from({ length: n }, (_, i) =>
    [0, 1].map((k) => K.reduce((s, w, d) => s + (d ? w * (at(i - d, k) + at(i + d, k)) : w * at(i, k)), 0) / 16),
  );
}
function curve(a, b, c, d, w) {
  // Catmull-Rom between b and c: position and change per sample
  const u = c - a,
    v = 2 * a - 5 * b + 4 * c - d,
    z = 3 * b - a - 3 * c + d;
  return [b + 0.5 * w * (u + w * (v + w * z)), 0.5 * (u + w * (2 * v + 3 * w * z))];
}
function now() {
  const s = clamp(t * G.rate, 0, G.n - 1),
    i = s | 0,
    w = s - i,
    j = Math.min(i + 1, G.n - 1),
    D = [],
    A = [];
  for (const q of G.tracks) {
    const k = i - q.i,
      N = q.p.length / 2;
    q.on = k >= 0 && k < N;
    if (!q.on) continue;
    const near = [-1, 0, 1, 2].map((d) => q.s[clamp(k + d, 0, N - 1)]),
      [x, y] = [0, 1].map((a) => curve(...near.map((p) => p[a]), w));
    q.at = [x[0], y[0]];
    q.v = Math.hypot(x[1], y[1]) * G.rate;
    // Fade only when a track starts or ends inside the sequence.
    const enter = q.i === 0 ? Infinity : k + w;
    const leave = q.i + N >= G.n ? Infinity : N - k - w;
    q.o = Math.min(1, 0.25 + 0.4 * Math.min(enter, leave));
    (q.t === G.def ? D : A).push(q.at);
  }
  return { i, j, w, D, A, ball: ballAt(s) };
}
function ballAt(s) {
  s = clamp(s, 0, G.n - 1);
  const i = s | 0,
    j = Math.min(i + 1, G.n - 1),
    a = G.ball[i],
    b = G.ball[j] || a;
  return a
    ? [
        mixin(a[0], b[0], s - i) / 10,
        mixin(a[1], b[1], s - i) / 10,
        mixin(a[2] || 0, b[2] || 0, s - i) / 10,
      ]
    : null;
}
function goalCam() {
  const s = clamp(t * G.rate, 0, G.n - 1),
    i = s | 0,
    j = Math.min(i + 1, G.n - 1),
    R = lens === "behind" || lens === "ball" ? path2 : path1,
    a = R[i],
    b = R[j];
  return { x: mixin(a.x, b.x, s - i), y: mixin(a.y, b.y, s - i), s: mixin(a.s, b.s, s - i) };
}
function framing(withGoal) {
  // follow the play smoothly, and keep the goal in the picture when it matters
  const small = W < 700,
    lo = small ? 40 : 58,
    hi = small ? 58 : 88,
    raw = [];
  let keep = { x: 0, y: -2, s: 70 };
  for (let i = 0; i < G.n; i++) {
    const X = [],
      Y = [];
    for (const q of G.tracks) {
      const k = i - q.i;
      if (k >= 0 && k < q.p.length / 2) {
        X.push(q.p[2 * k] / 10);
        Y.push(q.p[2 * k + 1] / 10);
      }
    }
    const b = G.ball[i] && [G.ball[i][0] / 10, G.ball[i][1] / 10];
    if (b) {
      X.push(b[0]);
      Y.push(b[1]);
    }
    if (withGoal) X.push(G.g * 54);
    if (X.length) {
      const a = Math.min(...X),
        z = Math.max(...X),
        s = clamp(z - a + 12, lo, hi);
      let x = (a + z) / 2;
      if (b) x = clamp(x, b[0] - s * 0.42, b[0] + s * 0.42);
      if (withGoal && small) x = clamp(x, G.g * 54 - s * 0.5, G.g * 54 + s * 0.5);
      keep = {
        x: 0,
        y: clamp((Math.min(...Y) + Math.max(...Y)) / 2, -12, 12) * 0.6 + (small ? 0 : -1),
        s,
      };
      const was = cam,
        lo_ = Math.min(...Y),
        hi_ = Math.max(...Y);
      for (let n = 0; n < 14; n++) {
        cam = keep;
        keep.x = clamp(x, -60 + keep.s / 2, 60 - keep.s / 2);
        const f = px(keep.x, lo_)[1],
          h = px(keep.x, hi_, 3.4)[1];
        if (f > H * 0.955) {
          keep.y -= 0.7;
          if (h < H * 0.1) keep.s += 2;
        } else if (h < H * 0.06) {
          keep.y += 0.7;
          keep.s += 1;
        } else break;
      }
      cam = was;
    }
    raw.push(keep);
  }
  let R = raw;
  for (let n = 0; n < 3; n++)
    R = R.map((_, i) => {
      const o = { x: 0, y: 0, s: 0 };
      let c = 0;
      for (let j = Math.max(0, i - 7); j <= Math.min(G.n - 1, i + 7); j++) {
        o.x += R[j].x;
        o.y += R[j].y;
        o.s += R[j].s;
        c++;
      }
      return { x: o.x / c, y: o.y / c, s: o.s / c };
    });
  return R;
}

function draw(dt = 0) {
  const N = now(),
    c = G.c[N.i],
    m = rows[N.i],
    aim = note && note.cam ? note.cam : goalCam();
  if (!cam) cam = { ...aim };
  else {
    const k = dt ? 1 - Math.exp(-dt * 3.2) : 1;
    for (const a of ["x", "y", "s"]) cam[a] += (aim[a] - cam[a]) * k;
  }
  turf();
  let lit = null;
  const show = m && !note && (c < 3 || lens !== "block" || c === 3);
  if (show) {
    const r = lensArt(
      lens,
      S,
      N.D,
      N.A,
      G.g,
      { ...m, c: Math.min(c, 2) },
      N.ball,
      [KIT[G.def], KIT[1 - G.def]],
      HI,
    );
    L.art.innerHTML = r.s;
    lit = r.lit;
  } else L.art.innerHTML = "";
  dim.setAttribute("opacity", note ? 0.34 : 0);
  // The player with the ball, checked by hand. Nobody is marked while the ball is between players.
  const has = G.tracks[G.has.find(([from, to]) => N.i >= from && N.i <= to)?.[2]],
    holder = has && has.on ? has : null;
  for (const q of G.tracks) {
    const f = q.f;
    f.e.style.display = f.foot.style.display = f.ring.style.display = q.on ? "" : "none";
    if (!q.on) continue;
    q.phase = (q.phase || 0) + dt * q.v * 1.9;
    pose(
      f,
      q.at,
      { phase: q.phase, v: on ? q.v : q.v * 0.6, o: q.o, team: q.t, ball: q === holder },
      lit && lit.includes(q.at),
      lit && q.t === G.def && !lit.includes(q.at),
    );
  }
  const order = G.tracks
      .filter((q) => q.on)
      .sort((a, b) => b.at[1] - a.at[1])
      .map((q) => q.f.e),
    key = order.map((e) => e.dataset.n).join();
  if (key !== S.order) {
    S.order = key;
    order.forEach((e) => L.men.append(e));
  }
  ball(N.ball, holder);
  words(N, m, c, dt);
}
function ball(b, who) {
  // trail, the ball itself, and an arrow over the player who has it or a ring while it is on its way
  if (!b) {
    L.ball.innerHTML = L.trail.innerHTML = "";
    return;
  }
  const s = t * G.rate;
  let tr = "";
  for (let k = 0; k < 10; k++) {
    const a = ballAt(s - k * 0.55),
      c = ballAt(s - (k + 1) * 0.55);
    if (!a || !c || s - k * 0.55 <= 0) break;
    const p = px(...a),
      q = px(...c);
    tr += `<path d="M${q1(p)}L${q1(q)}" stroke="#fff" stroke-width="${(9 - k * 0.7).toFixed(1)}" stroke-opacity="${(0.62 * (1 - k / 10)).toFixed(2)}" stroke-linecap="round"/>`;
  }
  L.trail.innerHTML = tr;
  const a = px(b[0], b[1]),
    z = a[2] * S.fig,
    up = px(...b)[1],
    r = Math.max(z * 0.19, 6.5),
    h = Math.max(15, z * 0.48);
  let m = `<ellipse cx="${a[0]}" cy="${a[1]}" rx="${r * 2.6}" ry="${r * 1.3}" fill="#fff" fill-opacity=".25" stroke="#fff" stroke-width="2.5"/>`;
  if (who) {
    const p = px(...who.at);
    m = `<path d="M${p[0]} ${p[1] - p[2] * S.fig * 2.08}l${-h * 0.72} ${-h}h${h * 1.44}Z" fill="#fff" stroke="${INK}" stroke-width="1.5" stroke-linejoin="round"/>`;
  }
  L.ball.innerHTML = `${m}<circle cx="${a[0]}" cy="${up - r}" r="${r}" fill="#fff" stroke="${INK}" stroke-width="1.5"/>`;
}
function words(N, m, c, dt) {
  const d = TEAM[G.def],
    a = TEAM[1 - G.def];
  let k = G.clock;
  if (G.at) {
    // the match clock in the broadcast when the sequence starts, in seconds
    const s = Math.floor(G.at + t);
    k = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  }
  put($("clock"), k);
  const stamp = (sec) => Math.floor(sec / 60) + ":" + String(Math.floor(sec % 60)).padStart(2, "0");
  put($("elapsed"), stamp(t));
  put($("duration"), stamp(Math.round((G.n - 1) / G.rate)));
  $("continue").hidden = !note;
  $("seek").setAttribute("aria-valuetext", k);
  $("seek").value = (1000 * t) / ((G.n - 1) / G.rate);
  const end = t >= (G.n - 1) / G.rate - 0.05;
  $("play").className = on ? "active" : "";
  $("play").setAttribute("aria-label", on ? "Pause" : note ? "Continue" : "Play");
  $("play").title = on ? "Pause" : note ? "Continue" : end ? "Replay" : "Play";
  if (note) return;
  if (dt && performance.now() - said < 350) return;
  said = performance.now();
  const M = m && { ...m, c };
  tabs.set(M);
  const say = G.say.filter((q) => q[0] <= t + 0.01).at(-1);
  put($("lab"), lens === "block" ? `${d} without the ball` : LENS[lens].name);
  put($("val"), M ? LENS[lens].val(M) : lens === "block" ? WORD[c] || "–" : "–");
  put(
    $("txt"),
    lens === "block"
      ? say
        ? say[1]
        : ""
      : M
        ? LENS[lens].say({ ...M, c: Math.min(c, 2) }, d, a)
        : `The camera shows too few of ${d}’s players to measure this yet.`,
  );
}

/* ---- freeze and explain, long enough to read, then play on ---- */
const reading = (n) => clamp(0.5 + `${n.h} ${n.p}`.split(/\s+/).length * 0.2, 4, 7);
let BOX = [];
function label(spots, s, bg, fg, size) {
  // tries each spot and keeps the one that covers least
  const g = el("g", {}, L.note),
    r = el("rect", { rx: 3, fill: bg }, g),
    e = el(
      "text",
      { "text-anchor": "middle", "font-size": size, "font-weight": 600, fill: fg },
      g,
      s,
    );
  e.textContent = s;
  const w = e.getComputedTextLength() + size * 0.9,
    h = size * 1.5;
  let best = null;
  spots(w, h).forEach(([x, y], n) => {
    const X = clamp(x, w / 2 + 6, W - w / 2 - 6),
      Y = clamp(y, h / 2 + (X < 330 && W > 700 ? 54 : 6), H - h / 2 - 6),
      hit = BOX.reduce(
        (c, b) =>
          c +
          Math.max(0, Math.min(X + w / 2, b[2]) - Math.max(X - w / 2, b[0])) *
            Math.max(0, Math.min(Y + h / 2, b[3]) - Math.max(Y - h / 2, b[1])) *
            b[4],
        n * 12,
      );
    if (!best || hit < best[0]) best = [hit, X, Y];
  });
  const [, X, Y] = best;
  BOX.push([X - w / 2, Y - h / 2, X + w / 2, Y + h / 2, 3]);
  e.setAttribute("x", X);
  e.setAttribute("y", Y + size * 0.36);
  for (const [k, q] of [
    ["x", X - w / 2],
    ["y", Y - h / 2],
    ["width", w],
    ["height", h],
  ])
    r.setAttribute(k, q);
}
function show(n) {
  note = n;
  t = n.t;
  cam = goalCam();
  L.note.innerHTML = "";
  draw();
  let s = "";
  const g = L.note;
  for (const z of n.zones) s += P.fill(z, HI, 0.3) + P.stroke([...z, z[0]], HI, 2);
  n.lines.forEach(
    (q, k) => (s += P.stroke(q, k ? "#fff" : HI, 4, k > 1 ? 'stroke-opacity=".7"' : "")),
  );
  for (const [a, b] of n.dist) s += P.stroke([a, b], "#fff", 3, 'stroke-dasharray="2 9"');
  for (const [a, b, bend, kind] of n.arrows) {
    const l = dist(a, b),
      u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l],
      m = [(a[0] + b[0]) / 2 - u[1] * bend * 2, (a[1] + b[1]) / 2 + u[0] * bend * 2],
      air = kind === "ball" ? Math.min(l * 0.11, 4) : 0,
      Q = Array.from({ length: 25 }, (_, i) => {
        const w = i / 24;
        return [
          (1 - w) ** 2 * a[0] + 2 * w * (1 - w) * m[0] + w * w * b[0],
          (1 - w) ** 2 * a[1] + 2 * w * (1 - w) * m[1] + w * w * b[1],
          4 * air * w * (1 - w),
        ];
      }),
      e = Q.map((p) => px(...p)),
      z = e.at(-1),
      y = e.at(-3),
      v = Math.hypot(z[0] - y[0], z[1] - y[1]) || 1,
      d = [(z[0] - y[0]) / v, (z[1] - y[1]) / v],
      h = 17,
      c = kind === "ball" ? "#fff" : KIT[1];
    if (air)
      s += `<path d="${poly(
        Q.map((p) => [p[0], p[1]]),
        false,
      )}" fill="none" stroke="#06131a" stroke-opacity=".35" stroke-width="5"/>`;
    e[e.length - 1] = [z[0] - d[0] * h * 0.8, z[1] - d[1] * h * 0.8];
    s += `<path d="M${e.map(q1).join("L")}" fill="none" stroke="${c}" stroke-width="5" stroke-linecap="round" ${air ? 'stroke-dasharray="1 11"' : ""}/><path d="M${q1(z)}L${q1([z[0] - d[0] * h - d[1] * h * 0.55, z[1] - d[1] * h + d[0] * h * 0.55])}L${q1([z[0] - d[0] * h + d[1] * h * 0.55, z[1] - d[1] * h - d[0] * h * 0.55])}Z" fill="${c}"/>`;
  }
  L.art.innerHTML = s;
  BOX = [];
  for (const q of G.tracks)
    if (q.on) {
      const p = px(...q.at),
        z = p[2] * S.fig;
      BOX.push([p[0] - z * 0.5, p[1] - z * 1.95, p[0] + z * 0.5, p[1] + z * 0.25, 1.4]);
    }
  const fs = W < 700 ? 14 : 17;
  for (const [a, b, v] of n.dist)
    label(
      () =>
        [0.5, 0.36, 0.64, 0.25, 0.75].map((k) =>
          px(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k),
        ),
      v + " m",
      "#fff",
      INK,
      fs * 1.12,
    );
  for (const q of n.tags) {
    const p = px(...q[0]),
      z = p[2] * S.fig,
      y = p[1] - z * 0.9;
    label(
      (w, h) => [
        [p[0], p[1] - z * 2.1 - h / 2],
        [p[0], p[1] + z * 0.35 + h / 2],
        [p[0] - w / 2 - z * 0.6, y],
        [p[0] + w / 2 + z * 0.6, y],
        [p[0] - w / 2, p[1] - z * 2.1 - h / 2],
        [p[0] + w / 2, p[1] - z * 2.1 - h / 2],
        [p[0] - w / 2, p[1] + z * 0.35 + h / 2],
        [p[0] + w / 2, p[1] + z * 0.35 + h / 2],
        [p[0], p[1] - z * 2.1 - h * 1.6],
      ],
      q[1],
      KIT[q[2]],
      q[2] ? "#fff" : INK,
      fs,
    );
  }
  $("read").classList.add("note");
  put($("lab"), "");
  put($("val"), n.h);
  put($("txt"), n.p);
  const i = now().i;
  tabs.set(rows[i] && { ...rows[i], c: G.c[i] });
  words(now(), rows[now().i], 0);
}
function clear() {
  note = null;
  L.note.innerHTML = "";
  L.art.innerHTML = "";
  $("read").classList.remove("note");
  said = 0;
}
function play() {
  if (note) clear();
  if (t >= (G.n - 1) / G.rate - 0.05) {
    t = 0;
    seen.clear();
    cam = null;
  }
  on = true;
  rest = 0;
  prev = performance.now();
}
// Auto cycle: a moment that has played to the end is followed by the next one, once through the list.
let cycle = !matchMedia("(prefers-reduced-motion: reduce)").matches,
  rest = 0;
function ended() {
  on = false;
  if (cycle && following()) rest = 1.2;
}
const following = () => {
  const keys = Object.keys(GAME).sort();
  return keys[keys.indexOf(id) + 1];
};
function waiting(dt) {
  if (rest > 0 && (rest -= dt) <= 0) open(following(), true);
}
let wasPlaying = false;
function loop(ts) {
  const dt = Math.max(0, Math.min(ts - prev, 100)) / 1000;
  prev = ts;
  waiting(dt);
  if (on && note) {
    hold -= dt;
    $("continue").style.setProperty("--done", 1 - Math.max(0, hold) / reading(note));
    if (hold <= 0) play();
  } else if (on) {
    const o = t;
    t = Math.min(t + dt * Number($("speed").value), (G.n - 1) / G.rate);
    const n = lens === "block" && G.notes.find((q) => q.t > o - 0.001 && q.t <= t && !seen.has(q));
    if (n) {
      seen.add(n);
      hold = reading(n);
      show(n);
    } else if (t >= (G.n - 1) / G.rate) ended();
  }
  if (!note && !document.hidden && (on || wasPlaying)) draw(dt || 0.016);
  wasPlaying = on;
  requestAnimationFrame(loop);
}
function size() {
  const r = F.getBoundingClientRect();
  W = Math.round(r.width) || 1200;
  H = Math.round(r.height) || 560;
  F.setAttribute("viewBox", `0 0 ${W} ${H}`);
  for (const e of [back, dim]) {
    e.setAttribute("width", W);
    e.setAttribute("height", H);
  }
  S.fig = W < 700 ? 2.1 : 1.75;
  S.big = W < 700 ? 5 : 6;
  path1 = framing(false);
  path2 = framing(true);
  cam = null;
}
function pick(k) {
  lens = k;
  tabs.select(k);
  if (note) clear();
  said = 0;
  if (G) draw();
}
const tabs = Tabs(KEYS, pick);
function open(k, go) {
  id = k;
  G = GAME[k];
  L.men.innerHTML = L.feet.innerHTML = "";
  G.tracks.forEach((q, n) => {
    q.f = figure(q.t);
    q.s ||= smoothTrack(q.p);
    q.f.e.dataset.n = n;
    q.phase = n;
  });
  S.order = "";
  clear();
  seen.clear();
  t = rest = 0;
  on = false;
  size();
  rows = [];
  const keep = t;
  for (let i = 0; i < G.n; i++) {
    t = i / G.rate;
    const N = now(),
      m = G.c[i] === 4 ? null : measure(N.D, N.A, G.g, N.ball);
    if (m) m.side = 0;
    rows.push(m);
  }
  t = keep;
  rows = smooth(rows, 2);
  put($("score"), G.score);
  const B = $("bar");
  B.innerHTML = "";
  for (const n of G.notes) {
    const e = document.createElement("b");
    e.style.left = (100 * n.t) / ((G.n - 1) / G.rate) + "%";
    B.append(e);
  }
  document
    .querySelectorAll("#moments button")
    .forEach((b) => {
      b.setAttribute("aria-pressed", b.dataset.k === k);
      if (b.dataset.k === k) $("moments").scrollLeft = b.offsetLeft - $("moments").offsetLeft - 14;
    });
  draw();
  if (go) play();
}
Object.keys(GAME)
  .sort()
  .forEach((k) => {
    const b = document.createElement("button"),
      s = document.createElement("span");
    b.dataset.k = k;
    s.textContent = GAME[k].clock;
    b.title = GAME[k].title;
    b.append(s, GAME[k].title);
    b.onclick = () => open(k, true);
    $("moments").append(b);
  });
$("play").onclick = F.onclick = () => {
  if (on) on = false;
  else play();
  draw();
};
$("seek").oninput = (e) => {
  if (note) clear();
  on = false;
  rest = 0;
  t = ((e.target.value / 1000) * (G.n - 1)) / G.rate;
  cam = null;
  said = 0;
  seen = new Set(G.notes.filter((n) => n.t < t));
  draw();
};
new ResizeObserver(() => {
  if (!G) return;
  size();
  note ? show(note) : draw();
}).observe(F);
addEventListener("keydown", (e) => {
  if (
    e.code === "Space" &&
    !$("dlg").open &&
    !/BUTTON|INPUT|SELECT|A/.test(document.activeElement.tagName)
  ) {
    e.preventDefault();
    $("play").click();
  }
});
if ($("how"))
  $("how").onclick = () => {
    on = false;
    rest = 0;
    $("dlg").showModal();
  };
$("tour").setAttribute("aria-pressed", cycle);
$("tour").onclick = () => {
  cycle = !cycle;
  rest = 0;
  $("tour").setAttribute("aria-pressed", cycle);
};
const first = new URLSearchParams(location.search).get("s");
(document.fonts ? document.fonts.ready : Promise.resolve()).then(() => {
  open(
    Object.hasOwn(GAME, first) ? first : Object.keys(GAME).sort()[0],
    !matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  pick("block");
  requestAnimationFrame(loop);
});

$("continue").onclick = () => {
  play();
  draw();
};
const player = $("player");
function syncScreen() {
  const active = !!document.fullscreenElement || player.classList.contains("expanded");
  $("expand").classList.toggle("active", active);
  $("expand").setAttribute("aria-label", active ? "Exit full screen" : "Full screen");
  $("expand").title = active ? "Exit full screen (F)" : "Full screen (F)";
  if (G) {
    size();
    note ? show(note) : draw();
  }
}
$("expand").onclick = async () => {
  if (document.fullscreenElement) return document.exitFullscreen();
  if (!player.classList.contains("expanded") && player.requestFullscreen) {
    try {
      await player.requestFullscreen();
      return;
    } catch {
      /* Use the page viewport instead. */
    }
  }
  player.classList.toggle("expanded");
  syncScreen();
};
document.addEventListener("fullscreenchange", syncScreen);
addEventListener("keydown", (e) => {
  if (!G || $("dlg").open || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === "Escape" && player.classList.contains("expanded")) $("expand").click();
  if (/INPUT|SELECT/.test(e.target.tagName)) return;
  if (e.code === "KeyF" && !e.repeat) $("expand").click();
  if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
    e.preventDefault();
    $("seek").value = (1000 * (t + (e.key === "ArrowLeft" ? -1 : 1)) * G.rate) / (G.n - 1);
    $("seek").oninput({ target: $("seek") });
  }
});
