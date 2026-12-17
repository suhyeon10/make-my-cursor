// 마당에서 쓰는 칸과 맥 커서 이름을 알려 준다
import { SLOTS } from "../docs/js/engine.js";
const yard = ["arrow", "text", "link", "wait", "open_hand", "closed_hand", "forbidden", "resize_h", "zoom_in"];
console.log(JSON.stringify(Object.fromEntries(yard.map(s => [s, SLOTS[s][1]]))));
