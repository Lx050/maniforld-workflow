// Open a page of the repo in headless Chromium without starting a web server:
// every request to http://site.local/ is answered from the files on disk.
// (In the session, starting `python3 -m http.server` was refused, so this replaced it.)
// Usage: node route-serve.cjs /path/to/lx050.github.io island.html out.png [phone]
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.cjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.glb': 'model/gltf-binary', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg' };
(async () => {
  const [root, page = 'index.html', out = 'shot.png', mode] = process.argv.slice(2);
  const browser = await chromium.launch();
  const ctx = await browser.newContext(mode === 'phone' ? devices['iPhone 13'] : { viewport: { width: 1440, height: 900 } });
  const errors = [];
  await ctx.route('http://site.local/**', async (route) => {
    let p = decodeURIComponent(new URL(route.request().url()).pathname);
    if (p.endsWith('/')) p += 'index.html';
    const file = path.join(root, p);
    if (!file.startsWith(path.resolve(root)) || !fs.existsSync(file)) return route.fulfill({ status: 404, body: 'not found' });
    route.fulfill({ status: 200, body: fs.readFileSync(file), contentType: TYPES[path.extname(file)] || 'application/octet-stream' });
  });
  const pg = await ctx.newPage();
  pg.on('pageerror', (e) => errors.push(String(e)));
  pg.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  await pg.goto('http://site.local/' + page, { waitUntil: 'networkidle' });
  await pg.waitForTimeout(1500);
  await pg.screenshot({ path: out });
  console.log(errors.length ? 'errors:\n' + errors.join('\n') : 'no console errors', '->', out);
  await browser.close();
})();
