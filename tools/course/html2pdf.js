// usage: NODE_PATH=$(npm root -g) node tools/course/html2pdf.js in.html out.pdf
const { chromium } = require('playwright'); const path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.resolve(process.argv[2])); await p.waitForTimeout(300);
  await p.pdf({ path: process.argv[3], format: 'A4', printBackground: true, margin: { top: '18mm', bottom: '18mm', left: '16mm', right: '16mm' },
    displayHeaderFooter: true, headerTemplate: '<div></div>', footerTemplate: '<div style="font-size:8px;color:#667;width:100%;text-align:center;font-family:Inter,sans-serif">LangGraph Masterclass · <span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  await b.close(); })();
