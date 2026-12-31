const {chromium}=require('playwright');const [,,mode,a,b]=process.argv;(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/v.html');await p.evaluate(async()=>{await Promise.all(['600 20px G','700 20px G','600 20px A','700 20px A'].map(f=>document.fonts.load(f)));await Promise.all([...document.images].map(i=>i.decode()))});
if(mode=='t'){for(const t of a.split(',')){await p.evaluate(t=>R(t),+t);await p.screenshot({path:`t_${(+t).toFixed(2).padStart(5,'0')}.png`})}}
else for(let f=+a;f<+b;f++){await p.evaluate(t=>R(t),f/30);await p.screenshot({path:`fr/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:95})}
await br.close()})()
