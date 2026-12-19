// node render.js SPEC.json OUTDIR  -> one transparent PNG per output frame; identical states are rendered once and hard-linked
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
  const spec=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.goto('file://'+path.join(__dirname,process.argv[4]||'overlay.html'));await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(s=>window.setup(s),spec);await p.evaluate(()=>document.fonts.ready);
  const seen={};let unique=0;
  for(let f=0;f<spec.frames;f++){
    const key=await p.evaluate(f=>window.seek(f),f);const dst=path.join(out,String(f).padStart(5,'0')+'.png');
    if(fs.existsSync(dst))fs.unlinkSync(dst);
    if(seen[key]){fs.linkSync(seen[key],dst);continue}
    await p.screenshot({path:dst,omitBackground:true});seen[key]=dst;unique++;
  }
  console.log('frames',spec.frames,'unique',unique);await b.close();
})();
