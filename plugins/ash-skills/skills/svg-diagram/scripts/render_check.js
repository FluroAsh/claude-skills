#!/usr/bin/env node
// Render SVG diagrams in headless Chromium (dark by default, light too with --light), screenshot each, and report problems:
//   VIEWBOX   text or an icon that runs outside the viewBox
//   OVERFLOW  text that spills out of the smallest box, label pill or note that contains its centre
//   OVERLAP   two text runs whose boxes intersect
//   CONTRAST  text below 4.5:1 against the fill behind it (in each theme rendered)
//
// Usage: render_check.sh [--png DIR] [--light] file.svg [file.svg …]
//   --light also renders and checks the light theme. Review dark only unless asked for light.
//   (or run this file with node directly). PNGs go to --png, default $TMPDIR/svg-render-check.
//   Exit status 1 when any problem is reported. Look at the PNGs too: the checks miss arrows through
//   labels, cramped layouts and colours that read wrong.
//
// Configuration (environment):
//   PLAYWRIGHT_CORE  path to the playwright-core package
//   CHROMIUM         path to a Chromium or chrome-headless-shell executable
// Defaults: a playwright-core resolvable from the current folder or a global install, and the ms-playwright cache.
const fs = require('fs')
const os = require('os')
const path = require('path')
const { execSync } = require('child_process')

const HOME = os.homedir()
const firstExisting = list => list.find(p => p && fs.existsSync(p))
// The newest version in a glob-like directory listing, e.g. ms-playwright's chromium-1234.
const newest = (dir, prefix, suffix = '') => {
  if (!fs.existsSync(dir)) return undefined
  const hit = fs.readdirSync(dir).filter(n => n.startsWith(prefix)).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })).pop()
  return hit && path.join(dir, hit, suffix)
}
const resolveFrom = dir => {
  try {
    return path.dirname(require.resolve('playwright-core/package.json', { paths: [dir] }))
  } catch {
    return undefined
  }
}
const globalRoot = () => {
  try {
    return execSync('npm root -g', { encoding: 'utf8' }).trim()
  } catch {
    return undefined
  }
}
const PW = firstExisting([
  process.env.PLAYWRIGHT_CORE,
  resolveFrom(process.cwd()),
  // pnpm keeps it out of the top-level node_modules
  newest(path.join(process.cwd(), 'node_modules/.pnpm'), 'playwright-core@', 'node_modules/playwright-core'),
  globalRoot() && path.join(globalRoot(), 'playwright-core'),
])
const CHROME = firstExisting([
  process.env.CHROMIUM,
  newest(`${HOME}/Library/Caches/ms-playwright`, 'chromium_headless_shell-', 'chrome-headless-shell-mac-arm64/chrome-headless-shell'),
  newest(`${HOME}/Library/Caches/ms-playwright`, 'chromium-', 'chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'),
])
if (!PW) throw new Error('playwright-core not found: set PLAYWRIGHT_CORE')
if (!CHROME) throw new Error('Chromium not found: set CHROMIUM')
const { chromium } = require(PW)

const args = process.argv.slice(2)
let out = path.join(os.tmpdir(), 'svg-render-check')
const files = []
const schemes = ['dark']
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--png') out = args[++i]
  else if (args[i] === '--light') schemes.unshift('light')
  else files.push(args[i])
}
if (!files.length) {
  console.error('Usage: render_check.js [--png DIR] [--light] file.svg …')
  process.exit(64)
}
fs.mkdirSync(out, { recursive: true })

