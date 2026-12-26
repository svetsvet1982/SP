const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const l of fs.readFileSync(process.argv[2],'utf8').trim().split('\n')){const [h,o]=l.split('|');
await p.goto('file://'+h);await p.pdf({path:o,format:'A4',margin:{top:'18mm',bottom:'18mm',left:'16mm',right:'16mm'},displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>'});console.log(o);}
await b.close();})();
