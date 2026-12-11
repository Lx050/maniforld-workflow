// usage: node drag.cjs out.png '<steps json>'  — steps: {click:'text'} | {role:[r,name]} | {drag:dx} | {wait:ms} | {shot:name}
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  const logs = [];
  p.on("console", (m) => { if (m.type() === "error") logs.push(`[error] ${m.text().slice(0, 200)}`); });
  p.on("pageerror", (e) => logs.push(`[pageerror] ${e.message}`));
  for (const s of JSON.parse(process.argv[2])) {
    if (s.goto) await p.goto("http://127.0.0.1:5173/?q=low" + s.goto);
    if (s.eval) await p.evaluate(s.eval);
    if (s.role) await p.getByRole(s.role[0], { name: s.role[1], exact: true }).first().click({ timeout: 20000 }).catch((e) => logs.push("role fail " + s.role));
    if (s.click) await p.getByText(s.click).first().click({ timeout: 20000 }).catch(() => logs.push("click fail " + s.click));
    if (s.drag) { await p.mouse.move(640, 420); await p.mouse.down(); for (let i = 1; i <= 10; i++) await p.mouse.move(640 + (s.drag * i) / 10, 420); await p.mouse.up(); }
    if (s.wait) await p.waitForTimeout(s.wait);
    if (s.shot) await p.screenshot({ path: process.env.OUT + "/" + s.shot, timeout: 120000 });
  }
  console.log(logs.join("\n"));
  await b.close();
})();
