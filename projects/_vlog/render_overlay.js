// node projects/_vlog/render_overlay.js SPEC.json OUTDIR [--stills t1,t2,...]
// One transparent PNG per output frame of the OSM vlog graphics layer (overlay.html); identical states are rendered once
// and hard-linked. --stills writes only those times (seconds) as s_<t>.png, for review before the full pass.
const {chromium}=require(process.env.PW||'/opt/node-tools/node_modules/playwright');const fs=require('fs');const path=require('path');
(async()=>{
  const spec=JSON.parse(fs.readFileSync(process.argv[2]));const out=process.argv[3];fs.mkdirSync(out,{recursive:true});
  const si=process.argv.indexOf('--stills');const stills=si>0?process.argv[si+1].split(',').map(Number):null;
  const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.goto('file://'+path.join(__dirname,'overlay.html'));await p.evaluate(()=>document.fonts.ready);
  await p.evaluate(s=>window.setup(s),spec);await p.evaluate(()=>document.fonts.ready);await p.evaluate(s=>window.setup(s),spec);
  if(stills){for(const t of stills){await p.evaluate(f=>window.seek(f),Math.round(t*spec.fps));
      await p.screenshot({path:path.join(out,`s_${t}.png`),omitBackground:true})}await b.close();return}
  const seen={};let unique=0;
  for(let f=0;f<spec.frames;f++){
    const key=await p.evaluate(f=>window.seek(f),f);const dst=path.join(out,'f_'+String(f).padStart(5,'0')+'.png');
    if(fs.existsSync(dst))fs.unlinkSync(dst);
    if(seen[key]){fs.linkSync(seen[key],dst);continue}
    await p.screenshot({path:dst,omitBackground:true});seen[key]=dst;unique++;
  }
  console.log('frames',spec.frames,'unique',unique);await b.close();
})();
