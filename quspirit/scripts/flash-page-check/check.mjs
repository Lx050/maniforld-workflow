// 烧录网页（/flash）自检：MD5、固件下载与校验、芯片识别、浏览器不支持提示，
// 以及用模拟串口扮演记忆站固件（QS? / QS:SCAN / QS:SET，重启时串口断开再出现）走完「只修改设置」流程。
// 真正的写入由 esptool-js 完成，需要实物验证。
// 用法：cd web && node ../tools/flash-page-check/check.mjs
import { spawn } from 'node:child_process'
import { createHash } from 'node:crypto'
import { createRequire } from 'node:module'
import { readFileSync } from 'node:fs'

const require = createRequire(import.meta.url)
const { chromium } = require('playwright')
const PORT = 5199
const BASE = `http://127.0.0.1:${PORT}`

const vite = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort', '--host', '127.0.0.1'], { stdio: 'pipe' })
await new Promise((resolve, reject) => {
  vite.stdout.on('data', (d) => String(d).includes('Local') && resolve())
  vite.on('exit', () => reject(new Error('vite exited')))
  setTimeout(() => reject(new Error('vite start timeout')), 20000)
})

let failed = 0
const ok = (cond, name, extra = '') => {
  console.log(`${cond ? 'PASS' : 'FAIL'} ${name}${extra ? ' — ' + extra : ''}`)
  if (!cond) failed++
}

// 模拟记忆站：在页面里替换 navigator.serial
const MOCK = (scenario) => {
  const enc = new TextEncoder()
  const dec = new TextDecoder()
  const state = { ssid: 'OldWifi', pass: 'oldpass123', api: 'https://quspirit.maniforld.com', terminal: 'terminal_qz_001', key: 'k', st: 'ready' }
  window.__qs = { state, sent: [], opens: 0 }
  let ctrl = null
  let rebootTimer = null
  const emit = (line) => ctrl && ctrl.enqueue(enc.encode(line + '\r\n'))
  const info = () => ({ fw: '1.2.0', mac: 'AA:BB:CC:DD:EE:FF', state: state.st, ssid: state.ssid, api: state.api, terminal: state.terminal, has_key: !!state.key })
  let buf = ''
  const handle = (line) => {
    window.__qs.sent.push(line)
    if (line === 'QS?') emit('QS:INFO ' + JSON.stringify(info()))
    else if (line === 'QS:SCAN') setTimeout(() => emit('QS:NETS ' + JSON.stringify(['Venue-2.4G', 'Venue-5G', 'Phone'])), 300)
    else if (line.startsWith('QS:SET ')) {
      const d = JSON.parse(line.slice(7))
      Object.assign(state, d)
      emit('QS:OK')
      emit('[OLED] 已保存设置 | 正在重启… | ')
      // 重启：串口消失 1 秒后重新出现，启动、连 Wi-Fi
      setTimeout(() => {
        state.st = 'boot'
        ctrl && ctrl.error(new DOMException('The device has been lost.', 'NetworkError'))
        ctrl = null
        port.gone = true
        setTimeout(() => (port.gone = false), 1000)
      }, 100)
    }
  }
  const port = {
    gone: false,
    readable: null,
    writable: null,
    getInfo: () => ({ usbVendorId: 0x303a, usbProductId: 0x1001 }),
    async open() {
      if (port.gone) throw new DOMException('Failed to open serial port.', 'NetworkError')
      window.__qs.opens++
      port.readable = new ReadableStream({ start: (c) => (ctrl = c) })
      port.writable = new WritableStream({
        write(chunk) {
          buf += dec.decode(chunk)
          let i
          while ((i = buf.indexOf('\n')) >= 0) {
            const l = buf.slice(0, i)
            buf = buf.slice(i + 1)
            handle(l)
          }
        },
      })
      if (state.st === 'boot') {
        clearTimeout(rebootTimer)
        setTimeout(() => emit('[OLED] 衢灵计划 记忆站 | v1.2.0 | 启动中…'), 200)
        setTimeout(() => {
          state.st = 'connecting'
          emit(`[OLED] 连接 Wi-Fi | ${state.ssid} | `)
        }, 600)
        rebootTimer = setTimeout(() => {
          if (scenario === 'badwifi' || state.ssid === 'Venue-5G') {
            state.st = 'portal'
            emit('[OLED] 配网模式 | QuSpirit-Setup-EEFF | 密码 quspirit')
          } else {
            state.st = 'ready'
            emit(`[OLED] 等待触碰… | ${state.terminal.slice(9)} | 在线`)
          }
        }, 2500)
      }
    },
    async close() {
      port.readable = null
      port.writable = null
    },
    async setSignals() {},
  }
  Object.defineProperty(navigator, 'serial', { value: { requestPort: async () => port, getPorts: async () => [port] }, configurable: true })
}

