const fs=require('node:fs'),path=require('node:path'),pp=require('../../../hypit-local/node_modules/puppeteer-core')
const {pathToFileURL}=require('node:url')
const root=path.resolve(__dirname,'..'),out=path.join(root,'work/performance/bench'),file=path.join(root,'阶段交付','锦城雨歇·完整版','檐前滴水·三维细看.html')
;(async()=>{
 const b=await pp.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio','--no-first-run','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
 const errors=[]
 try{
  const p=await b.newPage();await p.setViewport({width:1376,height:822})
  p.setDefaultTimeout(45000)
  p.on('pageerror',e=>{errors.push(e.message);console.error(e.message.slice(0,200))})
  p.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(0,180));console.error(m.text().slice(0,480))}})
  p.on('request',req=>{if(req.url().startsWith('http'))errors.push('External request '+req.url())})
  await p.goto(pathToFileURL(file).href,{waitUntil:'load'})
  await p.waitForFunction(()=>window.ready||window.problem)
  if(await p.evaluate(()=>window.problem))throw Error(await p.evaluate(()=>window.problem))
  async function stable(){await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))}
  async function snap(name){
   await stable()
   await p.screenshot({path:path.join(out,'tile-'+name+'.jpg'),quality:96,type:'jpeg'})
   const status=await p.evaluate(()=>[window.modelCheck,document.documentElement.scrollWidth>innerWidth,document.querySelector('.light').getBoundingClientRect().bottom>=document.querySelector('footer').getBoundingClientRect().top,document.querySelector('#viewer').clientHeight])
   console.log(name,JSON.stringify(status))
   if(status[1]||status[2])errors.push('Layout '+name)
  }
  await snap('wet')
  if(!process.argv.includes('quick')){
   await p.click('#prev');await p.waitForFunction(()=>modelCheck[0]===11)
   await p.click('#next');await p.waitForFunction(()=>modelCheck[0]===0)
   await p.click('.chip:nth-of-type(1)');await p.waitForFunction(()=>modelCheck[1]===0)
   await p.mouse.move(908,458);await p.mouse.down();await p.mouse.move(1050,428,{steps:2});await p.mouse.up()
   await p.waitForFunction(()=>modelCheck[6]>.35);await snap('clay')
   await p.mouse.wheel({deltaY:-200});await p.waitForFunction(()=>modelCheck[5]>1.1)
   await p.click('#return');await p.waitForFunction(()=>modelCheck[5]===1&&modelCheck[6]<-.3)
   await p.focus('#sun');await p.keyboard.press('End');await p.waitForFunction(()=>modelCheck[4]===112)
   await p.click('.chip:nth-of-type(2)');await p.waitForFunction(()=>modelCheck[1]===1)
   await p.focus('#study');await p.keyboard.press('ArrowRight');await p.keyboard.press('ArrowRight')
   await snap('lit')
   await p.click('#return');await p.click('.chip:nth-of-type(3)')
   await p.setViewport({width:390,height:844});await snap('mobile')
   await p.setViewport({width:812,height:375});await snap('phonewide')
   await p.setViewport({width:768,height:1024});await snap('pad')
   await p.setViewport({width:1280,height:720})
   if(process.argv.includes('all'))for(let i=1;i<=12;i++){
    await p.click('#next');await p.waitForFunction(x=>modelCheck[0]===x,i%12===0?{}:{},i%12)
   }
  }
  if(errors.length)throw Error(errors.join(', '))
  console.log('PASS',errors.length)
 }finally{await b.close()}
})().catch(err=>{console.error(err.message);process.exitCode=1})
