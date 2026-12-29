const {chromium}=require('playwright');(async()=>{const [,,html,outdir]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:outdir+'/ovl_before.png',omitBackground:true});
await p.evaluate(()=>document.body.classList.add('after'));await p.screenshot({path:outdir+'/ovl_after.png',omitBackground:true});await b.close()})();