const browser = await chromium.launch()
try {
  // 1. MD5 / 固件下载 / 芯片识别
  {
    const page = await browser.newPage()
    await page.goto(BASE + '/flash')
    const samples = [0, 1, 55, 56, 63, 64, 65, 1000, 1 << 20].map((n) => Array.from({ length: n }, (_, i) => (i * 31 + 7) & 255))
    const got = await page.evaluate(async (samples) => {
      const { md5Hex } = await import('/src/lib/md5.ts')
      return samples.map((s) => md5Hex(new Uint8Array(s)))
    }, samples)
    const want = samples.map((s) => createHash('md5').update(Buffer.from(s)).digest('hex'))
    ok(JSON.stringify(got) === JSON.stringify(want), 'MD5 与 Node crypto 一致', `${samples.length} 组`)

    const r = await page.evaluate(async () => {
      const fw = await import('/src/lib/firmware.ts')
      const m = await fw.loadManifest()
      const pick = (c) => fw.targetForChip(m, c)
      const out = { kinds: ['ESP32-S3', 'ESP32-C3', 'ESP32', 'ESP32-S2'].map((c) => (pick(c) ? `${pick(c).kind}/${pick(c).chip}` : null)), parts: {} }
      for (const k of Object.keys(m)) {
        const files = await fw.downloadFirmware(m[k], () => {})
        out.parts[k] = files.map((f) => [f.address, f.data.length, f.data[0]])
      }
      const bad = structuredClone(m.station_c3)
      bad.parts[3].sha256 = '0'.repeat(64)
      try {
        await fw.downloadFirmware(bad, () => {})
        out.tamper = 'accepted'
      } catch (e) {
        out.tamper = e.message
      }
      return out
    })
    ok(JSON.stringify(r.kinds) === JSON.stringify(['badge/ESP32-S3', 'station/ESP32-C3', 'station/ESP32', null]), '按芯片精确识别（S3 不会被当成 ESP32）', r.kinds.join(','))
    const addr = (k) => r.parts[k].map(([a]) => a.toString(16)).join(',')
    ok(addr('badge') === '0,8000,d000,10000,100000', '吧唧 5 个文件地址与官方 flasher_args.json 一致', addr('badge'))
    ok(addr('station_c3') === '0,8000,e000,10000', '记忆站 C3 地址', addr('station_c3'))
    ok(addr('station_esp32') === '1000,8000,e000,10000', '记忆站经典 ESP32 地址（引导程序 0x1000）', addr('station_esp32'))
    ok(Object.values(r.parts).every((p) => p[0][2] === 0xe9 && p[p.length - 1][2] === 0xe9), '引导程序与应用镜像头为 0xE9')
    ok(r.tamper.includes('校验失败'), '固件被篡改时拒绝烧录', r.tamper)
    await page.close()
  }

  // 1b. 国内镜像：优先用镜像；镜像文件被篡改或打不开时自动退回本站
  {
    const page = await browser.newPage()
    const hits = { good: 0, evil: 0 }
    await page.route('**/firmware/mirrors.json', (r) => r.fulfill({ json: { mirrors: [globalThis.__mirrors] } }))
    await page.route('https://good.mirror.test/**', async (r) => {
      hits.good++
      const path = new URL(r.request().url()).pathname.replace(/^\/fw\//, '')
      r.fulfill({ body: readFileSync(`public/firmware/${path}`), headers: { 'access-control-allow-origin': '*' } })
    })
    await page.route('https://evil.mirror.test/**', (r) => {
      hits.evil++
      // 大小相同、内容被改了一个字节：只能靠 SHA-256 发现
      const path = new URL(r.request().url()).pathname.replace(/^\/fw\//, '')
      const body = Buffer.from(readFileSync(`public/firmware/${path}`))
      body[body.length >> 1] ^= 0xff
      r.fulfill({ body, headers: { 'access-control-allow-origin': '*' } })
    })
    await page.route('https://down.mirror.test/**', (r) => r.fulfill({ status: 404, headers: { 'access-control-allow-origin': '*' } }))
    await page.goto(BASE + '/flash')
    const run = async (mirror) => {
      globalThis.__mirrors = mirror
      return page.evaluate(async () => {
        const fw = await import('/src/lib/firmware.ts')
        const m = await fw.loadManifest()
        const log = []
        const files = await fw.downloadFirmware(m.station_esp32, () => {}, (s) => log.push(s))
        return { n: files.length, log }
      })
    }
    const good = await run('https://good.mirror.test/fw/')
    ok(good.n === 4 && hits.good === 4 && good.log.some((l) => l.includes('good.mirror.test')), '镜像正常时从镜像下载', good.log.join(' / '))
    const evil = await run('https://evil.mirror.test/fw/')
    ok(evil.n === 4 && hits.evil >= 1 && evil.log.some((l) => l.includes('校验不一致')), '镜像文件被篡改时退回本站', evil.log[0])
    const down = await run('https://down.mirror.test/fw/')
    ok(down.n === 4 && down.log.some((l) => l.includes('HTTP 404')), '镜像打不开时退回本站', down.log[0])
    await page.close()
  }

  // 2. 浏览器不支持
  {
    const page = await browser.newPage()
    await page.addInitScript(() => delete Navigator.prototype.serial)
    await page.goto(BASE + '/flash')
    const shown = await page.getByText('请换一个浏览器打开').waitFor({ timeout: 5000 }).then(() => true, () => false)
    ok(shown, '不支持 Web Serial 时提示换浏览器')
    await page.close()
  }

  // 3. 只修改设置：扫描、保存、重启（串口断开重连）、确认在线
  {
    const page = await browser.newPage({ viewport: { width: 760, height: 1100 }, deviceScaleFactor: 1 })
    await page.addInitScript(MOCK, 'ok')
    await page.goto(BASE + '/flash')
    await page.getByRole('button', { name: '连接设备并烧录' }).waitFor()
    await page.screenshot({ path: '/tmp/claude-0/s/452023882734/scratchpad/flash-idle.png' })
    await page.getByText('只想修改 Wi-Fi').click()
    await page.getByText('记忆站设置').waitFor({ timeout: 30000 })
    await page.getByRole('button', { name: 'Venue-2.4G' }).click()
    await page.getByPlaceholder('不修改就留空').first().waitFor().catch(() => {})
    await page.locator('input[type=password]').fill('short')
    await page.locator('select').selectOption('terminal_qz_003')
    await page.getByRole('button', { name: '保存到记忆站' }).click()
    ok(await page.getByText('至少 8 位').isVisible(), '密码太短时拦截')
    await page.locator('input[type=password]').fill('venuepass')
    await page.screenshot({ path: '/tmp/claude-0/s/452023882734/scratchpad/flash-form.png' })
    await page.getByRole('button', { name: '保存到记忆站' }).click()
    await page.getByText('记忆站已联网').waitFor({ timeout: 30000 })
    const qs = await page.evaluate(() => window.__qs)
    const set = qs.sent.find((l) => l.startsWith('QS:SET '))
    const cfg = JSON.parse(set.slice(7))
    ok(cfg.ssid === 'Venue-2.4G' && cfg.pass === 'venuepass' && cfg.terminal === 'terminal_qz_003' && !('key' in cfg), '发送的配置正确（密钥留空则不改）', set)
    // 正式域名下默认填当前网站；本机调试（127.0.0.1）时保留设备原值
    ok(cfg.api === 'https://quspirit.maniforld.com', '本机调试时保留设备原服务器地址', cfg.api)
    ok(qs.opens >= 2, '重启后重新打开串口', `opens=${qs.opens}`)
    ok(await page.getByText('QZ-003 水亭门记忆站 已在线').isVisible(), '提示哪一站已在线')
    await page.screenshot({ path: '/tmp/claude-0/s/452023882734/scratchpad/flash-online.png' })
    await page.close()
  }

  // 4. Wi-Fi 连不上 → 回到配网模式 → 页面给出原因
  {
    const page = await browser.newPage()
    await page.addInitScript(MOCK, 'badwifi')
    await page.goto(BASE + '/flash')
    await page.getByText('只想修改 Wi-Fi').click()
    await page.getByText('记忆站设置').waitFor({ timeout: 30000 })
    await page.locator('input[list=qs-nets]').fill('Venue-5G')
    await page.locator('input[type=password]').fill('whatever123')
    await page.getByRole('button', { name: '保存到记忆站' }).click()
    await page.getByText('连不上 Wi-Fi「Venue-5G」').waitFor({ timeout: 30000 })
    ok(true, 'Wi-Fi 连不上时提示检查名称密码与 2.4GHz')
    ok(await page.getByRole('button', { name: '保存到记忆站' }).isVisible(), '失败后可以直接改了再存')
    await page.close()
  }
} catch (e) {
  console.log('FAIL', e.message)
  failed++
} finally {
  await browser.close()
  vite.kill()
}
console.log(failed ? `${failed} 项失败` : '全部通过')
process.exit(failed ? 1 : 0)
