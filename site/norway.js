"use strict";
const $ = i => document.getElementById(i), NS = "http://www.w3.org/2000/svg", HEX = ["#9fd3d8", "#3b93a0", "#0b4f5c", "#3b93a0", "#9fd3d8"], WORD = ["High block", "Mid block", "Low block", "In transition", "High press"], KIT = ["#ffde28", "#eb323e"], TEAM = ["Brazil", "Norway"], BACK = "#ffd23f";
const el = (n, a, p, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; p && p.append(e); return e; }, clamp = (x, a, b) => Math.max(a, Math.min(b, x)), F = $("f");
let G, id, t = 0, on = false, prev = 0, note = null, seen = new Set(), L = {};
for (let i = 0; i < 12; i++) el("rect", {x: -52.5 + i*8.75, y: -35.5, width: 8.75, height: 71, fill: i % 2 ? "#33723a" : "#2f6b35"}, F);
const W = {fill: "none", stroke: "#fff", "stroke-opacity": .75, "stroke-width": .22}; el("rect", {x: -52.5, y: -34, width: 105, height: 68, ...W}, F); el("path", {d: "M0-34V34", ...W}, F); el("circle", {r: 9.15, ...W}, F);
for (const s of [-1, 1]) { const x = (a, w) => s < 0 ? -a : a - w; el("rect", {x: x(52.5, 16.5), y: -20.16, width: 16.5, height: 40.32, ...W}, F); el("rect", {x: x(52.5, 5.5), y: -9.16, width: 5.5, height: 18.32, ...W}, F); el("rect", {x: s < 0 ? -54 : 52.5, y: -3.66, width: 1.5, height: 7.32, ...W}, F); el("path", {d: `M${s*36} -7.31A9.15 9.15 0 0 ${s < 0 ? 1 : 0} ${s*36} 7.31`, ...W}, F); }
for (const k of ["shape", "men", "ball", "note"]) L[k] = el("g", {id: k}, F);
const XY = p => `${p[0].toFixed(2)} ${(-p[1]).toFixed(2)}`, path = P => "M" + P.map(XY).join("L");
function hull(P) { P = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]); const c = (o, a, b) => (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0]), h = Q => { const r = []; for (const p of Q) { while (r.length > 1 && c(r.at(-2), r.at(-1), p) <= 0) r.pop(); r.push(p); } r.pop(); return r; }; return h(P).concat(h(P.reverse())); }
const S = {area: el("path", {"fill-opacity": .5, stroke: "#fff", "stroke-opacity": .8, "stroke-width": .22, "stroke-linejoin": "round"}, L.shape), back: el("path", {stroke: BACK, "stroke-width": .5, "stroke-linecap": "round"}, L.shape), dist: el("path", {stroke: BACK, "stroke-width": .35, "stroke-dasharray": ".3 1", "stroke-linecap": "round"}, L.shape), ball: el("circle", {r: .62, fill: "#fff", stroke: "#14232b", "stroke-width": .25}, L.ball)};
let BOX = [];                                               // labels already placed, so the next one can avoid them
function label(spots, s, bg, fg, p, size) {                 // tries each spot and keeps the one that covers least
  const g = el("g", {}, p), r = el("rect", {rx: .3, fill: bg}, g), e = el("text", {"text-anchor": "middle", "font-size": size, "font-weight": 600, fill: fg}, g, s), w = e.getComputedTextLength() + size*.7, h = size*1.32, v = G.view; let best = null;
  spots(w, h).forEach(([x, y], n) => { const X = clamp(x, v[0] + w/2 + .5, v[0] + v[2] - w/2 - .5), Y = clamp(y, v[1] + h/2 + .5, v[1] + v[3] - h/2 - .5), hit = BOX.reduce((c, b) => c + Math.max(0, Math.min(X + w/2, b[2]) - Math.max(X - w/2, b[0]))*Math.max(0, Math.min(Y + h/2, b[3]) - Math.max(Y - h/2, b[1]))*b[4], n*.15); if (!best || hit < best[0]) best = [hit, X, Y]; });
  const [, X, Y] = best; BOX.push([X - w/2, Y - h/2, X + w/2, Y + h/2, 3]); e.setAttribute("x", X); e.setAttribute("y", Y + size*.35); for (const [k, q] of [["x", X - w/2], ["y", Y - h/2], ["width", w], ["height", h]]) r.setAttribute(k, q);
}

