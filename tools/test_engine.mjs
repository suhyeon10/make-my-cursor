// 모든 커서를 맥·윈도우 파일로 만들어 본다. 쓰기: node tools/test_engine.mjs <결과 폴더>
import { writeFileSync, mkdirSync } from "node:fs";
import * as E from "../docs/js/engine.js"; import { PACKS } from "../docs/js/packs.js"; import { packTheme } from "../docs/js/sprite.js";
const out = process.argv[2]; mkdirSync(out, { recursive: true });
for (const p of PACKS) {
  const t0 = performance.now(), t = packTheme(p), c = E.build(t), t1 = performance.now(), m = await E.macCursor(t.name, "mycursor-" + t.id, c), w = await E.winZip(t.name, "mycursor-" + t.id, c);
  writeFileSync(`${out}/${t.name}.cursor`, m); writeFileSync(`${out}/${p.id}.zip`, w);
  const odd = Object.entries(c).map(([s, v]) => [s, Math.round(E.motion(v.frames, v.ms))]).filter(([, v]) => v < 35 || v > 230);
  console.log(t.name, `만들기 ${Math.round(t1 - t0)}ms`, `맥 ${m.length >> 10}KB`, `윈도우 ${w.length >> 10}KB`, "움직임 튀는 칸", JSON.stringify(odd));
}
