// 내 컴퓨터에 있는 .cursor 파일을 읽는다. 파일은 이 브라우저 밖으로 나가지 않는다.
import { SLOTS } from "./engine.js";

const dict = el => {
  const out = {}, kids = [...el.children];
  for (let i = 0; i + 1 < kids.length; i += 2) out[kids[i].textContent] = kids[i + 1];
  return out;
};

export async function openTheme(file) {
  const doc = new DOMParser().parseFromString(await file.text(), "application/xml"), root = doc.querySelector("plist > dict"), top = root ? dict(root) : {};
  if (!top.Cursors || doc.querySelector("parsererror")) throw new Error(`${file.name} 파일은 열 수 없어요. 맥용 .cursor 파일을 골라 주세요.`);
  return { name: top.ThemeName?.textContent || file.name.replace(/\.cursor$/i, ""), cursors: dict(top.Cursors) };
}

async function openCell(el) {
  const d = dict(el), num = k => Number(d[k]?.textContent) || 0, n = num("FrameCount") || 1, reps = [...d.Representations.children], rep = reps[Math.min(1, reps.length - 1)];
  const bytes = Uint8Array.from(atob(rep.textContent.replace(/\s/g, "")), c => c.charCodeAt(0)), strip = await createImageBitmap(new Blob([bytes]));
  const c = document.createElement("canvas"), g = c.getContext("2d", { willReadFrequently: true }), h = strip.height / n, frames = []; c.width = c.height = 112;
  for (let i = 0; i < n; i++) {
    g.clearRect(0, 0, 112, 112); g.drawImage(strip, 0, i * h, strip.width, h, 0, 0, num("PointsWide") * 2, num("PointsHigh") * 2);
    frames.push({ w: 112, h: 112, d: g.getImageData(0, 0, 112, 112).data });
  }
  strip.close();
  return { frames, ms: Math.max(16, num("FrameDuration") * 1000 || 100), hot: [num("HotSpotX"), num("HotSpotY")] };
}

export async function openCells(theme, slots) {
  const out = {};
  for (const s of slots) { const key = SLOTS[s][1].find(k => theme.cursors[k]); if (key) out[s] = await openCell(theme.cursors[key]); }
  if (!out.arrow) throw new Error(`${theme.name}에는 평소 커서가 없어서 보여 줄 수 없어요.`);
  return out;
}

// 다음에 와도 보이게 이 브라우저의 저장 공간에만 둔다
const store = (mode, work) => new Promise((ok, no) => {
  const r = indexedDB.open("cursor-shop", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("own"); r.onerror = () => no(r.error);
  r.onsuccess = () => { const t = r.result.transaction("own", mode), q = work(t.objectStore("own")); t.oncomplete = () => { r.result.close(); ok(q.result); }; t.onerror = () => no(t.error); };
});
export const keep = file => store("readwrite", s => s.put(file, file.name.normalize("NFC")));
export const kept = () => store("readonly", s => s.getAll());
export const forget = () => store("readwrite", s => s.clear());
