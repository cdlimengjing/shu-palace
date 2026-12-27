const fs=require('node:fs'),path=require('node:path')
const root=path.resolve(__dirname,'..'),web=path.join(root,'work','web'),stage=path.join(root,'work','modelshow')
const esbuild=require(path.join(web,'node_modules','esbuild'))
const get=f=>fs.readFileSync(f,'utf8')
const data=JSON.parse(get(path.join(stage,'pieces.json')))
for(const [k,v] of Object.entries(data)){
 v.bin=fs.readFileSync(path.join(stage,k+'.bin.gz')).toString('base64')
 v.img=fs.readFileSync(path.join(stage,k+'.jpg')).toString('base64')
}
let js=esbuild.buildSync({entryPoints:[path.join(root,'src/pieces.js')],bundle:true,platform:'browser',format:'iife',write:false,nodePaths:[path.join(web,'node_modules')],target:'es2022',charset:'utf8',minify:true,legalComments:'inline'}).outputFiles[0].text
js='/*! '+get(path.join(web,'node_modules/three/LICENSE'))+' */\n'+js
const html=get(path.join(root,'src','pieces.html')).replace('@@SCRIPT@@',()=>js.replace(/<\/script/gi,'<\\/script')).replace('@@DATA@@',()=>JSON.stringify(data).replace(/</g,'\\u003c'))
const out=path.join(root,'阶段交付','锦城雨歇·模型拆解.html')
fs.writeFileSync(out,html)
console.log('viewer',fs.statSync(out).size)
