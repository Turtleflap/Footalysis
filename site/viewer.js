"use strict";
/* Real video with the measurements drawn on the grass. Measuring and explanations come from read.js. */
const V = $("v"), TEAM = ["#3f86ff", "#ffffff"], KEYS = ["block", "behind", "length", "width", "gap", "space"], still = matchMedia("(prefers-reduced-motion: reduce)").matches;
let C, cam = null, camY = 0, jump = true, dragging = false, lens = "block", rows = [], said = 0, tour = !still, since = 0, L = {};
let zoom = 1.3; const sceneH = () => $("stage").clientHeight*zoom;
const px = (x, y) => {                                       // pitch metres -> position in the picture, by looking up a grid of projected points
  const G = C.grid, a = clamp((x + 55)/2.5, 0, G.length - 1.001), b = clamp((y + 37.5)/2.5, 0, G[0].length - 1.001), i = a | 0, j = b | 0, u = a - i, v = b - j, f = k => (1-u)*(1-v)*G[i][j][k] + u*(1-v)*G[i+1][j][k] + (1-u)*v*G[i][j+1][k] + u*v*G[i+1][j+1][k];
  return [f(0)*C.aspect*1000, f(1)*1000];
};
const S = {px, u: 1, big: 7, film: true}, P = Pen(S), mix = (a, b, w) => a + (b - a)*w;
function players(s) { const i = s | 0, w = s - i, o = [[], []]; for (const q of C.tracks) { const k = i - q.i, n = q.p.length/2; if (k < 0 || k >= n) continue; const m = Math.min(k + 1, n - 1); o[q.t].push([mix(q.p[2*k], q.p[2*m], w), mix(q.p[2*k+1], q.p[2*m+1], w)]); } return o; }

function draw() {
  const s = clamp(V.currentTime*C.rate, 0, C.n - 1), i = s | 0, k = C.side[i], g = k ? 1 : -1, T = players(s), D = T[k], A = T[1 - k], m = rows[i], H = sceneH(); S.u = 1000/H;
  let art = {s: "", lit: null}; if (m && D.length > 5) art = lensArt(lens, S, D, A, g, m, null, [TEAM[k], TEAM[1 - k]]); let r = "";
  for (const p of A) r += P.ring(p, TEAM[1 - k], .8, 0).replace("/>", ` opacity="${lens === "space" ? .9 : .5}"/>`); for (const p of D) { const hot = art.lit && art.lit.includes(p); r += P.ring(p, hot ? YEL : TEAM[k], hot ? 1.25 : .95, hot ? .5 : .2); }
  L.art.innerHTML = art.s; L.men.innerHTML = r;
  const at = D.concat(A).map(p => px(...p)); if (lens === "behind" && m) at.push(px(g*52.5, -6), px(g*52.5, 6)); if (at.length) follow(at);
  words(i, k, m);
}
function words(i, k, m) {
  if (!dragging) $("seek").value = 1000*V.currentTime/(V.duration || C.n/C.rate); if (performance.now() - said < 350) return; said = performance.now();
  const d = C.names[k], a = C.names[1 - k], who = C.turn[i] ? "Ball lost" : `${d} defending`; if ($("who").textContent !== who) { $("who").innerHTML = `<i style="background:${TEAM[k]}"></i>`; $("who").append(who); }
  tabs.set(m); put($("val"), m ? LENS[lens].val(m) : "–"); put($("lab"), lens === "block" ? `${d} without the ball` : LENS[lens].name); put($("txt"), m ? LENS[lens].say(m, d, a) : "The ball has just changed teams, so there is no settled defence to measure.");
}
function follow(at) {                                        // keep every player in the frame, as large as possible, and move gently
  const st = $("stage"), h = st.clientHeight, w = st.clientWidth, X = at.map(p => p[0]*h/1000), Y = at.map(p => p[1]*h/1000), x0 = Math.min(...X) - 30, x1 = Math.max(...X) + 30, y0 = Math.min(...Y) - h*.12, y1 = Math.max(...Y) + h*.05, small = w < 700;
  const z = clamp(Math.min(w/(x1 - x0), h/(y1 - y0)), 1, small ? 1.35 : 1.9), W = h*C.aspect; if (cam === null || jump) zoom = z; zoom += (z - zoom)*.02; const mx = Math.max(W*zoom - w, 0), my = h*(zoom - 1), wx = clamp((x0 + x1)/2*zoom - w/2, 0, mx), wy = clamp((y0 + y1)/2*zoom - h/2, 0, my), e = $("scene");
  if (cam === null || jump) { cam = wx; camY = wy; } cam = clamp(cam + (wx - cam)*.035, 0, mx); camY = clamp(camY + (wy - camY)*.035, 0, my); jump = false; e.style.width = W + "px"; e.style.transform = `translate3d(${-cam}px,${-camY}px,0) scale(${zoom})`; const k = 1000/(h*zoom); S.view = [cam*k, camY*k, (cam + w)*k, (camY + h)*k];
}
function loop(ts) { if (C) { if (tour && !V.paused && !document.hidden) { if (!since) since = ts; if (ts - since > 8000) { since = ts; choose(KEYS[(KEYS.indexOf(lens) + 1) % KEYS.length]); } } else since = 0; draw(); } requestAnimationFrame(loop); }
const go = t => { V.currentTime = t; jump = true; said = 0; }, choose = k => { lens = k; tabs.select(k); said = 0; }, tabs = Tabs(KEYS, k => { tour = false; choose(k); });
function toggle() { V.paused ? V.play() : V.pause(); }

