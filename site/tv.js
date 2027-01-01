"use strict";
/* The same moments on the TV picture. Sits on top of match.js and changes nothing there.
   tv/<number>.mp4 are the clips, tv/cam.js is the camera for every frame (metres on the pitch to points in the picture). */
const FPS = 30, px3 = px, KEY = `<filter id="cut" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%"><feColorMatrix in="SourceGraphic" result="a" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 14 -14 0 0 -.1"/><feColorMatrix in="SourceGraphic" result="b" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 -7 9 0 -.35"/><feMerge><feMergeNode in="a"/><feMergeNode in="b"/></feMerge></filter>`;
const V = document.createElement("video"), CUT = document.createElement("canvas"), F2 = el("svg", {"aria-hidden": "true"}), stage = F.parentNode, K2 = CUT.getContext("2d");
let film = true, vt = 0, Hm = null, k3 = 1, shown = -1, moved = true, FIT = [1, 0, 0];
V.muted = V.playsInline = true; V.preload = "auto"; V.setAttribute("aria-hidden", "true"); V.id = "tv"; CUT.id = "cutout"; F2.id = "f2"; CUT.width = 1280; CUT.height = 720;
F.before(V); F.after(CUT, F2); el("defs", {}, F).innerHTML = KEY; F2.append(L.ball, L.note);

/* ---- the camera ---- */
const hAt = s => { const A = TV[id].h; return A[clamp(Math.floor(s*FPS + .01), 0, A.length - 1)]; };
function tvpx(x, y, z = 0) {
  const h = Hm, w = Math.max(h[6]*x + h[7]*y + h[8], .02), u = (h[0]*x + h[1]*y + h[2])/w, v = (h[3]*x + h[4]*y + h[5])/w, a = (h[0] - u*h[6])/w, b = (h[1] - u*h[7])/w, c = (h[3] - v*h[6])/w, d = (h[4] - v*h[7])/w, p = (a*a + b*b + c*c + d*d)/2, q = Math.sqrt(Math.max(p*p - (a*d - b*c)**2, 0)), k = Math.sqrt(p + q)*FIT[0]; k3 = Math.sqrt(Math.max(p - q, 0)/(p + q)) || .3;
  return [clamp(u*FIT[0] + FIT[1], -9e3, 9e3), clamp(v*FIT[0] + FIT[2], -9e3, 9e3) - z*k*Math.sqrt(1 - k3*k3), k];
}
px = (x, y, z) => film && Hm ? tvpx(x, y, z) : px3(x, y, z); S.px = px;

/* ---- what is different on a real picture ---- */
const old = {show, turf, pose, ball, size, open, draw, loop};
turf = () => { if (!film) old.turf(); };
pose = (f, p, run, hot, cold) => {
  old.pose(f, p, run, hot, cold); if (!film) return; const a = px(...p), r = a[2]*(run.ball ? 1.3 : hot ? 1.15 : .9);
  for (const [k, v] of [["rx", r.toFixed(1)], ["ry", (r*k3).toFixed(1)], ["fill-opacity", run.ball ? .45 : hot ? .5 : .12], ["stroke-width", run.ball ? 5.5 : hot ? 4.5 : 3]]) f.ring.setAttribute(k, v);
  f.foot.style.display = "none";
};
const tvBall = s => { const B = TV[id].ball, u = clamp(s*10, 0, B.length - 1), i = u | 0, j = Math.min(i + 1, B.length - 1), a = B[i], b = B[j] || a; return a ? [0, 1, 2].map(k => mixin(a[k], b[k], u - i)) : null; };
ball = (b, who) => {
  // white arrow above the player with the ball, or a ring around the ball when it is on its way
  if (!film) return old.ball(b, who); let s = "";
  for (let k = 0; k < 12; k++) { const a = t - k*.05; if (a <= .05) break; const m = tvBall(a), n = tvBall(a - .05); if (m && n) s += `<path d="M${q1(px(...m))}L${q1(px(...n))}" stroke="#fff" stroke-width="${(7 - k*.45).toFixed(1)}" stroke-opacity="${(.7*(1 - k/12)).toFixed(2)}" stroke-linecap="round"/>`; }
  const q = tvBall(t); let m = "";
  if (who) { const p = px(...who.at), h = Math.max(17, p[2]*.62), y = Math.max(p[1] - p[2]*2.15, h + 4); m = `<path d="M${p[0]} ${y}l${-h*.72} ${-h}h${h*1.44}Z" fill="#fff" stroke="${INK}" stroke-width="2" stroke-linejoin="round"/>`; }
  else if (q) { const g = px(q[0], q[1]), a = px(...q), r = Math.max(g[2]*.62, 11); s += `<ellipse cx="${g[0]}" cy="${g[1]}" rx="${r*1.25}" ry="${r*1.25*k3}" fill="#fff" fill-opacity=".3" stroke="#fff" stroke-width="3"/>`; if (q[2] > .8) m = `<circle cx="${a[0]}" cy="${a[1]}" r="${r*.8}" fill="none" stroke="#fff" stroke-width="3"/>`; }
  L.trail.innerHTML = s; L.ball.innerHTML = m;
};
show = n => { old.show(n); if (film) L.art.querySelectorAll('[stroke-dasharray="1 11"]').forEach(e => { const h = e.nextElementSibling; L.note.prepend(e, h); }); };      // keep the ball in the air in front of the advertising boards
size = () => { const k = film; film = false; old.size(); film = k; F2.setAttribute("viewBox", `0 0 ${W} ${H}`); const w = Math.min(W, H*16/9); FIT = [w, (W - w)/2, (H - w*9/16)/2]; if (k) { S.fig = 1; S.film = true; S.view = [0, 0, W, H]; shown = -1; } else { S.film = false; S.view = null; } };
open = (k, go) => { id = k; Hm = null; V.src = `tv/${k}.mp4`; vt = 0; shown = -1; old.open(k, false); Hm = hAt(0); draw(); if (go) play(); };
draw = dt => { if (film) Hm = hAt(vt); old.draw(dt); };
const cut = () => { if (!film || V.readyState < 2) return; K2.clearRect(0, 0, 1280, 720); const c = FIT[0], x = -FIT[1]/c, y = -FIT[2]/c; K2.drawImage(V, x*V.videoWidth, y*V.videoWidth, W/c*V.videoWidth, H/c*V.videoWidth, 0, 0, 1280, 720); };
if (V.requestVideoFrameCallback) { const f = (_, m) => { vt = m.mediaTime; V.requestVideoFrameCallback(f); }; V.requestVideoFrameCallback(f); } else for (const e of ["timeupdate", "seeked"]) V.addEventListener(e, () => vt = V.currentTime);

