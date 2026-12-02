// Quick screenshot helper used while iterating on each directive.
// Usage: node tests/shot.mjs <outPrefix> [width] [jsToRunBeforeShot]
import { chromium } from "playwright";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const url = process.env.URL || "file://" + path.resolve(here, "../index.html");
const [out = "shot", width = "1440", js = ""] = process.argv.slice(2);
const w = +width;
const mobile = w < 600;

const browser = await chromium.launch();
const page = await browser.newPage({
  viewport: { width: w, height: mobile ? 844 : 900 },
  deviceScaleFactor: mobile ? 2 : 1,
  isMobile: mobile, hasTouch: mobile,
});
const errors = [];
page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
page.on("pageerror", e => errors.push(String(e)));
await page.goto(url);
await page.waitForTimeout(+(process.env.WAIT || 4500));
let result = null;
if (js) { result = await page.evaluate(js); await page.waitForTimeout(800); }
await page.screenshot({ path: `${out}-${w}.png` });
console.log(JSON.stringify({ shot: `${out}-${w}.png`, errors, result }));
await browser.close();
