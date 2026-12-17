import * as E from "./engine.js";
import { PACKS } from "./packs.js";
import { packTheme, sprite } from "./sprite.js";
import { ADS } from "./config.js";
import * as Own from "./own.js";
import { DEMOS } from "./demos.js";

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], calm = matchMedia("(prefers-reduced-motion: reduce)");
const img = im => new ImageData(im.d, im.w, im.h), hex = c => "#" + c.map(v => Math.round(v).toString(16).padStart(2, "0")).join("");
const isWin = /Win/.test(navigator.platform || navigator.userAgent), isMac = /Mac/.test(navigator.platform) && navigator.maxTouchPoints < 2;
const frameAt = (c, t) => c.frames[calm.matches ? 0 : Math.floor(t / c.ms) % c.frames.length];
const pause = () => new Promise(r => setTimeout(r, 30));

// ── 지금 고른 커서 ─────────────────────────────
let now = null, mine = null, asked = null;                 // { theme, cells }
const YARD = ["arrow", "text", "link", "wait", "open_hand", "closed_hand", "forbidden", "resize_h", "zoom_in"], cache = new Map();
function ready(theme) { if (!cache.has(theme)) cache.set(theme, E.build(theme, YARD)); return cache.get(theme); }
function wear(theme) {
  asked = null; now = { theme, cells: ready(theme) };
  document.documentElement.style.setProperty("--pack", hex(theme.color)); $("#takeName").textContent = theme.name; $("#takeHint").textContent = isWin || isMac ? "" : "커서는 맥이나 윈도우 컴퓨터에 설치해요. 컴퓨터에서 이 페이지를 열어 받아 주세요.";
  $("#take .go").hidden = !!(theme.own || theme.demo); if (theme.demo) $("#takeHint").textContent = `${theme.origin} 캐릭터로 만든 보기용 팬 커서예요. 받으려면 보기용 표시가 없는 커서를 골라 주세요.`; if (theme.own) $("#takeHint").textContent = "내 컴퓨터에서 연 커서예요. 이 브라우저에서만 보여요.";
  $$("#packs button").forEach(b => { const on = b.dataset.id === theme.id; b.setAttribute("aria-checked", on); b.tabIndex = on || (theme.id === "mine" && b === b.parentNode.firstChild) ? 0 : -1; });
}

// ── 보기용 예시: 마당에서 써 볼 수만 있다 ──────────────────────
async function openDemo(theme) {
  if (cache.has(theme)) return theme; const i = new Image(); i.src = `examples/${theme.file}-try.webp`; await i.decode();
  const c = document.createElement("canvas"); c.width = i.naturalWidth; c.height = i.naturalHeight; const g = c.getContext("2d", { willReadFrequently: true }), cols = c.width / 112; g.drawImage(i, 0, 0);
  const all = Array.from({ length: cols * c.height / 112 }, (_, k) => ({ w: 112, h: 112, d: g.getImageData(k % cols * 112, Math.floor(k / cols) * 112, 112, 112).data }));
  const cells = Object.fromEntries(Object.entries(theme.map).map(([s, [at, ms, hot]]) => [s, { frames: at.map(k => all[k]), ms, hot }])); theme.color = E.mainColor(cells.arrow.frames[0]); cache.set(theme, cells); return theme;
}
async function tryDemo(theme) { asked = theme; try { await openDemo(theme); if (asked === theme) { wear(theme); history.replaceState(null, "", "#" + theme.id); } } catch (e) { console.error(e); $("#takeHint").textContent = "예시를 불러오지 못했어요. 잠시 뒤에 다시 눌러 주세요."; } }
const demos = DEMOS.map(d => ({ id: "demo-" + d.id, file: d.id, name: d.name, origin: d.origin, map: d.cells, demo: true }));
for (const t of demos) {
  const b = document.createElement("button"), i = new Image(112, 112), s = document.createElement("small"); i.src = `examples/${t.file}-still.webp`; i.alt = ""; s.textContent = "보기용";
  b.type = "button"; b.dataset.id = t.id; b.dataset.demo = ""; b.setAttribute("role", "radio"); b.append(i, t.name, s); b.onclick = () => tryDemo(t); $("#packs").append(b);
}

