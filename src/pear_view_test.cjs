const pp=require('../../../hypit-local/node_modules/puppeteer-core'),path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{
let b=await pp.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio','--no-first-run','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
let p=await b.newPage();await p.setOfflineMode(true);await p.setViewport({width:1250,height:760})
p.on('pageerror',console.error);p.on('console',m=>{if(['warn','error'].includes(m.type()))console.log(m.text().slice(0,200))})
await p.goto(pathToFileURL(path.resolve('阶段交付/人物试镜·梨摊/梨摊主人·三维看样.html')).href)
await p.waitForFunction("document.body.dataset.ready==='yes'",{timeout:20000})
let wait=ms=>new Promise(r=>setTimeout(r,ms))
async function snap(tag){await wait(440);await p.screenshot({path:'work/triposr/'+tag+'.jpg',quality:92});console.log(tag,await p.$eval('#count',o=>o.innerText))}
await snap('wwalk')
await p.click('[data-f="125"]');await snap('wend')
await p.click('#bone');await p.click('#top');await snap('wtop')
await p.click('#raw');await snap('wraw')
await p.click('#walk');await p.click('[data-f="1"]');await p.click('#speed');await p.click('#play');await wait(1280);await p.click('#play');await snap('wplay')
await p.click('#next');await p.click('#prev')
await p.mouse.move(820,325);await p.mouse.down();await p.mouse.move(476,349,{steps:5});await p.mouse.up()
await snap('wback')
await p.setViewport({width:410,height:790});await p.click('#home');await snap('wphone')
}finally{await b.close()}
})()
