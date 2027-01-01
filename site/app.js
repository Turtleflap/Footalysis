"use strict";
const REPO = "https://github.com/Turtleflap/Football-tactics-analysis";
const $ = (i) => document.getElementById(i),
  NS = "http://www.w3.org/2000/svg",
  BL = ["High block", "Mid block", "Low block"],
  COL = ["var(--high)", "var(--mid)", "var(--low)"],
  HEX = ["#ffb648", "#73adf5", "#254982"],
  INK = ["#15171b", "#15171b", "#fff"];
const OTHER = {
  3: "Direct ball",
  4: "Transition",
  5: "Quick break",
  6: "Set piece",
  7: "Loose play",
};
const el = (n, a, p) => {
    const e = document.createElementNS(NS, n);
    for (const k in a) e.setAttribute(k, a[k]);
    p && p.append(e);
    return e;
  },
  pct = (x) => Math.round(100 * x) + "%";

/* The network: each player is encoded alone, then pooled with mean and max. Missing players are simply left out. */
const lin = (n, x) => {
    const W = NET[n + ".weight"],
      b = NET[n + ".bias"],
      I = x.length;
    return b.map((v, o) => {
      for (let i = 0; i < I; i++) v += W[o * I + i] * x[i];
      return v;
    });
  },
  relu = (v) => v.map((x) => (x > 0 ? x : 0));
function predict(P, L) {
  // P: [[x,y]|null], x towards the defended goal
  const mean = Array(48).fill(0),
    max = Array(48).fill(0);
  let n = 0;
  for (const p of P)
    if (p) {
      n++;
      relu(lin("b", relu(lin("a", [(L / 2 - p[0]) / 50, p[1] / 34])))).forEach((v, i) => {
        mean[i] += v;
        if (v > max[i]) max[i] = v;
      });
    }
  const z = lin("d", relu(lin("c", mean.map((v) => v / Math.max(n, 1)).concat(max)))),
    m = Math.max(...z),
    e = z.map((v) => Math.exp(v - m)),
    s = e[0] + e[1] + e[2];
  return e.map((v) => v / s);
}
if (typeof module !== "undefined") module.exports = { predict };

