// run.js hdf out secs every 'json options'
const {chromium}=require('playwright');(async()=>{const [,,g,out,secs,ev,o]=process.argv;const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required','--use-gl=swiftshader','--enable-unsafe-swiftshader']});const c=await b.newPage({viewport:{width:960,height:720}});
let n=0;c.on('console',m=>{if(n++<(+process.env.LOG||60))console.log(m.text().slice(0,200))});c.on('pageerror',e=>console.log('ERR',String(e).slice(0,300)));
await c.goto('http://127.0.0.1:8123/p/'+g+'/'+(o?Buffer.from(o).toString('base64url'):''));const t0=Date.now();let k=0;while((Date.now()-t0)/1000<+secs){await c.waitForTimeout(ev*1000);await c.screenshot({path:`${out}_${String(k++).padStart(2,'0')}.png`});}
await b.close();})();
