const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto("http://127.0.0.1:5173/?q=low#/about");
  const out = await p.evaluate(async () => {
    const { calculateExperiment } = await import("/src/game/scoring.ts");
    const { GAME_CONFIG } = await import("/src/data/game-config.ts");
    const rows = [];
    for (const animalId of ["holstein", "yak", "watusi"])
      for (const environmentId of ["alpine", "desert"])
        for (const f of [0, 1, 2]) for (const h of [0, 2]) for (const u of [0, 2]) {
          const r = calculateExperiment({ animalId, environmentId, design: { animalId, furLevel: f, hornLevel: h, humpLevel: u } }, GAME_CONFIG);
          rows.push([animalId, environmentId, `${f}${h}${u}`, r.score, r.grade, r.breakdown.thermal, r.breakdown.resources, r.breakdown.special, r.revealAnimalIds.join("/")]);
        }
    return rows;
  });
  console.log(out.map((r) => r.join("\t")).join("\n"));
  await b.close();
})();
