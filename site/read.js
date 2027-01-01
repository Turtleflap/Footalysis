"use strict";
/* Measures the defending team and shows one thing at a time. Used by the video page and the Brazil–Norway page.
   D and A are the defenders and attackers as [x, y] in metres from the centre spot. g is +1 when the defended goal is on the right. */
const $ = (i) => document.getElementById(i),
  NS = "http://www.w3.org/2000/svg",
  clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const el = (n, a, p) => {
  const e = document.createElementNS(NS, n);
  for (const k in a) e.setAttribute(k, a[k]);
  p && p.append(e);
  return e;
};
const put = (e, v) => {
  if (e.textContent !== v) e.textContent = v;
};
const HEX = ["#ffb648", "#73adf5", "#254982"],
  WORD = ["High block", "Mid block", "Low block"],
  YEL = "#ffd23f",
  INK = "#15171b";
const LIMIT = { behind: [28, 43], length: [24.4, 32.2], width: [33.9, 38.5], gap: [12.1, 14.9] }; // the lower and upper third of 15,937 defending moments in three professional matches

/* ---- measuring ---- */
const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]),
  dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
function hull(P) {
  P = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const h = (Q) => {
    const r = [];
    for (const p of Q) {
      while (r.length > 1 && cross(r.at(-2), r.at(-1), p) <= 0) r.pop();
      r.push(p);
    }
    r.pop();
    return r;
  };
  return h(P).concat(h(P.reverse()));
}
const area = (P) =>
  Math.abs(
    P.reduce((s, p, i) => {
      const q = P[(i + 1) % P.length];
      return s + p[0] * q[1] - q[0] * p[1];
    }, 0),
  ) / 2;
