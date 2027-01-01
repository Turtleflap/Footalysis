"use strict";
(() => {
  const $ = (i) => document.getElementById(i),
    NS = "http://www.w3.org/2000/svg",
    V = $("v"),
    HEX = ["#ffb648", "#73adf5", "#1261d5"],
    WORD = ["High block", "Mid block", "Low block"],
    TEAM = ["#5395ff", "#ffffff"];
  const el = (n, a, p) => {
      const e = document.createElementNS(NS, n);
      for (const k in a) e.setAttribute(k, a[k]);
      p && p.append(e);
      return e;
    },
    clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const stage = $("stage"),
    player = $("player");
  let C,
    cam = null,
    camY = 0,
    raf = 0,
    requestId = 0,
    lastTime = 0;
  let zoom = 1;
  const sceneH = () => Math.max(stage.clientWidth / C.aspect, stage.clientHeight * zoom);
  const stamp = (t) => Math.floor(t / 60) + ":" + String(Math.floor(t % 60)).padStart(2, "0");
  const put = (id, value) => {
    if ($(id).textContent !== value) $(id).textContent = value;
  };
  const duration = () => V.duration || C.n / C.rate;
  const px = (x, y) => {
    // pitch metres -> position in the picture, by looking up a grid of projected points
    const G = C.grid,
      a = clamp((x + 55) / 2.5, 0, G.length - 1.001),
      b = clamp((y + 37.5) / 2.5, 0, G[0].length - 1.001),
      i = a | 0,
      j = b | 0,
      u = a - i,
      v = b - j,
      f = (k) =>
        (1 - u) * (1 - v) * G[i][j][k] +
        u * (1 - v) * G[i + 1][j][k] +
        (1 - u) * v * G[i][j + 1][k] +
        u * v * G[i + 1][j + 1][k];
    return [f(0) * C.aspect * 1000, f(1) * 1000];
  };
  const line = (P) => "M" + P.map((p) => p.map((v) => v.toFixed(1)).join(" ")).join("L"),
    along = (a, b, n = 14) =>
      Array.from({ length: n + 1 }, (_, i) =>
        px(a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n),
      );
  function hull(P) {
    P = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const c = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]),
      h = (Q) => {
        const r = [];
        for (const p of Q) {
          while (r.length > 1 && c(r.at(-2), r.at(-1), p) <= 0) r.pop();
          r.push(p);
        }
        r.pop();
        return r;
      };
    return h(P).concat(h(P.reverse()));
  }
  function players(t) {
    const s = clamp(t * C.rate, 0, C.n - 1),
      i = s | 0,
      w = s - i,
      o = [[], []],
      has = C.has?.find(([from, to]) => i >= from && i <= to)?.[2];
    for (const [id, q] of C.tracks.entries()) {
      const k = i - q.i,
        n = q.p.length / 2;
      if (k < 0 || k >= n) continue;
      const m = Math.min(k + 1, n - 1);
      o[q.t].push([
        q.p[2 * k] + (q.p[2 * m] - q.p[2 * k]) * w,
        q.p[2 * k + 1] + (q.p[2 * m + 1] - q.p[2 * k + 1]) * w,
      ]);
      if (id === has) o.ball = o[q.t].at(-1);
    }
    return o;
  }

  // Where the ball is for the camera: on its holder, or on the way from one holder to the next.
  function ballSpot(s) {
    const spot = (n, i) => {
      const q = C.tracks[n],
        k = clamp(i - q.i, 0, q.p.length / 2 - 1),
        a = Math.floor(k),
        b = Math.min(a + 1, q.p.length / 2 - 1);
      return [0, 1].map((v) => q.p[2 * a + v] + (q.p[2 * b + v] - q.p[2 * a + v]) * (k - a));
    };
    const n = C.has ? C.has.findIndex(([, to]) => s <= to) : -1;
    if (n < 0) return null;
    const [from, , id] = C.has[n],
      last = C.has[n - 1];
    if (s >= from) return spot(id, s);
    if (!last || from - last[1] > 6 * C.rate) return null;
    const a = spot(last[2], last[1]),
      b = spot(id, from),
      w = (s - last[1]) / (from - last[1]);
    return [0, 1].map((v) => a[v] + (b[v] - a[v]) * w);
  }

  // The video and both pitch views share one set of interpolated positions.
  const g = $("g");
  const modes = ["block", "behind", "length", "width", "gap", "space"];
  const layer = el("g", {}, g);
  let mode = "block",
    readings = [],
    cycle = !matchMedia("(prefers-reduced-motion: reduce)").matches,
    pinned = false, // a measurement the viewer has chosen stays on screen
    view = "tactics",
    elapsed = 0;
  const tabs = Tabs(modes, (k) => {
    pinned = true;
    setView("tactics");
    selectMode(k);
    draw(true);
  });
  function selectMode(k) {
    mode = k;
    tabs.select(k);
    elapsed = 0;
    $("tour").setAttribute("aria-pressed", cycle);
  }
  // Auto cycle plays the clips once through and shows a new measurement every eight seconds.
  $("tour").onclick = () => {
    cycle = !cycle;
    pinned = false;
    V.loop = !cycle;
    selectMode(mode);
  };
  selectMode(mode);
  function prepareReadings() {
    const raw = Array.from({ length: C.n }, (_, i) => {
      if (C.turn[i]) return null;
      const k = C.side[i],
        teams = players(i / C.rate);
      const m = measure(teams[k], teams[1 - k], k ? 1 : -1, null);
      return m ? { ...m, side: k, c: C.c[i] } : null;
    });
    return smooth(raw, 3);
  }

  const shape = el("g", { fill: "none", "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
  const area = el(
    "path",
    { stroke: "#fff", "stroke-opacity": 0.9, "stroke-width": 2.6, "fill-opacity": 0.38 },
    shape,
  );
  const back = el("path", { stroke: "#ffda60", "stroke-width": 6 }, shape);
  const distanceLine = el(
    "path",
    { stroke: "#ffda60", "stroke-width": 4, "stroke-dasharray": "3 11" },
    shape,
  );
  const pairs = (make) => TEAM.map((color) => Array.from({ length: 13 }, () => make(color)));
  const rings = pairs((color) =>
    el("ellipse", { stroke: color, "stroke-width": 4, fill: "none" }, g),
  );
  const BALL = "#ff7a2f",
    holder = el("g", { class: "holder", stroke: BALL, "stroke-linejoin": "round" }, g),
    holderRing = el("ellipse", { fill: BALL, "fill-opacity": 0.3, "stroke-width": 7 }, holder),
    holderArrow = el("path", { fill: BALL, stroke: "#15171b", "stroke-width": 2.5 }, holder);
  const distanceLabel = el("g", {}, g);
  const box = el("rect", { fill: "#15171b", rx: 6 }, distanceLabel);
  const meterText = el(
    "text",
    { fill: "#fff", "font-weight": 600, "text-anchor": "middle" },
    distanceLabel,
  );

  function createPitch(svg) {
    const marks = el(
      "g",
      { fill: "none", stroke: "#c8cdd5", "stroke-opacity": 0.62, "stroke-width": 0.42 },
      svg,
    );
    el("rect", { x: -52.5, y: -34, width: 105, height: 68, fill: "#203043" }, marks);
    el("path", { d: "M0 -34V34" }, marks);
    el("circle", { r: 9.15 }, marks);
    el("circle", { r: 0.54, fill: "#c8cdd5" }, marks);
    for (const side of [-1, 1]) {
      const end = el("g", { transform: "scale(" + side + " 1)" }, marks);
      el(
        "path",
        {
          d: "M52.5 -20.16H36V20.16H52.5M52.5 -9.16H47V9.16H52.5M52.5 -3.66H54.5V3.66H52.5M36 -7.3A9.15 9.15 0 0 0 36 7.3",
        },
        end,
      );
      el("circle", { cx: 41.5, r: 0.5, fill: "#c8cdd5" }, end);
    }
    const cover = el("path", { stroke: "#fff", "stroke-width": 0.42, "fill-opacity": 0.55 }, svg);
    const lineAtGoal = el("path", { stroke: "#ffda60", "stroke-width": 0.8 }, svg);
    const dots = pairs((color) =>
      el("circle", { r: 1.58, fill: color, stroke: "#15171b", "stroke-width": 0.36 }, svg),
    );
    const ball = el("circle", { r: 2.9, fill: "none", stroke: BALL, "stroke-width": 1.1 }, svg);
    return { cover, lineAtGoal, dots, ball };
  }
  const radar = createPitch($("radar"));
  const inset = createPitch($("map"));

  function placePlayers(nodes, teams, render) {
    nodes.forEach((side, k) =>
      side.forEach((node, n) => {
        const p = teams[k][n];
        node.style.display = p ? "" : "none";
        if (p) render(node, p, k);
      }),
    );
  }
  function drawPitch(view, teams, outline, x, c) {
    const { cover, lineAtGoal, dots, ball } = view;
    ball.style.display = teams.ball ? "" : "none";
    if (teams.ball) {
      ball.setAttribute("cx", teams.ball[0]);
      ball.setAttribute("cy", -teams.ball[1]);
    }
    cover.style.display = lineAtGoal.style.display = outline ? "" : "none";
    if (outline) {
      cover.setAttribute("d", line(outline.map(([x, y]) => [x, -y])) + "Z");
      cover.setAttribute("fill", HEX[c]);
      lineAtGoal.setAttribute("d", "M" + x + " -34V34");
    }
    placePlayers(dots, teams, (e, [x, y]) => {
      e.setAttribute("cx", x);
      e.setAttribute("cy", -y);
    });
  }

  // Ring and arrow on the player with the ball. Nobody is marked while the ball is between players.
  function drawHolder(p) {
    holder.style.opacity = p ? 1 : 0;
    if (!p) return;
    const [u, v] = px(...p),
      metre = Math.max(Math.abs(px(p[0] + 1, p[1])[0] - u), 7),
      size = Math.max((1000 / sceneH()) * 9, metre * 0.7),
      tip = v - metre * 2.5 - size * 0.3;
    for (const [k, n] of Object.entries({ cx: u, cy: v, rx: metre * 1.25, ry: metre * 0.48 }))
      holderRing.setAttribute(k, n);
    holderArrow.setAttribute("d", `M${u} ${tip}l${-size} ${-size * 1.25}h${size * 2}Z`);
  }

  // Keep the video crop and its projected pitch coordinates in the same space.
  function follow(points, jump, ball) {
    const range = (axis) => {
      const coords = points.map((p) => p[axis]);
      return coords.length ? (Math.max(...coords) - Math.min(...coords)) / 1000 : 1;
    };
    const ratio = stage.clientWidth / stage.clientHeight;
    const target = clamp(
      Math.min(ratio / (range(0) + 0.14), 1 / (range(1) + 0.18)),
      1,
      stage.clientWidth < 640 ? 1.38 : 1.86,
    );
    const ease = jump || cam === null ? 1 : 1 - Math.exp(-Math.abs(V.currentTime - lastTime) * 1.7);
    zoom += (target - zoom) * ease;
    const H = sceneH(),
      W = H * C.aspect,
      w = stage.clientWidth,
      h = stage.clientHeight;
    const mid = (axis) => {
      const coords = points.map((p) => p[axis]);
      return ((Math.min(...coords) + Math.max(...coords)) * H) / 2000;
    };
    const x = points.length ? mid(0) : W / 2,
      y = points.length ? mid(1) : H / 2;
    const mx = Math.max(0, W - w),
      my = Math.max(0, H - h);
    const edge = Math.min(56, w * 0.12),
      bx = ball && (ball[0] * H) / 1000;
    const targetX = clamp(ball ? clamp(x - w / 2, bx - w + edge, bx - edge) : x - w / 2, 0, mx),
      targetY = clamp(y - h * 0.52, 0, my);
    const blend = jump || cam === null ? 1 : 1 - Math.exp(-Math.abs(V.currentTime - lastTime) * 2.6);
    cam = clamp(cam + (targetX - cam) * blend, 0, mx);
    camY = clamp(camY + (targetY - camY) * blend, 0, my);
    const scene = $("scene").style;
    scene.width = W + "px";
    scene.height = H + "px";
    scene.transform = "translate3d(" + -cam + "px," + -camY + "px,0)";
  }
  function drawDistance(metres, center) {
    const unit = 1000 / sceneH(),
      fs = Math.max(24, unit * 14);
    meterText.setAttribute("font-size", fs);
    meterText.textContent = Math.round(metres) + " m to goal";
    const width = meterText.getComputedTextLength() + fs * 0.9;
    const x = clamp(
      center[0],
      cam * unit + width / 2 + 10 * unit,
      (cam + stage.clientWidth - 10) * unit - width / 2,
    );
    const y = clamp(
      center[1] - fs * 0.75,
      camY * unit + fs * 1.35,
      (camY + stage.clientHeight) * unit - fs,
    );
    distanceLabel.setAttribute("transform", "translate(" + x + " " + y + ")");
    box.setAttribute("width", width);
    box.setAttribute("x", -width / 2);
    box.setAttribute("height", fs * 1.55);
    box.setAttribute("y", -fs * 1.12);
  }

  function draw(jump = false) {
    if (!C || !stage.clientHeight) return;
    const t = V.currentTime,
      s = clamp(t * C.rate, 0, C.n - 1),
      i = Math.floor(s),
      j = Math.min(i + 1, C.n - 1);
    const k = C.side[i],
      c = C.c[i],
      turn = C.turn[i],
      d = k ? 1 : -1;
    const mix = (a) => (C.side[j] === k ? a[i] + (a[j] - a[i]) * (s - i) : a[i]);
    const teams = players(t),
      defenders = teams[k],
      show = !turn && defenders.length > 5;
    const last = readings[i]?.behind ?? mix(C.last),
      x = d * (52.5 - last),
      outline = show ? hull(defenders) : null;
    const focus = (mode === "space" || defenders.length < 6 ? teams.flat() : defenders).map((p) =>
      px(...p),
    );
    if (mode === "behind") focus.push(px(52.5 * d, 6), px(52.5 * d, -6));
    const ball = ballSpot(s);
    if (ball) focus.push(px(...ball));
    follow(focus, jump || t < lastTime, ball && px(...ball));
    if (cycle && !pinned && view === "tactics" && !jump && !V.paused) {
      elapsed += Math.max(0, t - lastTime) / V.playbackRate;
      if (elapsed >= 8) selectMode(modes[(modes.indexOf(mode) + 1) % modes.length]);
    }
    lastTime = t;
    const m = readings[i];
    tabs.set(m);
    put(
      "txt",
      m
        ? LENS[mode].say(m, C.names[k], C.names[1 - k])
        : turn
          ? "Possession has changed. The next block appears once the defence settles."
          : "Too few defenders are visible for this measurement.",
    );
    let highlighted;
    if (view === "tactics" && mode !== "block" && m && show) {
      const unit = 1000 / sceneH();
      const projection = {
        px,
        u: unit,
        film: true,
        big: 7,
        view: [
          cam * unit,
          camY * unit,
          (cam + stage.clientWidth) * unit,
          (camY + stage.clientHeight) * unit,
        ],
      };
      const art = lensArt(mode, projection, defenders, teams[1 - k], d, m, null, [
        TEAM[k],
        TEAM[1 - k],
      ]);
      layer.innerHTML = art.s;
      highlighted = art.lit;
    } else if (layer.firstElementChild) layer.replaceChildren();

    shape.style.display = distanceLabel.style.display = view === "tactics" && show && mode === "block" ? "" : "none";

    if (show && mode === "block") {
      const path = outline.flatMap((p, n) =>
        along(p, outline[(n + 1) % outline.length], 8).slice(0, -1),
      );
      area.setAttribute("d", line(path) + "Z");
      area.setAttribute("fill", HEX[c]);
      const ys = defenders.map((p) => p[1]),
        lo = Math.min(...ys),
        hi = Math.max(...ys);

      back.setAttribute("d", line(along([x, lo], [x, hi], 24)));
      const near = defenders.reduce((a, b) => (Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a));
      const y = clamp(near[1], -20, 24);
      distanceLine.setAttribute("d", line(along([d * 52.5, y], [x, y])));
      drawDistance(last, px(d * (52.5 - last / 2), y));
    }
    placePlayers(rings, teams, (e, p, a) => {
      const [u, v] = px(...p),
        r = Math.max(Math.abs(px(p[0] + 1, p[1])[0] - u), 7);
      e.setAttribute("stroke", highlighted?.includes(p) ? "#ffda60" : TEAM[a]);
      e.setAttribute("cx", u);
      e.setAttribute("cy", v);
      e.setAttribute("rx", r);
      e.setAttribute("ry", r * 0.36);
      e.style.opacity = view === "positions" || (a === k && !turn) ? 1 : 0.48;
    });
    drawHolder(teams.ball);
    drawPitch(radar, teams, outline, x, c);
    if (C.cover) drawPitch(inset, teams, outline, x, c);
    const metres = (n) => (show ? Math.round(n) + " m" : "–");
    put("distance", metres(m?.behind));
    put("blueCount", String(teams[0].length));
    put("whiteCount", String(teams[1].length));
    put("team", turn ? "Possession change" : C.names[k] + " defending");
    put("block", turn ? "Turnover" : show ? WORD[c] : "Out of view");
    $("kit").firstElementChild.style.color = turn ? "#e6e8ec" : TEAM[k];
    $("kit").firstElementChild.style.visibility = turn ? "hidden" : "";
    put("elapsed", stamp(t));
    put("duration", stamp(Math.round(duration())));
    $("seek").value = (1000 * t) / duration();
    $("seek").setAttribute("aria-valuetext", stamp(t) + " of " + stamp(Math.round(duration())));
    C.chapters.forEach(([start, end], n) =>
      $("chap").children[n].firstElementChild.setAttribute("aria-current", i >= start && i <= end),
    );
  }

  function timeline() {
    const bar = $("bar"),
      chap = $("chap");
    bar.replaceChildren();
    chap.replaceChildren();
    const key = (i) => (C.turn[i] ? "turn" : C.c[i]);
    for (let start = 0; start < C.n; ) {
      let end = start + 1;
      while (end < C.n && key(end) === key(start)) end++;
      const segment = document.createElement("i");
      segment.style.width = (100 * (end - start)) / C.n + "%";
      segment.style.background = HEX[key(start)] || "#c8cdd5";
      bar.append(segment);
      start = end;
    }
    for (const [i, , team, block] of C.chapters) {
      const li = document.createElement("li"),
        btn = document.createElement("button");
      const swatch = document.createElement("i"),
        time = document.createElement("time");
      swatch.style.background = HEX[block];
      time.textContent = stamp(i / C.rate);
      btn.append(swatch, time, C.names[team] + " · " + WORD[block]);
      btn.onclick = () => {
        seekTo(i / C.rate + 0.01);
        play();
      };
      li.append(btn);
      chap.append(li);
    }
  }

  function sync() {
    const playing = !V.paused;
    $("play").classList.toggle("active", playing);
    $("play").setAttribute("aria-label", playing ? "Pause" : "Play");
    $("play").title = playing ? "Pause (Space)" : "Play (Space)";
    cancelAnimationFrame(raf);
    function frame() {
      draw();
      if (!V.paused) raf = requestAnimationFrame(frame);
    }
    frame();
  }
  function seekTo(t) {
    if (C) {
      V.currentTime = clamp(t, 0, duration());
      draw(true);
    }
  }
  function play() {
    if (C) V.play().catch(sync);
  }
  function toggle() {
    V.paused ? play() : V.pause();
  }
  function error(text) {
    $("error").hidden = false;
    put("error", text);
  }
  function openClip(id, autoplay) {
    V.pause();
    C = CLIP[id];
    put("clipname", C.title);
    document.querySelector(".key").style.display = C.has ? "" : "none";
    cam = null;
    $("error").hidden = true;
    V.poster = window.INLINE ? "" : "clips/" + id + ".jpg";
    V.src = window.INLINE?.[id] || "clips/" + id + ".mp4";
    V.loop = !cycle;
    V.playbackRate = Number($("speed").value);
    g.setAttribute("viewBox", "0 0 " + C.aspect * 1000 + " 1000");
    const map = $("map");
    map.style.display = C.cover ? "" : "none";
    if (C.cover) {
      ["left", "top", "width", "height"].forEach(
        (name, i) => (map.style[name] = 100 * C.cover[i] + "%"),
      );
      map.setAttribute("viewBox", "-60 -38 120 76");
    }
    readings = prepareReadings();
    elapsed = 0;
    timeline();
    put("q", C.quality || "This clip has not been checked against known positions.");
    for (const b of $("pick").children) b.setAttribute("aria-current", b.dataset.id === id);
    sync();
    if (autoplay) play();
  }
  function load(id, autoplay) {
    const token = ++requestId;
    if (window.CLIP?.[id]) return openClip(id, autoplay);
    const script = document.createElement("script");
    script.src = "clips/" + id + ".js";
    script.onload = () => {
      if (token === requestId) openClip(id, autoplay);
    };
    script.onerror = () => {
      if (token !== requestId) return;
      V.pause();
      error("Clip unavailable. Select a different clip or try again.");
    };
    document.head.append(script);
  }

  function updateScreen() {
    const active = !!document.fullscreenElement || player.classList.contains("expanded");
    const title = active ? "Exit full screen" : "Full screen";
    $("expand").classList.toggle("active", active);
    $("expand").setAttribute("aria-label", title);
    $("expand").title = title + " (F)";
    draw(true);
  }
  async function fullScreen() {
    if (document.fullscreenElement) return document.exitFullscreen();
    if (!player.classList.contains("expanded") && player.requestFullscreen) {
      try {
        await player.requestFullscreen();
        return;
      } catch {
        /* Inline mode on devices without element fullscreen. */
      }
    }
    player.classList.toggle("expanded");
    updateScreen();
  }
  $("expand").onclick = fullScreen;
  document.addEventListener("fullscreenchange", updateScreen);
  // Layer changes keep the same video frame, camera crop and pitch coordinates.
  const layers = ["film", "positions", "tactics"];
  function setView(next) {
    view = next;
    for (const id of layers) $(id).setAttribute("aria-pressed", id === view);
    const visible = view !== "film";
    $("overlay").setAttribute("aria-pressed", visible);
    $("overlay").title = visible ? "Hide overlay" : "Show tactical overlay";
    g.style.visibility = visible ? "visible" : "hidden";
    $("map").style.visibility = visible ? "visible" : "hidden";
  }
  for (const id of layers) $(id).onclick = () => {
    setView(id);
    if (C) draw();
  };
  $("overlay").onclick = () => $(view === "film" ? "tactics" : "film").onclick();
  V.onplay = V.onpause = sync;
  V.onended = () => {
    const next = CLIPS[CLIPS.findIndex((c) => c.id === C.id) + 1];
    if (cycle && next) load(next.id, true);
  };
  V.onseeked = () => draw(true);
  V.onloadedmetadata = () => {
    V.playbackRate = Number($("speed").value);
    draw(true);
  };
  V.onerror = () => error("Video unavailable. Check the clip file or select another clip.");
  $("speed").onchange = (e) => (V.playbackRate = Number(e.target.value));
  $("play").onclick = stage.onclick = toggle;
  $("seek").oninput = (e) => {
    if (C) seekTo((e.target.value / 1000) * duration());
  };
  $("how").onclick = () => {
    V.pause();
    $("dlg").showModal();
  };
  addEventListener("keydown", (e) => {
    if ($("dlg").open || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "Escape" && player.classList.contains("expanded")) return fullScreen();
    if (/INPUT|SELECT/.test(e.target.tagName)) return;
    if (e.code === "Space" && e.target.tagName !== "BUTTON") {
      e.preventDefault();
      toggle();
    }
    if (e.code === "KeyF" && !e.repeat) fullScreen();
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault();
      seekTo(V.currentTime + (e.key === "ArrowRight" ? 1 : -1));
    }
  });
  new ResizeObserver(() => draw(true)).observe(stage);
  document.fonts.ready.then(() => draw(true));
  if (CLIPS.length > 1) {
    $("more").hidden = false;
    for (const { id, title, label, crop } of CLIPS) {
      const btn = document.createElement("button"),
        preview = document.createElement("span"),
        caption = document.createElement("span");
      btn.dataset.id = id;
      preview.className = "th";
      preview.style.backgroundImage = "url(" + (window.THUMB?.[id] || "clips/" + id + ".jpg") + ")";
      preview.append($("play").firstElementChild.cloneNode(true));
      caption.textContent = label || title;
      btn.title = title;
      if (crop) {
        const [position, size] = crop.split(" / ");
        preview.style.backgroundPosition = position;
        preview.style.backgroundSize = size;
      }
      btn.append(preview, caption);
      btn.onclick = () => {
        load(id, true);
        player.scrollIntoView({ block: "nearest" });
      };
      $("pick").append(btn);
    }
  }
  load(CLIPS[0].id, !matchMedia("(prefers-reduced-motion: reduce)").matches);
})();