// ── 고르기 ──────────────────────────────────
const themes = Object.fromEntries(PACKS.map(p => [p.id, packTheme(p)]));
for (const p of PACKS) {
  const b = document.createElement("button"), c = document.createElement("canvas"), f = sprite(p.art.idle).frames[0]; c.width = c.height = 40; c.getContext("2d").putImageData(img(f), (40 - f.w) >> 1, 40 - f.h);
  b.type = "button"; b.dataset.id = p.id; b.setAttribute("role", "radio"); b.append(c, p.name); b.onclick = () => { wear(themes[p.id]); history.replaceState(null, "", "#" + p.id); }; $("#packs").append(b);
}
$("#packs").addEventListener("keydown", e => {
  const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return; e.preventDefault(); const l = $$("#packs button"), i = l.indexOf(document.activeElement); const n = l[(i + d + l.length) % l.length]; n.click(); n.focus();
});

// ── 내 컴퓨터의 커서 ─────────────────────────────
async function addOwn(file) {
  const opened = await Own.openTheme(file), id = "own-" + opened.name, cells = await Own.openCells(opened, YARD), f = cells.arrow.frames[0], theme = { id, name: opened.name, own: true, color: E.mainColor(f) };
  const same = demos.find(t => t.name === opened.name); if (same && await openDemo(same).then(t => { const d = cache.get(t).arrow.frames[0].d; return d.reduce((s, v, k) => s + Math.abs(v - f.d[k]), 0) / d.length < 4; }, () => false)) return same;   // 예시와 같은 커서는 한 번만 보여 준다
  cache.set(theme, cells); const old = $$("#packs button").find(b => b.dataset.id === id), b = old || document.createElement("button"), c = document.createElement("canvas"); c.width = c.height = 112; c.getContext("2d").putImageData(img(f), 0, 0);
  b.type = "button"; b.dataset.id = id; b.dataset.own = ""; b.tabIndex = -1; b.setAttribute("role", "radio"); b.setAttribute("aria-checked", "false"); b.replaceChildren(c, opened.name); b.onclick = () => { wear(theme); history.replaceState(null, "", location.pathname); };
  if (!old) $("#packs").insertBefore(b, $("#packs button:not([data-own])")); $("#ownClear").hidden = false; return theme;
}
$("#ownFile").onchange = async e => {
  const files = [...e.target.files], say = $("#ownMsg"), bad = []; let first = null, n = 0; say.textContent = "커서를 열고 있어요."; e.target.value = "";
  for (const f of files) try { const t = await addOwn(f); first ||= t; n++; await Own.keep(f).catch(() => {}); } catch (x) { console.error(x); bad.push(x.message); }
  if (first) wear(first); say.textContent = [n ? `${n}개를 열었어요. 이 브라우저에서만 보여요.` : "", ...bad].filter(Boolean).join(" ");
};
$("#ownClear").onclick = async () => {
  await Own.forget().catch(() => {}); if (now.theme.own) wear(themes.devil);
  $("#packs").replaceChildren(...$$("#packs button").filter(b => !("own" in b.dataset))); $("#ownClear").hidden = true; $("#ownMsg").textContent = "목록에서 치웠어요. 내 컴퓨터의 파일은 그대로 있어요.";
};
Own.kept().then(async l => { for (const f of l) await addOwn(f).catch(console.error); }).catch(() => {});

