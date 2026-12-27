const fs=require('node:fs'),path=require('node:path'),pp=require('../../../hypit-local/node_modules/puppeteer-core')
const {pathToFileURL}=require('node:url')
const root=path.resolve(__dirname,'..'),out=path.join(root,'work','modelshow'),file=path.join(root,'阶段交付','锦城雨歇·模型拆解.html')
;(async()=>{
 const args=process.argv.slice(2),film=!args.includes('test'),all=args.includes('all'),width=args.includes('small')?1280:1920
 const b=await pp.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio','--no-first-run','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
 const errors=[]
 try{
 const p=await b.newPage();await p.setViewport({width,height:Math.round(width*9/16)})
 p.setDefaultTimeout(100000);p.on('pageerror',e=>{errors.push(e.message);console.error(e)})
 p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(0,180));console.error(m.text().slice(0,400))}})
 p.on('request',req=>{if(req.url().startsWith('http'))errors.push('External request '+req.url())})
 await p.goto(pathToFileURL(file).href+(film?'#film':''),{waitUntil:'load'})
 await p.waitForFunction(()=>window.ready||window.problem)
 if(await p.evaluate(()=>window.problem))throw Error(await p.evaluate(()=>window.problem))
 const snap=async name=>p.screenshot({path:path.join(out,name+'.jpg'),quality:96,type:'jpeg',optimizeForSpeed:true})
 const start=Date.now()
 if(film){
  for(let i=0;i<7;i++){
   if(args.some(a=>/^\d+$/.test(a))&&!args.includes(String(i)))continue
   for(let j of (all?[...Array(144).keys()]:args.includes('one')?[45]:[7,74,134])){
    const tag=(all?'film':'study')+i+'_'+String(j).padStart(3,'0')
    if(args.includes('resume')&&fs.existsSync(path.join(out,tag+'.jpg')))continue
    await p.evaluate(([i,j])=>window.pose(i,j/143),[i,j])
    await snap(tag)
    if(!all||j%36===0||j===143)console.log('FRAME',i,j,((Date.now()-start)*.001).toFixed(2),await p.evaluate(()=>window.modelInfo().triangles))
   }
  }
 }else{
  for(let i=0;i<7;i++){
   await p.click('#chapters button:nth-child('+(i+1)+')');await p.waitForFunction(n=>window.modelInfo().displayed&&document.querySelector('#num').textContent.startsWith('0'+n),{},i+1)
   for(const m of ['wire','clay','color']){
    await p.click('#'+m);const d=await p.evaluate(()=>window.modelInfo())
    if(!d.triangles||d.mode!==['wire','clay','color'].indexOf(m))throw Error('invalid '+m)
   }
   await p.evaluate(()=>{const v=document.querySelector('#spread');v.value=74;v.dispatchEvent(new Event('input'))})
   let before=await p.evaluate(()=>window.modelInfo())
   await p.mouse.move(width/2,440);await p.mouse.down();await p.mouse.move(width/2+127,500);await p.mouse.up();await p.mouse.wheel({deltaY:-125})
   await p.waitForFunction(()=>window.modelInfo().zoom>1,{timeout:12000})
   let after=await p.evaluate(()=>window.modelInfo())
   if(after.spread!==.74||after.az===before.az)throw Error('unable to move')
   await p.click('#result')
   await p.waitForFunction(()=>document.querySelector('#still').naturalWidth>500&&window.modelInfo().compare)
   await p.click('#reset')
   let d=await p.evaluate(()=>window.modelInfo())
   if(d.spread!==0||d.zoom!==1||d.compare)throw Error('reset')
   console.log('PASS',d.name,d.triangles)
   if(i===0||i===3||i===5)await snap('view'+i)
  }
  await p.setViewport({width:390,height:844,isMobile:true,hasTouch:true,deviceScaleFactor:1})
  await p.click('#chapters button');await p.waitForFunction(()=>window.modelInfo().displayed&&window.modelInfo().name==='承运殿')
  await snap('mobile')
  if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1))throw Error('mobile width')
 }
 if(errors.length)throw Error(errors.join(' '))
 console.log('DONE',film?'render':'interactive')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
