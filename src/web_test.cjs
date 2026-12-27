// Offline verification of the packed file with Chrome. Keep outputs under test/.
const pp=require('../../../hypit-local/node_modules/puppeteer-core')
const {pathToFileURL}=require('node:url'),path=require('node:path'),fs=require('node:fs')
const file=path.resolve("蜀王府·空间导览.html"),args=process.argv.slice(2),dir=path.resolve('test',args.find(key=>key.startsWith("atlas"))||'atlas')
fs.mkdirSync(dir,{recursive:true})
const wait=ms=>new Promise(r=>setTimeout(r,ms))
;(async()=>{
 const b=await pp.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio','--no-first-run','--enable-unsafe-swiftshader',...(args.includes('cpu')?['--use-angle=swiftshader']:[]) ]})
 const errors=[]
 try{
 const p=await b.newPage();await p.setViewport({width:1512,height:908})
 p.setDefaultTimeout(80000)
 p.on('pageerror',x=>{errors.push(x.message);console.error(x)})
 p.on('console',msg=>{if(msg.type()==='error'||msg.type()==='warn')console.log(msg.type(),msg.text().slice(0,820))})
 p.on('request',req=>{if(req.url().startsWith('http'))errors.push('External request '+req.url())})
 await p.setOfflineMode(true)
 const client=await p.createCDPSession()
 await client.send('Page.setDownloadBehavior',{behavior:'allow',downloadPath:dir})
 await p.emulateMediaFeatures([{name:'prefers-reduced-motion',value:'reduce'}])
 await p.goto(pathToFileURL(file).href,{timeout:90000})
 await p.waitForFunction("document.body.dataset.ready==='yes'||document.querySelector('progress').hidden")
 const check=await p.evaluate(()=>{const cv=document.querySelector('canvas'),gl=cv?.getContext('webgl2'),di=gl?.getExtension('WEBGL_debug_renderer_info')
 return [document.getElementById('phase').textContent,document.body.dataset.ready,gl&&gl.getParameter(di.UNMASKED_RENDERER_WEBGL),[...document.querySelectorAll('.pin:not([hidden])')].map(b=>b.textContent)]})
 console.log(check)
 if(!check[1])throw Error(check[0])
 async function snap(name){
  await wait(650)
  await p.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true)))))
  await p.screenshot({path:path.join(dir,name+'.jpg'),quality:94})
  console.log(name,await p.evaluate(()=>[document.querySelector('#title').innerText,document.querySelector('#take').innerText]))
 }
 await snap('01')
 if(args.includes('simple'))return
 for(const i of (args.includes('all')?[2,3,4,5,6,7,8]:[5,8])){
  await p.click('#sights button:nth-child('+i+')');await snap('0'+i)
 }
 await p.click('#stream');await p.click('#tree');await p.click('#compass');await snap('north')
 await p.click('#tree');await p.click('#stream')
 if(!args.includes('nomap')){
  await p.click('#mapTool')
  const dest=path.join(dir,'蜀王府·北向总图.png')
  for(let count=0;count<45&&!fs.existsSync(dest);count++)await wait(800)
  console.log('exported',fs.statSync(dest).size)
 }
 await p.click('#jump')
 await p.click('#route')
 await p.evaluate(()=>{const c=document.querySelector('#cursor');c.value=413;c.dispatchEvent(new Event('input'))})
 await snap('camera')
 if((await p.$eval('#locate',v=>v.textContent))!=='00:17:04')throw Error('timecode')
 await p.click('#run');await wait(1850);await p.click('#run')
 const now=await p.$eval('#cursor',c=>+c.value);console.log('playback',now);if(now<=413)throw Error('playback')
 await p.click('#route')
 await p.evaluate(()=>{const c=document.querySelector('#cursor');c.value=2699;c.dispatchEvent(new Event('input'))})
 await snap('library')
 if(args.includes('film')){
  await p.click('#see');await p.waitForFunction('document.querySelector("video").currentTime>109.10')
  await p.waitForFunction('document.querySelector("video").readyState>=3')
  console.log(await p.$eval('video',v=>[v.currentTime,v.duration,v.videoWidth,v.videoHeight]));await snap('film')
  await p.click('#closeFilm')
 }
 await p.click('#escape')
 await p.click('#plus');await p.click('#minus')
 await p.click('#home')
 await p.mouse.move(1004,580);await p.mouse.down();await p.mouse.move(811,519,{steps:3});await p.mouse.up()
 await p.mouse.wheel({deltaY:-160})
 await p.click('#switch');await snap('free')
 await p.setViewport({width:390,height:844});await p.click('#home');await snap('mobile')
 await p.click('#switch');await p.click('[data-tab="read"]');await snap('sources')
 console.log('ERRORS',errors)
 if(errors.length)throw Error('Problems while offline')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
