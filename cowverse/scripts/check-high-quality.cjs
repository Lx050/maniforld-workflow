const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1280, height: 800 } });
  const errs = [];
  p.on("pageerror", (e) => errs.push("[pageerror] " + e.message));
  p.on("console", (m) => (m.type() === "error" || m.type() === "warning") && errs.push(`[${m.type()}] ` + m.text().slice(0, 300)));
  await p.goto("http://127.0.0.1:5173/?q=high#/lab"); await p.evaluate(() => localStorage.clear());
  await p.goto("http://127.0.0.1:5173/?q=high#/lab"); await p.waitForTimeout(25000);
  await p.screenshot({ path: process.env.OUT + "/hq1.png", timeout: 300000 });
  await p.getByRole("radio", { name: "浓密长毛", exact: true }).click({ timeout: 120000 });
  await p.waitForTimeout(25000);
  await p.screenshot({ path: process.env.OUT + "/hq2.png", timeout: 300000 });
  console.log(errs.join("\n") || "no errors");
  await b.close();
})();
