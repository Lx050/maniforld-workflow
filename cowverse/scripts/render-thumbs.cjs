const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  const p = await b.newPage({ viewport: { width: 512, height: 512 } });
  const out = process.argv[2];
  for (const [id, m] of [["holstein", "animals/holstein/holstein_base.glb"], ["yak", "animals/yak/yak_base.glb"], ["watusi", "animals/watusi/watusi_base.glb"], ["highland", "animals/highland/highland_base.glb"], ["brahman", "animals/brahman/brahman_base.glb"]]) {
    await p.goto(`http://127.0.0.1:8765/thumb.html?m=${m}`);
    await p.waitForFunction(() => document.title === "done", null, { timeout: 120000 });
    const data = await p.evaluate(() => document.querySelector("canvas").toDataURL("image/png"));
    fs.writeFileSync(`${out}/${id}.png`, Buffer.from(data.split(",")[1], "base64"));
  }
  await b.close();
})();