// ── 마당 ───────────────────────────────────
const yard = $("#yard"), follow = $("#follow"), fx = follow.getContext("2d"), sx = $("#sticker canvas").getContext("2d"); let slot = "arrow", held = null, at = [0, 0];
function place(x, y) { at = [x, y]; const h = now.cells[slot].hot; follow.style.transform = `translate(${x - h[0]}px, ${y - h[1]}px)`; }
function over(e) {
  const r = yard.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; if (!held) slot = e.target.closest?.("[data-slot]")?.dataset.slot || "arrow"; if (!now.cells[slot]) slot = "arrow";
  if (held) held.move(x, y); place(x, y);
}
yard.addEventListener("pointermove", over);
yard.addEventListener("pointerdown", e => {
  const r = yard.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, s = e.target.closest("#sticker"), g = e.target.closest("#grip");
  if (s) { const dx = x - s.offsetLeft, dy = y - s.offsetTop; slot = "closed_hand"; held = { move: (X, Y) => { s.style.left = Math.max(0, Math.min(r.width - s.offsetWidth, X - dx)) + "px"; s.style.top = Math.max(0, Math.min(r.height - s.offsetHeight, Y - dy)) + "px"; s.style.right = "auto"; } }; }
  else if (g) { const w = $("#pane").offsetWidth - x; slot = "resize_h"; held = { move: X => { $("#pane").style.width = Math.max(140, Math.min(380, X + w)) + "px"; } }; }
  if (held) { yard.setPointerCapture(e.pointerId); place(x, y); } else over(e);
});
const drop = () => { if (held) { held = null; slot = "arrow"; } }; yard.addEventListener("pointerup", drop); yard.addEventListener("pointercancel", drop);
let hops = 0; $("#hop").onclick = e => { e.currentTarget.textContent = ["잘했어요", "한 번 더", "또 눌렀네요"][hops++ % 3]; };
const cellViews = [];
function tick(t) {
  if (now) {
    fx.putImageData(img(frameAt(now.cells[slot], t)), 0, 0);
    const a = now.cells.closed_hand || now.cells.arrow; sx.putImageData(img(frameAt(a, t)), 0, 0);
  }
  for (const [c, v] of cellViews) c.putImageData(img(frameAt(v, t)), 0, 0);
  requestAnimationFrame(tick);
}

