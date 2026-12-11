const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  const errs = [];
  p.on("pageerror", (e) => errs.push(e.message));
  await p.goto("http://127.0.0.1:5173/?q=low#/lab"); await p.waitForTimeout(2500);
  await p.evaluate(() => localStorage.clear());
  await p.goto("http://127.0.0.1:5173/?q=low#/lab"); await p.waitForTimeout(8000);
  let k = 0;
  for (const a of (process.env.ANIMALS || "荷斯坦牛,牦牛,安科勒-瓦图西牛").split(",")) {
    await p.getByText("更换动物").click(); await p.waitForTimeout(400);
    await p.getByRole("option").filter({ hasText: a }).click(); await p.waitForTimeout(7000);
    for (const lv of ["短角", "中角", "巨角"]) {
      await p.getByRole("radio", { name: lv, exact: true }).click(); await p.waitForTimeout(9000);
      await p.screenshot({ path: `${process.env.OUT}/h${k++}.png`, clip: { x: 300, y: 120, width: 600, height: 520 }, timeout: 180000 });
    }
  }
  console.log(errs.join("\n"));
  console.log(JSON.stringify(await p.evaluate(() => window.__cow.map((c) => ({ v: c.verts, ms: c.ms, b: c.bases, t: c.tips }))), (kk, v) => (typeof v === "number" ? +v.toFixed(2) : v)));
  await b.close();
})();
