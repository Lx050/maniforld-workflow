// 浏览器（真实 renderCoverJpeg + uploadCover）→ 主机桩（真实固件 cover_transfer.c + cover_jpeg.c）
import { createRequire } from 'node:module'
import { spawn } from 'node:child_process'
import readline from 'node:readline'
const { chromium } = createRequire(import.meta.url)('playwright')
const [harness, out, base] = process.argv.slice(2)
const fw = spawn(harness, [], { stdio: ['pipe', 'pipe', 'inherit'] })
const queue = []
readline.createInterface({ input: fw.stdout }).on('line', (l) => queue.shift()?.(l))
const cmd = (c) => new Promise((r) => { queue.push(r); fw.stdin.write(c + '\n') })
const browser = await chromium.launch()
const page = await browser.newPage()
await page.exposeFunction('fwWrite', (a) => cmd('W ' + Buffer.from(a).toString('hex')))
await page.exposeFunction('fwRead', async () => Array.from(Buffer.from(await cmd('R'), 'hex')))
await page.goto(base)
const states = [
  { species: 'li', stage: 'dormant' },
  { species: 'li', stage: 'awakened' },
  { species: 'ke', stage: 'growing', branch: 'wisdom', resources: ['FORM_KE'] },
  { species: 'ting', stage: 'growing', branch: 'exploration', resources: ['SKIN_02'] },
  { species: 'la', stage: 'guardian', branch: 'courtesy', resources: ['ACC_01', 'SKIN_02'] },
]
let failed = 0
for (const [i, st] of states.entries()) {
  const r = await page.evaluate(async (st) => {
    const m = await import('/src/lib/badgeCover.ts')
    const jpeg = await m.renderCoverJpeg(st)
    const ch = { read: async () => new Uint8Array(await window.fwRead()), write: async (p) => { await window.fwWrite(Array.from(p)) }, close() {} }
    const saved = await m.uploadCover(ch, jpeg)
    return { bytes: jpeg.length, revision: saved.revision, custom: saved.custom }
  }, st)
  const decoded = await cmd(`D ${out}/cover-${i}.ppm`)
  const ok = r.custom && r.revision === i + 1 && decoded.startsWith('decoded')
  failed += ok ? 0 : 1
  console.log(ok ? 'PASS' : 'FAIL', st.species, st.stage, JSON.stringify(r), decoded)
}
const restored = await page.evaluate(async () => {
  const m = await import('/src/lib/badgeCover.ts')
  const ch = { read: async () => new Uint8Array(await window.fwRead()), write: async (p) => { await window.fwWrite(Array.from(p)) }, close() {} }
  return (await m.restoreDefaultCover(ch)).custom
})
console.log(restored ? 'FAIL' : 'PASS', '恢复默认封面')
await browser.close(); fw.stdin.end()
process.exit(failed || restored ? 1 : 0)
