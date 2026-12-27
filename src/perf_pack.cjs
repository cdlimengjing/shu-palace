const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib')
const root=path.resolve(__dirname,'..'),web=path.join(root,'work/web/node_modules'),out=path.join(root,'阶段交付','锦城雨歇·完整版','檐前滴水·三维细看.html')
const esbuild=require(path.join(web,'esbuild'))
const read=p=>fs.readFileSync(p,'utf8')
let js=esbuild.buildSync({entryPoints:[path.join(root,'src/perf_tile.js')],bundle:true,format:'iife',platform:'browser',nodePaths:[web],target:'es2022',write:false,charset:'utf8',minify:true,legalComments:'inline'}).outputFiles[0].text
js='/*! '+read(path.join(web,'three/LICENSE'))+' */\n'+js
const raw=fs.readFileSync(path.join(root,'work/performance/ceramic.f32'))
if(raw.readInt32LE()!==12||raw.length!==7094320)throw Error('Unrecognised tile data: '+raw.length)
const compressed=zlib.gzipSync(raw,{level:9}).toString('base64')
const page=read(path.join(root,'src/perf_tile.html')).replace('@@DATA@@',()=>compressed).replace('@@SCRIPT@@',()=>js.replace(/<\/script/gi,'<\\/script'))
fs.writeFileSync(out,page)
console.log(path.basename(out),fs.statSync(out).size)
