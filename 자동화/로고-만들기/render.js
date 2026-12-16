const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [dir, outdir, scale, bgmode] = process.argv.slice(2);
  fs.mkdirSync(outdir, { recursive: true });
  const b = await chromium.launch(); const pg = await b.newPage({ deviceScaleFactor: +scale });
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg'))) {
    const s = fs.readFileSync(dir + '/' + f, 'utf8');
    const [, w, h] = s.match(/viewBox="0 0 (\d+) (\d+)"/);
    const bg = bgmode === 'preview' ? (f.includes('어두운') ? '#26221F' : '#FBF8F3') : 'transparent';
    await pg.setViewportSize({ width: +w, height: +h });
    await pg.setContent(`<html><body style="margin:0;background:${bg}">${s}</body></html>`);
    await pg.locator('svg').screenshot({ path: outdir + '/' + f.replace('.svg', '.png'), omitBackground: bgmode !== 'preview' });
  }
  await b.close();
})();
