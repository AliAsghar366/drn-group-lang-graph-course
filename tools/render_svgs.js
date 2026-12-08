// usage: node render_svgs.js <svgDir> <pngDir>   — renders every SVG at 2x with Chromium
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [src, out] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  for (const f of fs.readdirSync(src).filter(f => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(src, f), 'utf8');
    const m = svg.match(/width="(\d+)" height="(\d+)"/);
    const p = await b.newPage({ viewport: { width: +m[1], height: +m[2] }, deviceScaleFactor: 2 });
    await p.goto('file://' + path.resolve(src, f));
    await p.screenshot({ path: path.join(out, f.replace('.svg', '.png')) });
    await p.close(); console.log('rendered', f);
  }
  await b.close();
})();
