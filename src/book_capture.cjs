const fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'..'),web=path.join(root,'work','web'),stage=path.join(root,'work','modelshow')
const esbuild=require(path.join(web,'node_modules','esbuild'))
const get=f=>fs.readFileSync(f,'utf8')
const data=JSON.parse(get(path.join(stage,'pieces.json')))
for(const [k,v] of Object.entries(data)){
 v.bin=fs.readFileSync(path.join(stage,k+'.bin.gz')).toString('base64')
 v.img=fs.readFileSync(path.join(stage,k+'.jpg')).toString('base64')
}
let js=esbuild.buildSync({stdin:{contents:get(path.join(root,'src/pieces.js'))+'\n'+"window.page=async(idx,t,k)=>{\n if(info[idx]!==item)await load(idx)\n az=item[6]+(idx===4?-1:1)*((idx===0?40:idx===3?50:idx===6?50:36)*ease(-.26,1.16,t)-(idx===0?6:idx===6?25:18))\n el=item[7]+(idx===2?-5:8)*(1-ease(-.05,1,t))\n zoom=[1.11,1.12,1.14,1.1,1.08,1.12,1.095][idx]+.038*t\n treeTime=t*.88+.05\n spread=idx===5?0:(1-ease(.19,.705,t))*.98\n if(idx===0)for(const x of model.objects)x.parent.visible=t>.04+x.level*.065\n r.shadowMap.needsUpdate=true\n draw(k===0?1:0,k===2?1:0)\n return canvas.toDataURL('image/png').split(',')[1]\n}",resolveDir:root},bundle:true,platform:'browser',format:'iife',write:false,nodePaths:[path.join(web,'node_modules')],target:'es2022',charset:'utf8',minify:true,legalComments:'inline'}).outputFiles[0].text
js='/*! '+get(path.join(web,'node_modules/three/LICENSE'))+' */\n'+js
const html=get(path.join(root,'src','pieces.html')).replace('@@SCRIPT@@',()=>js.replace(/<\/script/gi,'<\\/script')).replace('@@DATA@@',()=>JSON.stringify(data).replace(/</g,'\\u003c'))

const pp=require('../../../hypit-local/node_modules/puppeteer-core'),out=path.join(root,'work','flipbook')
const {pathToFileURL}=require('node:url')
;(async()=>{
const b=await pp.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio','--no-first-run','--enable-unsafe-swiftshader']})
try{
 const p=await b.newPage();await p.setViewport({width:1920,height:1080})
 p.on('pageerror',e=>console.error(e.message))
 await p.setRequestInterception(true)
 p.on('request',q=>q.url().startsWith('http')?q.respond({status:200,contentType:'text/html',body:html}):q.continue())
 await p.goto('http://localhost/index.html#film',{waitUntil:'load'})
 await p.waitForFunction(()=>window.ready||window.problem)
 if(await p.evaluate(()=>window.problem))throw Error(await p.evaluate(()=>window.problem))
 const start=Date.now()
 for(let idx of [0,1,2,5,6,3]){
 const [len,a,c]=idx===0?[225,90,157]:idx===5?[180,56,113]:[135,45,90]
 for(let f of [...new Set([21,a+12,c+14,...Array(len).keys()])]){
 for(let k of [0,1,2]){
 if(k===0&&f>=a+8||k===1&&(f<a-12||f>=c+8)||k===2&&f<c-12)continue
 const name=path.join(out,idx+'_'+f+'_'+k+'.png')
 if(fs.existsSync(name))continue
 const img=await p.evaluate(v=>window.page(...v),[idx,f/(len-1),k])
 fs.writeFileSync(name,Buffer.from(img,'base64'))
 }
 if(f%45===0||f===len-1)console.log(idx,f,(Date.now()-start)/1000)
 }
 }
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
