// Step 5 verification suite (headless Playwright).
//   node tests/verify.mjs            -> tests the local index.html
//   URL=https://... node tests/verify.mjs  -> tests the live site
// Checks:
//   1. Screenshots at 1440px and 390px (written to docs/screens/verify-*.png).
//   2. Zero console errors / page errors across every test, at both widths.
//   3. Every program in the dropdown highlights EXACTLY its funders from data/programs.csv
//      (expected sets are read from the CSV here, independently of the page's inlined JSON).
//   4. Reset returns every piece of state to the default.
//   5. Every Back button returns to the view it names (funder list -> funder -> program -> funder...).
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const url = process.env.URL || "file://" + path.join(root, "index.html");

// --- tiny RFC-4180 CSV parser (quoted fields, commas, newlines) ---
function parseCSV(text) {
  const rows = []; let row = [], f = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { f += '"'; i++; } else if (c === '"') q = false; else f += c; }
    else if (c === '"') q = true;
    else if (c === ",") { row.push(f); f = ""; }
    else if (c === "\n") { row.push(f); rows.push(row); row = []; f = ""; }
    else if (c !== "\r") f += c;
  }
  if (f || row.length) { row.push(f); rows.push(row); }
  const [h, ...rest] = rows;
  return rest.filter(r => r.length > 1).map(r => Object.fromEntries(h.map((k, i) => [k, r[i]])));
}
const programs = parseCSV(fs.readFileSync(path.join(root, "data/programs.csv"), "utf8"));
const expected = Object.fromEntries(programs.map(p => [p.program, p.funders.split(";").map(s => s.trim()).filter(Boolean).sort()]));