// ── 받기 ───────────────────────────────────
function save(b, name, type) { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([b], { type })); a.download = name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); }
async function hash(s) { let h = 2166136261; for (const c of s) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
$$("[data-get]").forEach(b => {
  const win = b.dataset.get === "win"; if (win ? isMac : isWin) b.classList.add("other");
  b.onclick = async () => {
    const own = "mine" in b.dataset, cur = own ? mine : now, say = own ? $("#msg") : $("#takeHint"); if (!cur) return;
    const all = $$("[data-get]"); all.forEach(x => x.disabled = true); say.className = own ? "msg" : "hint"; say.textContent = "커서를 만들고 있어요.";
    try {
      await pause(); const t = cur.theme, name = t.name.replace(/[/\\:*?"<>|]/g, " ").trim() || "내 커서", id = "mycursor-" + (t.id === "mine" ? await hash(name + Date.now()) : t.id), cells = E.build(t);
      if (win) save(await E.winZip(name, id, cells), name + "-윈도우.zip", "application/zip"); else save(await E.macCursor(name, id, cells), name + ".cursor", "application/octet-stream");
      say.innerHTML = `받았어요. 이제 <a href="#${win ? "win" : "mac"}">${win ? "윈도우" : "맥"}에 설치하는 방법</a>을 보세요.`;
    } catch (e) { console.error(e); say.textContent = "파일을 만들지 못했어요. 브라우저를 최신으로 올린 뒤 다시 해 보세요."; }
    all.forEach(x => x.disabled = false);
  };
});

// ── 내 그림 ──────────────────────────────────
const part = { hero: null, text: null, link: null };
function draw(src, w, h) { const k = Math.min(1, 420 / Math.max(w, h)), c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); const x = c.getContext("2d", { willReadFrequently: true }); x.imageSmoothingQuality = "high"; x.drawImage(src, 0, 0, c.width, c.height); const d = x.getImageData(0, 0, c.width, c.height); return { w: c.width, h: c.height, d: d.data }; }
async function read(file) {
  if (!file.type.startsWith("image/")) throw new Error("그림 파일을 골라 주세요. PNG, JPG, GIF, WebP를 쓸 수 있어요.");
  if (file.size > 30e6) throw new Error("그림이 너무 커요. 30MB보다 작은 그림을 골라 주세요.");
  let fr = [], ms = 180;
  if (/gif|webp|apng|png/.test(file.type) && "ImageDecoder" in window) try {
    const dec = new ImageDecoder({ data: await file.arrayBuffer(), type: file.type }); await dec.tracks.ready; const n = dec.tracks.selectedTrack.frameCount, m = Math.min(12, n); let total = 0;
    if (n > 1) { for (let i = 0; i < m; i++) { const { image } = await dec.decode({ frameIndex: Math.floor(i * n / m) }); fr.push(draw(image, image.displayWidth, image.displayHeight)); total += (image.duration || 100000) / 1000; image.close(); } ms = Math.max(70, total / m * n / m); }
  } catch { fr = []; }
  if (!fr.length) { let b; try { b = await createImageBitmap(file); } catch { throw new Error("이 그림은 열 수 없어요. PNG나 JPG로 바꿔서 다시 올려 주세요."); } fr = [draw(b, b.width, b.height)]; b.close(); }
  const c = E.cutout(fr); return { frames: E.trim(c.frames), ms, ok: c.ok };
}
function emoji(s) {
  const ch = [...new Intl.Segmenter("ko", { granularity: "grapheme" }).segment(s.trim())][0]?.segment; if (!ch) return null;
  const c = document.createElement("canvas"); c.width = c.height = 220; const x = c.getContext("2d", { willReadFrequently: true }); x.font = '160px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif'; x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = getComputedStyle(document.documentElement).getPropertyValue("--pack"); x.fillText(ch, 110, 118);
  const d = x.getImageData(0, 0, 220, 220); try { return { frames: E.trim([{ w: 220, h: 220, d: d.data }]), ms: 180 }; } catch { return null; }
}
const show = [["arrow", "평소"], ["text", "글자"], ["link", "링크"], ["wait", "기다림"], ["busy", "바쁨"], ["forbidden", "안 됨"], ["copy", "복사"], ["resize_h", "좌우 조절"], ["resize_v", "위아래 조절"], ["zoom_in", "확대"], ["move", "이동"], ["help", "물음표"]];
let turn = 0;
async function remake(auto) {
  if (!part.hero) return; const me = ++turn, msg = $("#msg"); msg.className = "msg"; msg.textContent = "도트로 찍고 있어요."; await pause(); if (me !== turn) return;
  try {
    const dot = $("[name=dot]:checked").value; if (auto) $("#tint").value = hex(E.mainColor(part.hero.frames[0]));
    const art = { hero: { ...part.hero, dot } }; const a = part.text || emoji($("#p1").value), b = part.link || emoji($("#p2").value);
    if (a) art.text = { ...a, dot, move: "sway", size: 78 }; if (b) art.link = { ...b, dot, move: "sparkle", size: 78 };
    const t = { id: "mine", name: $("#name").value.trim() || "내 커서", color: [1, 3, 5].map(i => parseInt($("#tint").value.slice(i, i + 2), 16)), art, slots: { arrow: "hero", wait: "hero", busy: "hero", forbidden: "hero", copy: "hero", alias: "hero", cross: "hero", open_hand: "hero", closed_hand: "hero", resize_h: "hero", resize_v: "hero", resize_d1: "hero", resize_d2: "hero", zoom_in: "hero", zoom_out: "hero", move: "hero", help: "hero", ...(a ? { text: "text", text_v: "text", poof: "text" } : {}), ...(b ? { link: "link", camera: "link", plus: "link" } : {}) } };
    const cells = E.build(t, show.map(s => s[0])); if (me !== turn) return; mine = { theme: t, cells }; cellViews.length = 0; $("#cells").textContent = "";
    for (const [s, n] of show) { const li = document.createElement("li"), c = document.createElement("canvas"); c.width = c.height = 112; li.append(c, n); $("#cells").append(li); cellViews.push([c.getContext("2d"), cells[s]]); }
    const h = $(".drop.hero canvas"), f = cells.arrow.art[0], x = h.getContext("2d"); x.clearRect(0, 0, 160, 160); h.width = h.height = 112; h.getContext("2d").putImageData(img(f), (112 - f.w) >> 1, (112 - f.h) >> 1); h.hidden = false; $(".drop.hero b").textContent = "다른 그림으로 바꾸기";
    $("#result").hidden = false; if (now.theme.id === "mine") wear(t);
    msg.textContent = part.hero.ok ? "다 됐어요. 마음에 들면 받아 가세요." : "배경이 복잡해서 지우지 못했어요. 배경이 투명하거나 단색인 그림이면 더 예뻐요.";
  } catch (e) { console.error(e); msg.className = "msg bad"; msg.textContent = e.message; }
}
async function take(name, file) {
  if (!file) return; const msg = $("#msg"); msg.className = "msg"; msg.textContent = "그림을 읽고 있어요.";
  try { part[name] = await read(file); if (name !== "hero") { $(`[data-part=${name}]`).lastChild.textContent = "올린 그림 쓰는 중, 바꾸기"; if (!part.hero) { msg.textContent = "소품을 넣었어요. 이제 주인공 그림을 골라 주세요."; return; } } await remake(name === "hero"); }
  catch (e) { msg.className = "msg bad"; msg.textContent = e.message; }
}
$$("[data-part]").forEach(l => {
  const i = l.querySelector("input"); i.onchange = () => { take(l.dataset.part, i.files[0]); i.value = ""; };
  l.addEventListener("dragover", e => { e.preventDefault(); l.classList.add("over"); }); l.addEventListener("dragleave", () => l.classList.remove("over"));
  l.addEventListener("drop", e => { e.preventDefault(); l.classList.remove("over"); take(l.dataset.part, e.dataTransfer.files[0]); });
});
let wait; const later = () => { clearTimeout(wait); wait = setTimeout(remake, 350); };
for (const [s, k] of [["#p1", "text"], ["#p2", "link"]]) $(s).addEventListener("input", () => { if (part[k]) { part[k] = null; $(`[data-part=${k}]`).lastChild.textContent = "그림으로 바꾸기"; } later(); });
$("#name").addEventListener("input", later); $("#tint").addEventListener("input", later); $$("[name=dot]").forEach(r => r.addEventListener("change", () => remake()));
$("#tryMine").onclick = () => { if (mine) { wear(mine.theme); yard.scrollIntoView({ block: "center" }); } };

// ── 광고: 번호를 넣기 전에는 아무것도 부르지 않는다 ────────────────
if (/^ca-pub-\d+$/.test(ADS.client)) {
  const s = document.createElement("script"); s.async = true; s.crossOrigin = "anonymous"; s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + ADS.client; document.head.append(s);
  for (const el of $$("[data-ad]")) { const n = ADS.slots[el.dataset.ad]; if (!n) continue; el.hidden = false; el.innerHTML = `<ins class="adsbygoogle" style="display:block" data-ad-client="${ADS.client}" data-ad-slot="${n}" data-ad-format="auto" data-full-width-responsive="true"></ins>`; (window.adsbygoogle = window.adsbygoogle || []).push({}); }
}

const asks = demos.find(t => t.id === location.hash.slice(1)); wear(themes[location.hash.slice(1)] || themes.devil); if (asks) tryDemo(asks); place(Math.min(yard.clientWidth * .24, 250), 150); requestAnimationFrame(tick);
