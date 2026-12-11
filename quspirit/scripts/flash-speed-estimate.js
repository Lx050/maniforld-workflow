// 估算网页烧录时间：按清单里每个固件压缩后的大小，算 460800 / 921600 波特率下的串口传输秒数。
// 在 QuSpirit/web 下运行（需要 node_modules 里的 pako，esptool-js 自带）：node /path/to/flash-speed-estimate.js
const pako = require(require.resolve('pako', { paths: [process.cwd()] }));
const fs = require('fs');
const m = JSON.parse(fs.readFileSync('public/firmware/manifest.json'));
for (const [k, d] of Object.entries(m)) {
  let raw = 0, comp = 0; const t = Date.now();
  for (const p of d.parts) { const b = fs.readFileSync('public/firmware/' + p.path); raw += b.length; comp += pako.deflate(b, { level: 9 }).length; }
  const sec = baud => (comp * 10 / baud).toFixed(0);
  console.log(k, d.chip, 'raw', (raw / 1048576).toFixed(2) + 'MB', 'compressed', (comp / 1048576).toFixed(2) + 'MB',
    'deflate CPU', ((Date.now() - t) / 1000).toFixed(1) + 's', '@460800:', sec(460800) + 's', '@921600:', sec(921600) + 's');
}