const results = [];
const check = (name, ok, detail = "") => { results.push({ name, ok, detail }); console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`); };

const browser = await chromium.launch();
for (const width of [1440, 390]) {
  const mobile = width < 600;
  const page = await browser.newPage({ viewport: { width, height: mobile ? 844 : 900 }, deviceScaleFactor: mobile ? 2 : 1, isMobile: mobile, hasTouch: mobile });
  const errors = [];
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", e => errors.push(String(e)));
  await page.goto(url, { waitUntil: "load" });
  await page.waitForTimeout(4500);
  const tag = `[${width}px]`;

  // 1. screenshots
  fs.mkdirSync(path.join(root, "docs/screens"), { recursive: true });
  await page.screenshot({ path: path.join(root, `docs/screens/verify-${width}.png`) });
  check(`${tag} screenshot`, true, `docs/screens/verify-${width}.png`);

  // 3. every program highlights exactly its funders
  const optCount = await page.$$eval("#prog option", os => os.filter(o => o.value).length);
  check(`${tag} dropdown lists every program`, optCount === programs.length, `${optCount} options vs ${programs.length} CSV rows`);
  const perProgram = await page.evaluate(() => {
    const sel = document.getElementById("prog"), out = {};
    for (const o of [...sel.options].filter(o => o.value)) {
      sel.value = o.value; sel.dispatchEvent(new Event("change"));
      const lit = [...document.querySelectorAll("g.node")].filter(g => !g.classList.contains("dim") && !g.classList.contains("out")).map(g => g.__data__.id).sort();
      const title = document.querySelector("#panel h2").textContent;
      out[title] = { lit, panelOpen: document.getElementById("panel").classList.contains("open") };
    }
    return out;
  });
  let progOK = 0;
  for (const [name, exp] of Object.entries(expected)) {
    const got = perProgram[name];
    const ok = !!got && got.panelOpen && JSON.stringify(got.lit) === JSON.stringify(exp);
    if (ok) progOK++;
    else check(`${tag} program "${name}" highlights exactly its funders`, false,
      got ? `missing: ${exp.filter(x => !got.lit.includes(x)).join("; ")} | extra: ${got.lit.filter(x => !exp.includes(x)).join("; ")}` : "card not opened");
  }
  check(`${tag} every program highlights exactly its CSV funders and opens its card`, progOK === programs.length, `${progOK}/${programs.length}`);

  // 4. Reset
  const reset = await page.evaluate(async () => {
    const q = s => document.querySelector(s), sleep = ms => new Promise(r => setTimeout(r, ms));
    const sel = q("#prog"); sel.value = sel.options[3].value; sel.dispatchEvent(new Event("change"));
    const lo = q("#lo"); lo.value = 2019; lo.dispatchEvent(new Event("input"));
    q("#btn-funders").click(); q("#panel li.link").click();
    q("#play").click(); await sleep(300);
    q("#reset").click(); await sleep(800);
    return {
      dim: document.querySelectorAll("g.node.dim").length, out: document.querySelectorAll("g.node.out").length,
      lit: document.querySelectorAll("g.node.lit").length, focus: document.querySelectorAll("g.node.focus").length,
      panel: q("#panel").classList.contains("open"), prog: sel.value, lo: q("#ylo").textContent, hi: q("#yhi").textContent,
      play: q("#play").textContent.trim(), big: q("#bigyear").classList.contains("show"),
      listOn: document.querySelectorAll(".counts button.on").length,
      k: +(document.querySelector("#svg > g").getAttribute("transform") || "scale(1)").match(/scale\(([\d.]+)/)?.[1],
    };
  });
  const resetOK = reset.dim === 0 && reset.out === 0 && reset.lit === 0 && reset.focus === 0 && !reset.panel && reset.prog === ""
    && reset.lo === "1999" && reset.hi === "2026" && reset.play === "▶ Play" && !reset.big && reset.listOn === 0;
  check(`${tag} Reset clears highlights, filters, panel, playback`, resetOK, JSON.stringify(reset));

  // 5. every Back button
  const back = await page.evaluate(() => {
    const q = s => document.querySelector(s), t = () => q("#panel h2")?.textContent;
    const fails = []; let n = 0;
    const backTo = (want, where) => { const b = q("#panel .back"); if (!b) { fails.push(`no back on ${where}`); return; }
      const label = b.textContent; b.click(); n++; if (t() !== want) fails.push(`${where}: back ("${label}") went to "${t()}" not "${want}"`); };
    // funder list -> each funder -> back; each funder -> each program -> back
    q("#btn-funders").click(); const listTitle = t();
    const fCount = document.querySelectorAll("#panel li.link").length;
    for (let i = 0; i < fCount; i++) {
      document.querySelectorAll("#panel li.link")[i].click(); const fName = t();
      const pCount = document.querySelectorAll("#panel li.link[data-program]").length;
      for (let j = 0; j < pCount; j++) {
        document.querySelectorAll("#panel li.link[data-program]")[j].click(); const pName = t();
        // one level deeper: program -> first non-DDF funder -> back to program
        const f2 = [...document.querySelectorAll("#panel li.link[data-funder]")].find(li => !li.innerText.includes("center"));
        if (f2) { f2.click(); backTo(pName, `${fName} > ${pName} > funder`); }
        backTo(fName, `${fName} > ${pName}`);
      }
      backTo(listTitle, fName);
    }
    // program list -> each program -> back
    q("#btn-programs").click(); const pl = t();
    const pc = document.querySelectorAll("#panel li.link").length;
    for (let i = 0; i < pc; i++) { document.querySelectorAll("#panel li.link")[i].click(); backTo(pl, `program list item ${i}`); }
    const rootHasBack = !!q("#panel .back");
    return { n, fails: fails.slice(0, 8), failCount: fails.length, rootHasBack, fCount, pc };
  });
  check(`${tag} every Back button returns to the view it names`, back.failCount === 0 && !back.rootHasBack,
    `${back.n} back clicks across ${back.fCount} funders and ${back.pc} programs; ${back.failCount} failures ${back.fails.join(" | ")}`);

  // extra: tap targets on phone
  if (mobile) {
    const minHit = await page.$$eval("g.node circle.hit", cs => Math.min(...cs.map(c => c.getBoundingClientRect().width / 2)));
    check(`${tag} every tap target >= 16px radius`, minHit >= 15.9, `min ${minHit.toFixed(1)}px`);
    const sw = await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth]);
    check(`${tag} no horizontal overflow`, sw[0] === sw[1], `${sw[0]} vs ${sw[1]}`);
  }

  // 2. console errors
  check(`${tag} zero console errors`, errors.length === 0, errors.join(" | "));
  await page.close();
}
await browser.close();
const failed = results.filter(r => !r.ok).length;
console.log(`\n${results.length - failed}/${results.length} checks passed`);
fs.writeFileSync(path.join(root, "tests/last-run.json"), JSON.stringify({ url, date: new Date().toISOString(), results }, null, 1));
process.exit(failed ? 1 : 0);