if (typeof window !== "undefined" && window.document) {
  const b64 = (s, T) => {
    const b = atob(s),
      u = new Uint8Array(b.length);
    for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
    return new T(u.buffer);
  };
  let M,
    D,
    t = 0,
    playing = !matchMedia("(prefers-reduced-motion: reduce)").matches,
    edit = null,
    last = 0,
    dots = [],
    sigma = 0,
    tv = false,
    runs = [];
  const info = (i) => {
    const m = D.meta[i];
    return { y: m & 7, home: !!(m & 8), s: m & 16 ? 1 : -1 };
  };
  const rnd = (i, k) => {
    const u = (a) => {
        const x = Math.sin(a * 12.9898 + 78.233) * 43758.5453;
        return x - Math.floor(x);
      },
      a = u(i * 44 + k * 2 + 1),
      b = u(i * 44 + k * 2 + 2);
    return Math.sqrt(-2 * Math.log(a + 1e-9)) * Math.cos(6.28318 * b);
  };
  const raw = (i, k) => {
    const x = D.pos[(i * 22 + k) * 2],
      y = D.pos[(i * 22 + k) * 2 + 1];
    return x === 32767 ? null : [x / 10, y / 10];
  };
  const seen = (i, k) => k % 11 === 0 || (D.det[i] >>> k) & 1;
  function at(k) {
    // position of slot k now: edited, or interpolated between 2 Hz samples
    if (edit) return edit[k];
    const i = Math.floor(t),
      j = Math.min(i + 1, M.n - 1),
      a = raw(i, k),
      b = raw(j, k),
      w = t - i,
      def = info(i).home === k < 11 && k % 11;
    if (!a) return null;
    let p = a;
    if (b && D.f[j] - D.f[i] === 5 && Math.hypot(a[0] - b[0], a[1] - b[1]) < 7)
      p = [a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w];
    return sigma && def
      ? [
          p[0] + sigma * (rnd(i, k) * (1 - w) + rnd(j, k) * w),
          p[1] + sigma * (rnd(i, k + 50) * (1 - w) + rnd(j, k + 50) * w),
        ]
      : p;
  }
  function clock(i) {
    const h = D.f[i] >= M.p2 ? 1 : 0,
      s = Math.floor((D.f[i] - M.start[h]) / 10) + h * 2700;
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  }

  function buildPitch() {
    const S = $("pitch"),
      L = M.L,
      W = M.W;
    S.innerHTML = "";
    S.setAttribute("viewBox", `${-L / 2 - 3} ${-W / 2 - 3} ${L + 6} ${W + 6}`);
    const g = el("g", { fill: "none", stroke: "#788493", "stroke-width": 0.28 }, S);
    el("rect", { x: -L / 2, y: -W / 2, width: L, height: W }, g);
    el("path", { d: `M0 ${-W / 2}V${W / 2}` }, g);
    el("circle", { r: 9.15 }, g);
    for (const s of [-1, 1]) {
      const X = (s * L) / 2;
      el(
        "path",
        {
          d: `M${X} -20.15h${-s * 16.5}v40.3h${s * 16.5}M${X} -9.16h${-s * 5.5}v18.32h${s * 5.5}M${X} -3.66h${s * 2}v7.32h${-s * 2}`,
        },
        g,
      );
      el(
        "path",
        { d: `M${X - s * 16.5} -7.31A9.15 9.15 0 0 ${s > 0 ? 0 : 1} ${X - s * 16.5} 7.31` },
        g,
      );
    }
    S.band = el("rect", { id: "band", rx: 1, opacity: 0.28 }, S);
    dots = [...Array(22)].map((_, k) => {
      const c = el(
        "circle",
        {
          class: "p",
          r: k % 11 ? 1.75 : 1.4,
          fill: k < 11 ? "var(--home)" : "var(--away)",
          "data-k": k,
        },
        S,
      );
      drag(c, k);
      return c;
    });
    S.ball = el(
      "circle",
      { r: 0.85, fill: "#15171b", stroke: "#fff", "stroke-width": 0.3, "pointer-events": "none" },
      S,
    );
  }
  function freeze() {
    if (!edit) {
      const e = [...Array(22)].map((_, k) => at(k));
      edit = e;
    }
    play(false);
    $("reset").hidden = false;
  }
  function drag(c, k) {
    const mv = (e) => {
      const m = $("pitch").getScreenCTM().inverse(),
        p = new DOMPoint(e.clientX, e.clientY).matrixTransform(m);
      edit[k] = [
        Math.max(-M.L / 2, Math.min(M.L / 2, p.x)),
        Math.max(-M.W / 2, Math.min(M.W / 2, -p.y)),
      ];
      draw();
    };
    c.addEventListener("pointerdown", (e) => {
      if (!c.classList.contains("d")) return;
      e.preventDefault();
      freeze();
      c.setPointerCapture(e.pointerId);
      c.onpointermove = mv;
    });
    c.addEventListener("pointerup", () => (c.onpointermove = null));
    c.addEventListener("pointercancel", () => (c.onpointermove = null));
    c.addEventListener("keydown", (e) => {
      const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[
        e.key
      ];
      if (!d || !c.classList.contains("d")) return;
      e.preventDefault();
      freeze();
      edit[k] = [edit[k][0] + d[0], edit[k][1] + d[1]];
      draw();
    });
  }
  function draw() {
    const i = Math.floor(t),
      { y, home, s } = info(i),
      S = $("pitch"),
      P = [],
      settled = y < 3 || edit,
      name = home ? M.home : M.away;
    dots.forEach((c, k) => {
      const p = at(k),
        def = k < 11 === home && k % 11 > 0,
        hid = def && tv && !seen(i, k);
      c.style.display = p ? "" : "none";
      if (!p) return;
      c.setAttribute("cx", p[0]);
      c.setAttribute("cy", -p[1]);
      c.classList.toggle("d", def);
      c.classList.toggle("gone", hid);
      c.style.stroke = hid ? (home ? "var(--home)" : "var(--away)") : "";
      if (def) {
        c.setAttribute("tabindex", 0);
        c.setAttribute("aria-label", `${name} player, arrow keys move`);
        P.push(hid ? null : [p[0] * s, p[1] * s]);
      } else {
        c.removeAttribute("tabindex");
        c.removeAttribute("aria-label");
      }
    });
    const b = [D.ball[i * 2], D.ball[i * 2 + 1]],
      j = Math.min(i + 1, M.n - 1),
      ok = D.f[j] - D.f[i] === 5 && D.ball[j * 2] !== 32767,
      w = ok ? t - i : 0;
    S.ball.style.display = b[0] === 32767 ? "none" : "";
    S.ball.setAttribute("cx", (b[0] + (ok ? D.ball[j * 2] - b[0] : 0) * w) / 10);
    S.ball.setAttribute("cy", -(b[1] + (ok ? D.ball[j * 2 + 1] - b[1] : 0) * w) / 10);
    $("who").textContent = `${name} defending, ${clock(i)}`;
    const V = P.filter(Boolean),
      pr = settled && V.length ? predict(P, M.L) : null;
    if (pr) {
      const c = pr.indexOf(Math.max(...pr)),
        xs = V.map((p) => p[0] * s),
        ys = V.map((p) => p[1] * s),
        a = Math.min(...xs),
        z = Math.max(...xs),
        q = Math.min(...ys),
        r = Math.max(...ys);
      S.band.style.display = "";
      for (const [n, v] of Object.entries({
        x: a - 2.4,
        y: -r - 2.4,
        width: z - a + 4.8,
        height: r - q + 4.8,
      }))
        S.band.setAttribute(n, v);
      S.band.style.fill = COL[c];
      $("call").textContent = BL[c];
      $("truth").textContent = edit
        ? "You moved a player, so there is no label to compare with."
        : `SkillCorner’s label: ${BL[y].toLowerCase()}. ${c === y ? "Same answer." : "The model disagrees."}`;
    } else {
      S.band.style.display = "none";
      $("call").textContent = OTHER[y] || "No players";
      $("truth").textContent = "Not settled defending, so the model isn’t asked here.";
    }
    BL.forEach((_, c) => {
      $("p" + c).style.width = pr ? 100 * pr[c] + "%" : 0;
      $("q" + c).textContent = pr ? pct(pr[c]) : "";
    });
    $("seek").value = i;
    $("seek").setAttribute("aria-valuetext", clock(i));
    strip(i);
  }
  let img;
  function buildStrip() {
    const c = $("strip"),
      r = devicePixelRatio || 1,
      W = c.clientWidth * r,
      H = 56 * r;
    if (!W) return;
    c.width = W;
    c.height = H;
    const o = (img = document.createElement("canvas"));
    o.width = W;
    o.height = H;
    const g = o.getContext("2d"),
      h = H / 2 - 2 * r;
    g.fillStyle = "#e6e8ec";
    g.fillRect(0, 0, W, h);
    g.fillRect(0, H / 2 + r, W, h);
    for (let i = 0; i < M.n; i++) {
      const { y, home } = info(i);
      if (y > 2) continue;
      g.fillStyle = HEX[D.pred[i]];
      g.fillRect((i / M.n) * W, home ? 0 : H / 2 + r, Math.max(W / M.n, 1) + 0.5, h);
    }
    g.font = `600 ${13 * r}px Arial,sans-serif`;
    g.textBaseline = "middle";
    [M.home, M.away].forEach((n, k) => {
      const y = k ? H / 2 + r : 0,
        w = g.measureText(n).width;
      g.fillStyle = "#ffffff";
      g.fillRect(0, y, w + 14 * r, h);
      g.fillStyle = "#15171b";
      g.fillText(n, 5 * r, y + h / 2 + r * 0.5);
    });
  }
  function strip(i) {
    const c = $("strip"),
      g = c.getContext("2d");
    if (!img) return;
    g.clearRect(0, 0, c.width, c.height);
    g.drawImage(img, 0, 0);
    const x = (i / M.n) * c.width,
      r = devicePixelRatio || 1;
    g.fillStyle = "#15171b";
    g.fillRect(x - r, 0, 2 * r, c.height);
  }
  function play(on) {
    playing = on;
    $("play").textContent = on ? "Pause" : "Play";
  }
  function unedit() {
    edit = null;
    $("reset").hidden = true;
  }
  function go(i, on = true) {
    unedit();
    t = i;
    play(on);
    draw();
  }
  function tick(ts) {
    const dt = Math.min(ts - last, 100);
    last = ts;
    if (playing && D && !document.hidden) {
      t += (dt / 500) * $("speed").value;
      if (t >= M.n - 1) {
        t = M.n - 1;
        play(false);
      }
      draw();
    }
    requestAnimationFrame(tick);
  }

  function report() {
    $("teams").innerHTML = "";
    const box = $("teams");
    for (const k of ["home", "away"]) {
      const s = M.stats[k],
        n = M[k],
        d = document.createElement("div"),
        diff = [0, 1, 2].map((c) => s.h2[c] - s.h1[c]),
        c = diff.reduce((b, v, i) => (Math.abs(v) > Math.abs(diff[b]) ? i : b), 0);
      const bar = (l, v) =>
        `<span>${l}</span><div class="sb" role="img" aria-label="${v.map((x, i) => BL[i] + " " + pct(x)).join(", ")}">${v.map((x, i) => `<span style="flex:${x};background:${HEX[i]};color:${INK[i]}">${x > 0.09 ? pct(x) : ""}</span>`).join("")}</div>`;
      const word = BL[c].toLowerCase(),
        big = Math.abs(diff[c]) >= 0.08,
        L = [];
      L.push([
        big
          ? `${diff[c] > 0 ? "More" : "Less"} ${word} after half-time: ${pct(s.h1[c])} of settled defending became ${pct(s.h2[c])}.`
          : "The block height barely changed after half-time.",
        null,
      ]);
      L.push([
        `Longest low block lasted ${Math.round(s.spell[2][1])} seconds. Did they get out, or just clear it?`,
        s.spell[2][0],
      ]);
      L.push([
        `Longest high block lasted ${Math.round(s.spell[0][1])} seconds. Who sets off the press?`,
        s.spell[0][0],
      ]);
      if (s.length[1] && s.length[2])
        L.push([
          `From front to back the team measures ${Math.round(s.length[1])} m in a mid block and ${Math.round(s.length[2])} m in a low block.`,
          null,
        ]);
      d.innerHTML = `<h3><i style="background:var(--${k})"></i>${n}</h3><div class="bars">${bar("First half", s.h1)}${bar("Second half", s.h2)}</div><ul></ul>`;
      for (const [x, i] of L) {
        const li = document.createElement("li"),
          sp = document.createElement("span");
        sp.textContent = x;
        li.append(sp);
        if (i !== null) {
          const b = document.createElement("button");
          b.textContent = "Watch";
          b.setAttribute("aria-label", "Watch: " + x);
          b.onclick = () => {
            go(i);
            $("pitch").scrollIntoView({ block: "center" });
          };
          li.append(b);
        }
        d.querySelector("ul").append(li);
      }
      box.append(d);
    }
  }
  function chart() {
    const S = $("chart"),
      m = METRICS,
      X = (v) => 46 + (v / 5) * 290,
      Y = (v) => 236 - ((v - 0.75) / 0.15) * 206,
      xs = [0, 1, 2, 3, 5],
      q = "#626871",
      txt = (x, y, s, a = {}) => {
        el("text", { x, y, fill: q, "font-size": 14, ...a }, S).textContent = s;
      };
    for (const v of [0.75, 0.8, 0.85, 0.9]) {
      el("path", { d: `M46 ${Y(v)}H336`, stroke: "#e6e8ec" }, S);
      txt(38, Y(v) + 5, pct(v), { "text-anchor": "end" });
    }
    xs.forEach((v) => txt(X(v), 256, v + " m", { "text-anchor": "middle" }));
    for (const [k, c, l1, l2] of [
      ["clean", "#8a6d1f", "Trained on", "clean positions"],
      ["messy", "#254982", "Trained on", "messy positions"],
    ]) {
      el(
        "path",
        {
          d: "M" + xs.map((v, i) => X(v) + " " + Y(m[k][i])).join("L"),
          fill: "none",
          stroke: c,
          "stroke-width": 2.5,
        },
        S,
      );
      const y = Y(m[k][4]);
      txt(346, y - 3, l1, { fill: "#15171b" });
      txt(346, y + 14, l2, { fill: "#15171b" });
      xs.forEach((v, i) => {
        const p = el(
          "circle",
          { cx: X(v), cy: Y(m[k][i]), r: 4.5, fill: c, stroke: "#e6e8ec", "stroke-width": 2 },
          S,
        );
        el("title", {}, p).textContent = `${l1} ${l2}, ${v} m error: ${(100 * m[k][i]).toFixed(1)}%`;
      });
    }
    $("acc").textContent = $("net").textContent = $("barnet").style.width = pct(m.acc);
    $("rule").textContent = $("barrule").style.width = pct(m.rule.acc);
    $("tvacc").textContent = pct(m.tv.acc);
    $("acctext").textContent =
      `High, mid or low. ${m.n.toLocaleString("en-GB")} frames from 20 professional matches.`;
    $("tab").innerHTML =
      "<tr><th>Position error</th><th>Clean training</th><th>Messy training</th></tr>" +
      xs
        .map(
          (v, i) =>
            `<tr><td>${v} m</td><td>${(100 * m.clean[i]).toFixed(1)}%</td><td>${(100 * m.messy[i]).toFixed(1)}%</td></tr>`,
        )
        .join("") +
      `<tr><td>TV picture only</td><td>${(100 * m.tv_clean.acc).toFixed(1)}%</td><td>${(100 * m.tv.acc).toFixed(1)}%</td></tr>`;
  }
  function start(id) {
    M = MATCHES.find((m) => m.id === id);
    const r = MATCH[id];
    D =
      r.D ||
      (r.D = {
        pos: b64(r.pos, Int16Array),
        ball: b64(r.ball, Int16Array),
        det: b64(r.det, Uint32Array),
        meta: b64(r.meta, Uint8Array),
        f: b64(r.f, Int32Array),
      });
    if (!D.pred) {
      D.pred = new Uint8Array(M.n);
      for (let i = 0; i < M.n; i++) {
        const { y, home, s } = info(i);
        if (y > 2) continue;
        const P = [];
        for (let k = 1; k < 11; k++) {
          const p = raw(i, k + (home ? 0 : 11));
          P.push(p && [p[0] * s, p[1] * s]);
        }
        const q = predict(P, M.L);
        D.pred[i] = q.indexOf(Math.max(...q));
      }
    }
    runs = [];
    for (let i = 1; i < M.n; i++)
      if (
        info(i).y < 3 &&
        (info(i - 1).y > 2 || info(i).home !== info(i - 1).home || D.f[i] - D.f[i - 1] > 5)
      )
        runs.push(i);
    $("seek").max = M.n - 1;
    unedit();
    t = M.stats.away.spell[0][0];
    buildPitch();
    buildStrip();
    report();
    draw();
  }
  function load(id) {
    if (window.MATCH && MATCH[id]) return start(id);
    const s = document.createElement("script");
    s.src = `data/${id}.js`;
    s.onload = () => start(id);
    s.onerror = () => {
      $("call").textContent = "No data";
      $("truth").textContent = "The match file did not load. Reload the page to try again.";
    };
    document.head.append(s);
  }

  $("prob").innerHTML = BL.map(
    (n, c) =>
      `<dt>${n.split(" ")[0]}</dt><dd class="t"><i id="p${c}" style="background:${HEX[c]}"></i></dd><dd class="n" id="q${c}"></dd>`,
  ).join("");
  $("legend").innerHTML =
    BL.map((n, c) => `<span><i style="background:${HEX[c]}"></i>${n}</span>`).join("") +
    "<span>The strip shows the whole match, one row per defending team.</span>";
  MATCHES.forEach((m) =>
    $("match").add(new Option(`${m.home} ${m.score[0]}–${m.score[1]} ${m.away}`, m.id)),
  );
  if (REPO) {
    $("repo").href = REPO;
    $("repo").hidden = false;
  }
  $("play").onclick = () => {
    const on = !playing;
    if (on) unedit();
    if (on && t >= M.n - 1) t = 0;
    play(on);
    draw();
  };
  $("next").onclick = () => go(runs.find((i) => i > t + 1) ?? runs[0], playing);
  $("reset").onclick = () => {
    unedit();
    draw();
  };
  $("match").onchange = (e) => load(e.target.value);
  $("seek").oninput = (e) => go(+e.target.value, false);
  $("tv").onchange = (e) => {
    tv = e.target.checked;
    draw();
  };
  $("noise").oninput = (e) => {
    sigma = +e.target.value;
    $("nout").textContent = sigma + " m";
    if (edit) unedit();
    draw();
  };
  addEventListener("resize", () => {
    if (D) {
      buildStrip();
      draw();
    }
  });
  document.fonts?.ready.then(() => {
    if (D) {
      buildStrip();
      draw();
    }
  });
  play(playing);
  chart();
  load(MATCHES[0].id);
  requestAnimationFrame(tick);
}