function draw() {
  const s = clamp(t*G.rate, 0, G.n - 1), i = Math.min(s | 0, G.n - 1), w = s - i, j = Math.min(i + 1, G.n - 1), mix = a => a[i] == null ? null : a[j] == null ? a[i] : a[i] + (a[j] - a[i])*w, D = [];
  G.tracks.forEach((q, n) => { const k = i - q.i, N = q.p.length/2, e = q.e; if (k < 0 || k >= N) { e.style.display = "none"; return; } const m = Math.min(k + 1, N - 1), p = [0, 1].map(a => (q.p[2*k+a] + (q.p[2*m+a] - q.p[2*k+a])*w)/10); e.style.display = ""; e.style.opacity = Math.min(1, .3 + .35*Math.min(k + w, N - 1 - k - w + 1)); e.setAttribute("cx", p[0]); e.setAttribute("cy", -p[1]); if (q.t === G.def) D.push(p); });
  const c = G.c[i], last = mix(G.last), ok = D.length > 5 && last != null && c >= 0 && c < 4; L.shape.style.opacity = ok && !note ? 1 : 0;
  if (ok) { S.area.setAttribute("d", path(hull(D)) + "Z"); S.area.setAttribute("fill", HEX[c]); const x = G.g*(52.5 - last), ys = D.map(p => p[1]), near = D.reduce((a, b) => Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a), y = clamp(near[1], -16, 16); S.back.setAttribute("d", path([[x, Math.min(...ys)], [x, Math.max(...ys)]])); S.dist.setAttribute("d", path([[x, y], [G.g*52.5, y]])); }
  const b = G.ball[i], b2 = G.ball[j]; S.ball.style.display = b ? "" : "none"; if (b) { const q = b2 || b; S.ball.setAttribute("cx", (b[0] + (q[0] - b[0])*w)/10); S.ball.setAttribute("cy", -(b[1] + (q[1] - b[1])*w)/10); }
  const put = (k, v) => { if ($(k).textContent !== v) $(k).textContent = v; }, m = v => v == null || !ok ? "–" : Math.round(v) + " m"; put("team", TEAM[G.def] + " without the ball"); put("block", ok || c === 4 ? WORD[c] : "Too few in view"); $("plate").style.borderColor = ok || c === 4 ? HEX[c] : "#fff"; put("m1", m(last)); put("m2", m(mix(G.len))); put("m3", m(mix(G.wid)));
  if (!note) { const y = G.say.filter(q => q[0] <= t + .01).at(-1); put("sh", ""); put("sp", y ? y[1] : ""); } $("seek").value = 1000*t/((G.n - 1)/G.rate); $("play").textContent = on ? "Pause" : t >= (G.n - 1)/G.rate - .05 ? "Play again" : "Play";
}
function show(n) {
  note = n; on = false; t = n.t; L.note.innerHTML = ""; const g = L.note; draw();
  for (const z of n.zones) el("path", {d: path(z) + "Z", fill: HEX[2], "fill-opacity": .55, stroke: "#fff", "stroke-width": .25}, g);
  n.lines.forEach((q, k) => el("path", {d: path(q), fill: "none", stroke: [BACK, "#fff", "#9fd3d8"][k % 3], "stroke-width": .5, "stroke-linecap": "round", "stroke-linejoin": "round"}, g));
  for (const [a, b, bend, kind] of n.arrows) { const d = [b[0]-a[0], b[1]-a[1]], l = Math.hypot(...d), u = [d[0]/l, d[1]/l], m = [(a[0]+b[0])/2 - u[1]*bend*2, (a[1]+b[1])/2 + u[0]*bend*2], e = [b[0]-m[0], b[1]-m[1]], k = Math.hypot(...e), v = [e[0]/k, e[1]/k], c = kind === "ball" ? "#fff" : KIT[1], h = [b[0]-v[0]*1.8, b[1]-v[1]*1.8]; el("path", {d: `M${XY(a)}Q${XY(m)} ${XY(h)}`, fill: "none", stroke: c, "stroke-width": .6, "stroke-dasharray": kind === "ball" ? "1.4 .9" : "none"}, g); el("path", {d: path([b, [h[0]-v[1]*1, h[1]+v[0]*1], [h[0]+v[1]*1, h[1]-v[0]*1]]) + "Z", fill: c}, g); }
  for (const [a, b] of n.dist) el("path", {d: path([a, b]), stroke: BACK, "stroke-width": .4, "stroke-dasharray": "1 .6"}, g);
  const fs = Math.max(2, 14*G.view[2]/F.clientWidth); BOX = [...F.querySelectorAll("#men circle")].filter(e => e.style.display !== "none").map(e => { const x = +e.getAttribute("cx"), y = +e.getAttribute("cy"); return [x - 1.2, y - 1.2, x + 1.2, y + 1.2, 1.5]; }); for (const a of n.arrows) BOX.push([a[1][0] - 1.5, -a[1][1] - 1.5, a[1][0] + 1.5, -a[1][1] + 1.5, 2]);
  for (const [a, b, v] of n.dist) label(() => [.5, .36, .64, .25, .75].map(k => [a[0] + (b[0] - a[0])*k, -(a[1] + (b[1] - a[1])*k)]), v + " m", "#14232b", "#fff", g, fs*1.08);
  for (const q of n.tags) { const [x, y] = [q[0][0], -q[0][1]]; label((w, h) => [[x, y - h/2 - 1.5], [x, y + h/2 + 1.5], [x - w/2 - 1.6, y], [x + w/2 + 1.6, y], [x - w/2, y - h/2 - 1.5], [x + w/2, y - h/2 - 1.5], [x - w/2, y + h/2 + 1.5], [x + w/2, y + h/2 + 1.5]], q[1], KIT[q[2]], q[2] ? "#fff" : "#14232b", g, fs); }
  $("sh").textContent = n.h; $("sp").textContent = n.p; $("cont").hidden = false; draw();
}
function clear() { note = null; L.note.innerHTML = ""; $("cont").hidden = true; }
function play() { if (note) clear(); if (t >= (G.n - 1)/G.rate - .05) { t = 0; seen.clear(); } on = true; prev = performance.now(); draw(); }
function loop(now) { if (on) { const o = t; t = Math.min(t + Math.min(now - prev, 100)/1000, (G.n - 1)/G.rate); prev = now; const n = G.notes.find(q => q.t > o - .001 && q.t <= t && !seen.has(q)); if (n) { seen.add(n); show(n); } else { if (t >= (G.n - 1)/G.rate) on = false; draw(); } } requestAnimationFrame(loop); }
function view() { const small = innerWidth < 700, w = G.full ? 108 : small ? 68 : 92, h = G.full ? 71 : 60.5; G.view = [G.full || G.g < 0 ? -54 : 54 - w, -35.5, w, h]; F.setAttribute("viewBox", G.view.join(" ")); }   // zoom in on the half that is being defended
function open(k, go) {
  id = k; G = GAME[k]; view(); clear(); seen.clear(); t = 0; on = false; L.men.innerHTML = ""; for (const q of G.tracks) q.e = el("circle", {r: 1.15, fill: KIT[q.t], stroke: "#14232b", "stroke-width": .25}, L.men);
  const B = $("bar"); B.innerHTML = ""; for (let i = 0; i < G.n;) { let j = i; while (j < G.n && G.c[j] === G.c[i]) j++; const e = document.createElement("i"); e.style.width = 100*(j - i)/G.n + "%"; e.style.background = HEX[G.c[i]] || "transparent"; B.append(e); i = j; } for (const n of G.notes) { const e = document.createElement("b"); e.style.left = 100*n.t/((G.n - 1)/G.rate) + "%"; B.append(e); }
  document.querySelectorAll("#chap button").forEach(b => b.setAttribute("aria-current", b.dataset.k === k)); draw(); if (go) play();
}
Object.keys(GAME).sort().forEach(k => { const li = document.createElement("li"), b = document.createElement("button"); b.dataset.k = k; b.textContent = GAME[k].title; const s = document.createElement("small"); s.textContent = `${GAME[k].clock}, ${GAME[k].score}`; b.append(s); b.onclick = () => open(k, true); li.append(b); $("chap").append(li); });
$("play").onclick = () => { if (on) { on = false; draw(); } else play(); }; $("cont").onclick = play; $("seek").oninput = e => { clear(); on = false; t = e.target.value/1000*(G.n - 1)/G.rate; seen = new Set(G.notes.filter(n => n.t < t)); draw(); };
addEventListener("resize", () => { view(); note ? show(note) : draw(); });
addEventListener("keydown", e => { if (e.code === "Space" && !/BUTTON|INPUT/.test(document.activeElement.tagName)) { e.preventDefault(); $("play").click(); } });
const first = new URLSearchParams(location.search).get("s"); (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => { open(GAME[first] ? first : Object.keys(GAME).sort()[0]); requestAnimationFrame(loop); });
