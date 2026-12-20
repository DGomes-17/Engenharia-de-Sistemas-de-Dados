// BPMN_TOOLS: pasta com node_modules (bpmn-js, playwright) fora do repositório; por omissão, a deste script.
// CHROME_EXE: executável do Chromium, se o do playwright instalado não estiver descarregado.
const fs = require('fs'); const path = require('path');
const base = process.env.BPMN_TOOLS || __dirname;
const { chromium } = require(path.join(base, 'node_modules', 'playwright'));
(async () => {
  const b = await chromium.launch(process.env.CHROME_EXE ? {executablePath: process.env.CHROME_EXE} : {}); const p = await b.newPage();
  const lib = fs.readFileSync(path.join(base,'node_modules/bpmn-js/dist/bpmn-viewer.development.js'),'utf8');
  const css = ['diagram-js.css','bpmn-js.css','bpmn-font/css/bpmn.css'].map(f=>fs.readFileSync(path.join(base,'node_modules/bpmn-js/dist/assets',f),'utf8')).join('\n');
  await p.setContent(`<html><head><style>${css}</style></head><body><div id="c" style="width:2600px;height:1200px"></div></body></html>`);
  await p.addScriptTag({content: lib});
  for (const f of process.argv.slice(2)) {
    const xml = fs.readFileSync(f,'utf8');
    const r = await p.evaluate(async (xml) => {
      const v = new BpmnJS({container:'#c'}); const res = await v.importXML(xml);
      const {svg} = await v.saveSVG(); v.destroy(); return {svg, warn: res.warnings.map(w=>w.message)};
    }, xml);
    if (r.warn.length) console.log(f, 'AVISOS:', r.warn);
    const svgf = f.replace('.bpmn','.svg'); fs.writeFileSync(svgf, r.svg);
    const m = r.svg.match(/width="([\d.]+)" height="([\d.]+)"/);
    const q = await b.newPage({viewport:{width:Math.ceil(+m[1]), height:Math.ceil(+m[2])}, deviceScaleFactor:2});
    await q.setContent(`<html><body style="margin:0;background:#fff">${r.svg}</body></html>`);
    await q.screenshot({path: f.replace('.bpmn','.png'), fullPage:true}); await q.close();
    console.log('ok', f, m[1], m[2]);
  }
  await b.close();
})();