/* ---- the video is the clock; it stops at a note until the text is read, then plays on by itself ---- */
loop = ts => {
  if (!film) return old.loop(ts);
  const dt = Math.max(0, Math.min(ts - prev, 100))/1000, end = (G.n - 1)/G.rate; prev = ts; waiting(dt);
  if (!V.requestVideoFrameCallback) vt = V.currentTime; const speed = Number($("speed").value); if (V.playbackRate !== speed) V.playbackRate = speed;
  if (on && note) { hold -= dt; $("continue").style.setProperty("--done", 1 - Math.max(0, hold)/reading(note)); if (hold <= 0) play(); }
  const want = Math.min(t, (V.duration || 1e9) - .05), run = on && !note;
  if (run) {
    if (Math.abs(V.currentTime - t) > .3*Math.max(1, speed)) { if (!V.seeking) V.currentTime = want; }
    else if (!V.seeking) {
      if (V.paused) V.play().catch(() => on = false);
      const o = t; t = clamp(vt, o, end); const n = lens === "block" && G.notes.find(q => q.t > o - .001 && q.t <= t && !seen.has(q));
      if (n) { V.pause(); seen.add(n); hold = reading(n); show(n); } else if (t >= end - .04 || V.ended) { t = end; ended(); }
    }
  } else { if (!V.paused) V.pause(); if (Math.abs(V.currentTime - want) > .05 && !V.seeking) V.currentTime = want; }
  const f = Math.round(vt*FPS), fresh = f !== shown && !V.seeking && V.readyState > 1; if (fresh) { shown = f; cut(); if (note) show(note); }
  if (!note && !document.hidden && (run || fresh || wasPlaying)) draw(dt || .016); wasPlaying = on; requestAnimationFrame(loop);
};

/* ---- switch between the TV picture and the drawn pitch, and turn on the sound ---- */
const bar = document.createElement("div"), B = ["TV picture", "3D pitch"].map((s, i) => { const b = document.createElement("button"); b.textContent = s; b.onclick = () => view(!i); bar.append(b); return b; }), snd = document.createElement("button");
bar.className = "viewbar"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Choose picture"); player.before(bar);
const key = document.createElement("p"); key.className = "legend"; key.innerHTML = '<span><i style="--c:#ffdf2b"></i>Brazil</span><span><i style="--c:#f35259"></i>Norway</span><span><i class="shape"></i>Defending team</span><span><svg viewBox="0 0 16 13" aria-hidden="true"><path d="M8 11.5 1.5 1.5h13Z"/></svg>Has the ball</span>'; bar.append(key);
snd.id = "snd"; snd.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M4 9.5v5h3.5L12 19V5L7.5 9.5ZM16 9.5l5 5m0-5-5 5"/></svg><svg viewBox="0 0 24 24" aria-hidden="true" class="icon"><path d="M4 9.5v5h3.5L12 19V5L7.5 9.5ZM15.5 9a4.5 4.5 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/></svg>`;
const sound = () => { const s = V.muted ? "Turn the sound on" : "Turn the sound off"; snd.className = V.muted ? "" : "active"; snd.title = s; snd.setAttribute("aria-label", s); }; snd.onclick = () => { V.muted = !V.muted; sound(); }; sound(); $("expand").before(snd);
function view(f) {
  film = f; document.body.classList.toggle("film", f); B.forEach((b, i) => b.setAttribute("aria-pressed", !i === f)); if (!f) { V.pause(); Hm = null; } else { vt = t; Hm = hAt(t); shown = -1; }
  const n = note; size(); cam = null; L.art.innerHTML = L.trail.innerHTML = ""; if (n) show(n); else draw(); if (f && Math.abs(V.currentTime - t) > .05) V.currentTime = t;
}
document.body.classList.add("tv"); if (id) { view(true); open(id, !matchMedia("(prefers-reduced-motion: reduce)").matches); } else { document.body.classList.add("film"); B[0].setAttribute("aria-pressed", true); B[1].setAttribute("aria-pressed", false); }
