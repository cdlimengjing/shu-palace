const pp=require('../../../hypit-local/node_modules/puppeteer-core'),path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{
let b=await pp.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio','--no-first-run','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
let p=await b.newPage();await p.setOfflineMode(true);await p.setViewport({width:1250,height:760})
p.on('pageerror',console.error);p.on('console',m=>{if(['warn','error'].includes(m.type()))console.log(m.text().slice(0,200))})
await p.goto(pathToFileURL(path.resolve('阶段交付/人物试镜·梨摊/第二版·脸型与步态/两版对照.html')).href)
await p.waitForFunction("document.body.dataset.ready==='yes'",{timeout:45000})
let wait=ms=>new Promise(r=>setTimeout(r,ms))
async function snap(tag){await wait(440);await p.screenshot({path:'work/triposr/v2Final/'+tag+'.jpg',quality:92});console.log(tag,await p.$eval('#count',o=>o.innerText))}
await snap('wwalk')
await p.click('[data-f="125"]');await snap('wend')
await p.click('#bone');await p.click('#top');await snap('wtop')
await p.click('#face');await snap('wface')
await p.click('[data-angle="quarter"]');await p.focus('#wipe');await p.keyboard.press('End');await snap('winitial')
await p.keyboard.press('Home');await snap('wnew')
await p.click('#pair');await p.click('[data-f="1"]');await p.click('#play');await wait(1310);await p.click('#play');await snap('wsync')
await p.click('#walk');await p.click('[data-f="1"]');await p.click('#speed');await p.click('#play');await wait(1280);await p.click('#play');await snap('wplay')
await p.click('#next');await p.click('#prev')
await p.mouse.move(820,325);await p.mouse.down();await p.mouse.move(476,349,{steps:5});await p.mouse.up()
await snap('wback')
await p.setViewport({width:410,height:790});await p.click('#pair');await snap('wphone');await p.click('#face');await snap('wphone2')
}finally{await b.close()}
})()
