import { blank } from "./engine.js";
// packs.js의 글자 그림을 점 배열로
export function sprite(s) {
  const pal = { ".": [0, 0, 0, 0] }; for (const k in s.pal) pal[k] = [...[0, 2, 4].map(i => parseInt(s.pal[k].slice(i, i + 2), 16)), 255];
  return { dot: "pixel", move: s.move, ms: s.ms, size: 84, scale: s.k, frames: s.px.map(t => { const f = blank(s.w, s.h); for (let i = 0; i < t.length; i++) f.d.set(pal[t[i]], i * 4); return f; }) };
}
export const rgb = h => [0, 2, 4].map(i => parseInt(h.replace("#", "").slice(i, i + 2), 16));
const PLAN = { arrow: "idle", text: "text", link: "link", wait: "sleep", busy: "walk", open_hand: "walk", closed_hand: "happy", forbidden: "sad", copy: "happy", alias: "walk", cross: "idle", resize_h: "walk", resize_v: "happy", resize_d1: "idle", resize_d2: "walk", zoom_in: "idle", zoom_out: "sleep", move: "happy", help: "sad", camera: "link", plus: "link", poof: "text", text_v: "text" };
export const packTheme = p => ({ id: p.id, name: p.name, color: rgb(p.color), slots: PLAN, art: Object.fromEntries(Object.entries(p.art).map(([k, v]) => [k, sprite(v)])) });