// Runs in the page. Returns a list of problem strings for the one inline <svg>.
function inspect(scheme) {
  const svg = document.querySelector('svg')
  const vb = svg.viewBox.baseVal
  const out = []
  const parse = c => (c.match(/[\d.]+/g) || []).slice(0, 4).map(Number)
  const lum = ([r, g, b]) => {
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4 }
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
  }
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05) }
  const pageBg = parse(getComputedStyle(document.body).backgroundColor)
  const filled = [...svg.querySelectorAll('rect, circle, ellipse, polygon')].filter(r => {
    if (r.closest('svg') !== svg) return false // an icon's own shapes, in the icon's coordinates
    const f = getComputedStyle(r).fill
    return f && f !== 'none' && !f.startsWith('url') && parse(f).length >= 3 && r.getAttribute('class') !== 'chip'
  }).map(r => ({ el: r, b: r.getBBox(), cls: r.getAttribute('class') || '' }))
  const inside = (b, r) => b.x + b.width / 2 > r.x && b.x + b.width / 2 < r.x + r.width && b.y + b.height / 2 > r.y && b.y + b.height / 2 < r.y + r.height
  const texts = [...svg.querySelectorAll('text')]
  const boxes = texts.map(t => t.getBBox())
  const icons = [...svg.querySelectorAll('svg.icon')].map(i => {
    const [x, y, width, height] = ['x', 'y', 'width', 'height'].map(k => i[k].baseVal.value)
    if (x < vb.x || y < vb.y || x + width > vb.x + vb.width || y + height > vb.y + vb.height) out.push(`VIEWBOX: icon at ${x},${y}`)
    return { x, y, width, height }
  })
  texts.forEach((t, i) => {
    const b = boxes[i]
    const name = `"${t.textContent.slice(0, 60)}"`
    if (b.x < vb.x + 2 || b.y < vb.y + 2 || b.x + b.width > vb.x + vb.width - 2 || b.y + b.height > vb.y + vb.height - 2)
      out.push(`VIEWBOX: ${name}`)
    const holders = filled.filter(r => inside(b, r.b)).sort((p, q) => p.b.width * p.b.height - q.b.width * q.b.height)
    const tight = holders.find(r => /\b(box|lbl-bg|note)\b/.test(r.cls))
    if (tight) {
      const r = tight.b
      if (b.x < r.x + 3 || b.x + b.width > r.x + r.width - 3 || b.y < r.y + 1 || b.y + b.height > r.y + r.height - 1)
        out.push(`OVERFLOW: ${name} text [${b.x.toFixed(0)}..${(b.x + b.width).toFixed(0)}] box [${r.x}..${r.x + r.width}]`)
    }
    for (const o of icons) {
      const ix = Math.min(b.x + b.width, o.x + o.width) - Math.max(b.x, o.x)
      const iy = Math.min(b.y + b.height, o.y + o.height) - Math.max(b.y, o.y)
      if (ix > 1 && iy > 3) out.push(`OVERLAP: ${name} and the icon at ${o.x},${o.y}`)
    }
    // Contrast against the smallest filled shape behind the text (or the page).
    const behind = holders.length ? parse(getComputedStyle(holders[0].el).fill) : pageBg
    const fg = parse(getComputedStyle(t).fill)
    const c = ratio(fg, behind)
    if (c < 4.5) out.push(`CONTRAST (${scheme}): ${name} ${c.toFixed(2)}:1`)
    for (let j = i + 1; j < texts.length; j++) {
      const o = boxes[j]
      const ix = Math.min(b.x + b.width, o.x + o.width) - Math.max(b.x, o.x)
      const iy = Math.min(b.y + b.height, o.y + o.height) - Math.max(b.y, o.y)
      if (ix > 1 && iy > 3) out.push(`OVERLAP: ${name} and "${texts[j].textContent.slice(0, 40)}"`)
    }
  })
  return out
}

;(async () => {
  const browser = await chromium.launch({ executablePath: CHROME })
  let failed = false
  for (const file of files) {
    const src = fs.readFileSync(file, 'utf8')
    const stem = path.basename(file, '.svg')
    const issues = new Set()
    for (const scheme of schemes) {
      const page = await browser.newPage({ colorScheme: scheme, deviceScaleFactor: 1.5 })
      page.setDefaultTimeout(10000)
      const bg = scheme === 'dark' ? '#1e1e1e' : '#ffffff'
      await page.setContent(`<html><body style="margin:0;padding:16px;background:${bg};display:inline-block">${src}</body></html>`)
      await (await page.$('svg')).screenshot({ path: path.join(out, `${stem}-${scheme}.png`) })
      for (const p of await page.evaluate(inspect, scheme)) issues.add(p)
      await page.close()
    }
    failed ||= issues.size > 0
    console.log(path.basename(file), issues.size ? '\n  ' + [...issues].join('\n  ') : 'OK')
  }
  await browser.close()
  console.log(`PNGs in ${out}`)
  process.exit(failed ? 1 : 0)
})()
