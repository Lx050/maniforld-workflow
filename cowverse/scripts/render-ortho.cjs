const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 1500, height: 500 } });
  for (const m of process.argv.slice(2)) {
    await p.goto(`http://127.0.0.1:8765/ortho.html?m=${m}`);
    await p.waitForFunction(() => document.title === "done", null, { timeout: 120000 });
    await p.screenshot({ path: `ortho_${m.replace(/\//g, "_")}.png` });
  }
  await b.close();
})();