function open(id, play) {
  C = CLIP[id]; V.src = `clips/${id}.mp4`; V.poster = `clips/${id}.jpg`; V.loop = true; cam = null; const g = $("g"); g.innerHTML = ""; g.setAttribute("viewBox", `0 0 ${C.aspect*1000} 1000`); L = {art: el("g", {}, g), men: el("g", {}, g)};
  rows = Array.from({length: C.n}, (_, i) => { const k = C.side[i], T = players(i), m = C.turn[i] ? null : measure(T[k], T[1 - k], k ? 1 : -1, null); if (m) { m.side = k; m.c = C.c[i]; } return m; }); rows = smooth(rows, 3);
  $("bar").innerHTML = ""; $("q").textContent = C.quality || "This clip has not been checked against known positions."; $("cr").innerHTML = `Video: <a href="https://github.com/AtomScott/SoccerTrack-v2">SoccerTrack v2</a> by Scott and others, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, cropped, graphics added. Network trained on <a href="https://github.com/SkillCorner/opendata">SkillCorner Open Data</a>, MIT. Built by Henrik Træland, engineering and ICT student at NTNU.`;
  document.querySelectorAll("#moments button").forEach(b => b.setAttribute("aria-pressed", b.dataset.id === id)); jump = true; said = 0; sync(); if (play) V.play().catch(() => {});
}
function load(id, play) { if (window.CLIP && CLIP[id]) return open(id, play); const s = document.createElement("script"); s.src = `clips/${id}.js`; s.onload = () => open(id, play); s.onerror = () => { put($("val"), "Clip missing"); put($("txt"), "Reload the page to try again."); }; document.head.append(s); }
function sync() { $("play").className = V.paused ? "" : "on"; $("play").setAttribute("aria-label", V.paused ? "Play" : "Pause"); } V.onplay = V.onpause = V.onemptied = sync;
$("play").onclick = $("scene").onclick = toggle; $("seek").oninput = e => { dragging = true; go(e.target.value/1000*(V.duration || C.n/C.rate)); }; $("seek").onchange = () => dragging = false;
$("how").onclick = () => { V.pause(); $("dlg").showModal(); }; addEventListener("resize", () => jump = true); addEventListener("keydown", e => { if (e.code === "Space" && !/BUTTON|INPUT|A/.test(document.activeElement.tagName)) { e.preventDefault(); toggle(); } });
CLIPS.forEach(c => { const b = document.createElement("button"); b.dataset.id = c.id; b.textContent = c.title; b.onclick = () => load(c.id, true); $("moments").append(b); });
choose("block"); load(CLIPS[0].id, !still); requestAnimationFrame(loop);
