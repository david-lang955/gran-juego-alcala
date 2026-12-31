// node fotogramas.js CARPETA [n1,n2,...]   (sin lista: los 208)
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const[dir,l]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});
const ns=l?l.split(',').map(Number):[...Array(208).keys()];const b=await chromium.launch();
await Promise.all([0,1,2].map(async k=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exitCode=1});await p.goto('file://'+__dirname+'/escena.html');await p.waitForFunction('window.listo');
for(let i=k;i<ns.length;i+=3){await p.evaluate(n=>dibuja(n),ns[i]);await p.screenshot({path:`${dir}/f${String(ns[i]).padStart(4,'0')}.png`})}}));await b.close()})();