function nearer(P, a, b) {
  // the part of polygon P that is closer to a than to b
  const f = (p) => (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2 - (p[0] - b[0]) ** 2 - (p[1] - b[1]) ** 2,
    r = [];
  P.forEach((p, i) => {
    const q = P[(i + 1) % P.length],
      u = f(p),
      v = f(q);
    if (u <= 0) r.push(p);
    if (u * v < 0) {
      const w = u / (u - v);
      r.push([p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w]);
    }
  });
  return r;
}
function cells(D, A) {
  const all = D.concat(A),
    h = hull(all);
  return all.map((p, i) => {
    let c = h;
    for (let j = 0; j < all.length && c.length; j++) if (j !== i) c = nearer(c, p, all[j]);
    return c;
  });
}
const backFour = (D, g) =>
  [...D]
    .sort((a, b) => g * (b[0] - a[0]))
    .slice(0, 4)
    .sort((a, b) => a[1] - b[1]);
const widest = (B) => {
  let k = 0;
  for (let i = 1; i < B.length - 1; i++) if (dist(B[i], B[i + 1]) > dist(B[k], B[k + 1])) k = i;
  return k;
};
function measure(D, A, g, ball) {
  if (D.length < 6) return null;
  const x = D.map((p) => g * p[0]),
    y = D.map((p) => p[1]),
    B = backFour(D, g),
    k = widest(B),
    C = cells(D, A).map((c) => (c.length > 2 ? area(c) : 0)),
    sum = (a) => a.reduce((s, v) => s + v, 0),
    all = sum(C);
  return {
    behind: 52.5 - Math.max(...x),
    length: Math.max(...x) - Math.min(...x),
    width: Math.max(...y) - Math.min(...y),
    gap: dist(B[k], B[k + 1]),
    space: all ? sum(C.slice(0, D.length)) / all : null,
    ball: ball ? D.filter((p) => g * p[0] > g * ball[0]).length : null,
    of: D.length,
  };
}
function smooth(rows, r) {
  // running mean over settled frames with the same team defending
  return rows.map((m, i) => {
    if (!m) return null;
    const o = { ...m };
    for (const k of ["behind", "length", "width", "gap", "space"]) {
      let s = 0,
        n = 0;
      for (let j = i - r; j <= i + r; j++)
        if (rows[j] && rows[j].side === m.side && rows[j][k] != null) {
          s += rows[j][k];
          n++;
        }
      o[k] = n ? s / n : null;
    }
    return o;
  });
}

/* ---- words ---- */
const NUM = ["None", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"],
  third = (k, v) => (v < LIMIT[k][0] ? 0 : v < LIMIT[k][1] ? 1 : 2),
  metres = (v) => Math.round(v) + " m";
const LENS = {
  block: {
    name: "Team shape",
    say: (m, d, a) =>
      [
        `${d} defend far up the pitch to win the ball early. That leaves space behind them.`,
        `${d} wait in the middle of the pitch. ${a} can have the ball, but not get through.`,
        `${d} defend close to their own goal. There is little space behind them, but ${a} can keep the ball nearby.`,
      ][m.c],
    val: (m) => WORD[m.c],
  },
  behind: {
    name: "Space behind the defence",
    val: (m) => metres(m.behind),
    say: (m, d, a) =>
      [
        `Little room behind ${d}. A long ball will usually run through to the goalkeeper.`,
        `Some room behind ${d}. A good pass and a well-timed run can get in.`,
        `A lot of room behind ${d}. One good long ball can send ${a} through on goal.`,
      ][third("behind", m.behind)],
  },
  length: {
    name: "Front to back",
    val: (m) => metres(m.length),
    say: (m, d, a) =>
      [
        `${d} stand close together. It is hard for ${a} to pass through them.`,
        `A normal distance from ${d}’s first player to the last. ${a} need quick passes to get through.`,
        `${d} are stretched. ${a} can find players in the space between them.`,
      ][third("length", m.length)],
  },
  width: {
    name: "Side to side",
    val: (m) => metres(m.width),
    say: (m, d, a) =>
      [
        `${d} protect the middle. The sides are open, so ${a} can go around them.`,
        `${d} cover about half the width of the pitch. The far side is usually open.`,
        `${d} are spread out. That covers the sides, but makes it easier to play through the middle.`,
      ][third("width", m.width)],
  },
  gap: {
    name: "Biggest gap at the back",
    val: (m) => metres(m.gap),
    say: (m, d, a) =>
      [
        `${d}’s back line stands close together. It is hard to slip a pass between them.`,
        `A normal gap between two defenders. A sharp run can still get through.`,
        `A big hole between two defenders. This is where ${a} want to run.`,
      ][third("gap", m.gap)],
  },
  ball: {
    name: "Between ball and goal",
    val: (m) => (m.ball == null ? "–" : `${m.ball} of ${m.of}`),
    say: (m, d, a) =>
      m.ball == null
        ? "The ball is hidden right now."
        : m.ball === m.of
          ? `Everyone the camera sees from ${d} is between the ball and the goal.`
          : m.ball < m.of / 2
            ? `Most of ${d}’s players have been passed and must run back.`
            : `${NUM[m.of - m.ball]} of ${d}’s players ${m.of - m.ball === 1 ? "is" : "are"} on the wrong side of the ball and can’t help defend.`,
  },
  space: {
    name: "Space controlled",
    val: (m) => (m.space == null ? "–" : Math.round(100 * m.space) + "%"),
    say: (m, d, a) =>
      `Each patch is coloured by the closest player. ${d} are closest to ${Math.round(100 * m.space)}% of the area where the players are.`,
  },
};

/* ---- drawing on the grass. S.px turns metres into picture units, S.u is picture units per screen pixel ---- */
function Pen(S) {
  const f = (p) => p[0].toFixed(1) + " " + p[1].toFixed(1),
    line = (P, closed) => {
      const r = [];
      P.forEach((p, i) => {
        const q = P[i + 1] || (closed && P[0]);
        if (!q) {
          r.push(S.px(p[0], p[1]));
          return;
        }
        const n = Math.max(1, Math.ceil(dist(p, q) / 6));
        for (let k = 0; k < n; k++)
          r.push(S.px(p[0] + ((q[0] - p[0]) * k) / n, p[1] + ((q[1] - p[1]) * k) / n));
      });
      return "M" + r.map(f).join("L") + (closed ? "Z" : "");
    };
  const pen = {
    line,
    fill: (P, c, o) => `<path d="${line(P, true)}" fill="${c}" fill-opacity="${o}"/>`,
    stroke: (P, c, w, x = "") =>
      `<path d="${line(P)}" fill="none" stroke="${c}" stroke-width="${(w * S.u * (S.film ? 1.35 : 1)).toFixed(2)}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`,
    ring: (p, c, r = 1.15, o = 0.35) => {
      const a = S.px(...p),
        b = S.px(p[0] + r, p[1]),
        q = S.px(p[0], p[1] - r);
      return `<ellipse cx="${a[0].toFixed(1)}" cy="${a[1].toFixed(1)}" rx="${Math.max(Math.abs(b[0] - a[0]), 9 * S.u).toFixed(1)}" ry="${Math.max(Math.abs(q[1] - a[1]), 3.5 * S.u).toFixed(1)}" fill="${c}" fill-opacity="${o}" stroke="${c}" stroke-width="${(2.5 * S.u).toFixed(2)}"/>`;
    },
    head: (p, v, c, s = 1.7) =>
      `<path d="${line([p, [p[0] - v[0] * s - v[1] * s * 0.55, p[1] - v[1] * s + v[0] * s * 0.55], [p[0] - v[0] * s + v[1] * s * 0.55, p[1] - v[1] * s - v[0] * s * 0.55]], true)}" fill="${c}"/>`,
    span: (a, b, c = "#fff", w = 3) => {
      const l = dist(a, b) || 1,
        v = [(b[0] - a[0]) / l, (b[1] - a[1]) / l],
        s = Math.min(1.7, l * 0.3),
        i = (p, k) => [p[0] + v[0] * k, p[1] + v[1] * k];
      return (
        pen.stroke([i(a, s * 0.8), i(b, -s * 0.8)], c, w) +
        pen.head(b, v, c, s) +
        pen.head(a, [-v[0], -v[1]], c, s)
      );
    },
    paint: (t, x, y, size, c = "#fff") => {
      const p = S.px(x, y),
        a = S.px(x + 1, y),
        b = S.px(x, y - 1),
        ex = Math.hypot(a[0] - p[0], a[1] - p[1]),
        k = (S.film ? (66 * S.u) / ex : size) / 100,
        lean = S.film ? 0.25 : 1,
        h = Math.max(
          1,
          Math.min(
            2.2,
            (0.62 * Math.hypot(a[0] - p[0], a[1] - p[1])) / Math.hypot(b[0] - p[0], b[1] - p[1]),
          ),
        );
      return `<text transform="matrix(${[(a[0] - p[0]) * k, (a[1] - p[1]) * k, (b[0] - p[0]) * k * h * lean, S.film ? ex * k * 0.82 : (b[1] - p[1]) * k * h, p[0], p[1]].map((v) => v.toFixed(4)).join(" ")})" text-anchor="middle" dominant-baseline="central" font-family="Arial,sans-serif" font-weight="600" font-size="100" fill="${c}" stroke="${INK}" stroke-opacity=".55" stroke-width="7" paint-order="stroke">${t}</text>`;
    },
  };
  return pen;
}
function lensArt(k, S, D, A, g, m, ball, kit, HI = YEL) {
  // returns the drawing and the defenders to light up
  const P = Pen(S),
    x = D.map((p) => g * p[0]),
    y = D.map((p) => p[1]),
    deep = g * Math.max(...x),
    high = g * Math.min(...x),
    lo = Math.min(...y),
    hi = Math.max(...y),
    goal = g * 52.5,
    big = S.big || 6,
    sees = (...q) =>
      !S.view ||
      q.every((p) => {
        const a = S.px(...p),
          o = 26 * S.u;
        return (
          a[0] > S.view[0] + o && a[0] < S.view[2] - o && a[1] > S.view[1] + o && a[1] < S.view[3] - o
        );
      }),
    best = (c, f) => c.find((v) => sees(...f(v))) ?? c[1];
  let s = "",
    lit = null;
  if (k === "block") {
    const h = hull(D);
    s =
      P.fill(h, HEX[m.c], m.c === 2 ? 0.55 : 0.45) +
      P.stroke([...h, h[0]], "#fff", 2.5, 'stroke-opacity=".9"');
  }
  if (k === "behind") {
    const c = clamp(D[x.indexOf(Math.max(...x))][1], -14, 14),
      z = Math.min(big * 1.25, Math.max(m.behind * 0.3, 2.6));
    s =
      P.fill(
        [
          [deep, -34],
          [goal, -34],
          [goal, 34],
          [deep, 34],
        ],
        HI,
        0.26,
      ) +
      P.stroke(
        [
          [deep, -34],
          [deep, 34],
        ],
        HI,
        4,
      ) +
      P.span([deep, c], [goal, c], "#fff") +
      P.paint(metres(m.behind), (deep + goal) / 2, c - z * 0.95, z);
    lit = D.filter((p) => Math.abs(p[0] - deep) < 0.1);
  }
  if (k === "length") {
    const e = best([Math.max(lo - 3, -33), (lo + hi) / 2, lo + 2, hi - 2], (v) => [
        [high, v],
        [deep, v],
      ]),
      low = Math.min(e, lo);
    s =
      P.fill(
        [
          [high, lo],
          [deep, lo],
          [deep, hi],
          [high, hi],
        ],
        "#fff",
        0.13,
      ) +
      P.stroke(
        [
          [high, low],
          [high, hi],
        ],
        HI,
        3,
      ) +
      P.stroke(
        [
          [deep, low],
          [deep, hi],
        ],
        HI,
        3,
      ) +
      P.span([high, e], [deep, e]) +
      P.paint(
        metres(m.length),
        (high + deep) / 2,
        e > -24 && e < lo ? e - big * 0.85 : e + big * (S.film ? 0.7 : 0.95),
        big,
      );
  }
  if (k === "width") {
    const e = best([high - g * 3, (high + deep) / 2, deep - g * 3], (v) => [
        [v, lo],
        [v, hi],
      ]),
      far = g * e < g * high ? e : high;
    s =
      P.fill(
        [
          [high, lo],
          [deep, lo],
          [deep, hi],
          [high, hi],
        ],
        "#fff",
        0.13,
      ) +
      P.stroke(
        [
          [far, lo],
          [deep, lo],
        ],
        HI,
        3,
      ) +
      P.stroke(
        [
          [far, hi],
          [deep, hi],
        ],
        HI,
        3,
      ) +
      P.span([e, lo], [e, hi]) +
      P.paint(metres(m.width), e - g * big * (S.film ? 0.8 : 1.05), (lo + hi) / 2, big);
  }
  if (k === "gap") {
    const B = backFour(D, g),
      i = widest(B),
      a = B[i],
      b = B[i + 1],
      q = 9 * g,
      c = (v) => clamp(v, -52.5, 52.5);
    s =
      P.fill([a, b, [c(b[0] + q), b[1]], [c(a[0] + q), a[1]]], HI, 0.34) +
      P.stroke(B, "#fff", 2.5, 'stroke-opacity=".8"') +
      P.stroke([a, b], HI, 5) +
      P.paint(
        metres(m.gap),
        clamp((a[0] + b[0]) / 2 + g * 5, -49, 49),
        (a[1] + b[1]) / 2,
        Math.min(big * 0.8, 4.6),
      );
    lit = [a, b];
  }
  if (k === "ball" && ball) {
    s =
      P.fill(
        [
          [ball[0], -34],
          [goal, -34],
          [goal, 34],
          [ball[0], 34],
        ],
        "#fff",
        0.15,
      ) +
      P.stroke(
        [
          [ball[0], -34],
          [ball[0], 34],
        ],
        "#fff",
        2.5,
        `stroke-dasharray="${2 * S.u} ${8 * S.u}"`,
      );
    lit = D.filter((p) => g * p[0] > g * ball[0]);
  }
  if (k === "space") {
    const C = cells(D, A);
    s = C.map((c, i) =>
      c.length > 2
        ? `<path d="${P.line(c, true)}" fill="${kit[i < D.length ? 0 : 1]}" fill-opacity=".55" stroke="#fff" stroke-opacity=".75" stroke-width="${S.u}"/>`
        : "",
    ).join("");
  }
  return { s, lit };
}

/* ---- the row of numbers under the picture ---- */
function Tabs(keys, pick) {
  const box = $("tabs"),
    B = {};
  box.innerHTML = "";
  let on = null;
  for (const k of keys) {
    const b = document.createElement("button"),
      s = document.createElement("span"),
      v = document.createElement("b");
    s.textContent = {
      block: "Team shape",
      behind: "Space behind",
      length: "Depth",
      width: "Width",
      gap: "Biggest gap",
      ball: "Goal side",
      space: "Control",
    }[k];
    const h = document.createElement("small");
    h.textContent = {
      block: "how high up",
      behind: "to own goal",
      length: "front to back",
      width: "side to side",
      gap: "in the back line",
      ball: "behind the ball",
      space: "of the space",
    }[k];
    b.title = "Show on the pitch: " + LENS[k].name.toLowerCase();
    v.textContent = "–";
    b.append(v, s, h);
    b.onclick = () => {
      box.classList.add("used");
      pick(k);
    };
    box.append(b);
    B[k] = [b, v];
  }
  return {
    select: (k) => {
      on = k;
      for (const q in B) B[q][0].setAttribute("aria-pressed", q === k);
    },
    set: (m) => {
      for (const q in B) put(B[q][1], m ? LENS[q].val(m) : "–");
    },
  };
}
