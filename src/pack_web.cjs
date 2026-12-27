// Build from project root after survey_web.py. Only local dependencies are required.
const fs=require('node:fs'), path=require('node:path'), {gzipSync,gunzipSync}=require('node:zlib')
const root=path.resolve(__dirname,'..'), web=path.join(root,'work','web')
const esbuild=require(path.join(web,'node_modules','esbuild'))
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const json=f=>JSON.parse(read(f))
const data=json('work/web/world.json')
data.cut=json('records/cut.json')
data.extra=json('records/extra_cameras.json')
data.extra=Object.fromEntries(data.cut.filter(s=>data.extra[s.key]).map(s=>[s.key,data.extra[s.key]]))
data.rear=json('records/rear.json').walks
data.site=json('records/survey.json')
data.film='锦城雨歇.mp4'
data.pictures=['1968.213_web.jpg','1962.43_web.jpg','1975.94_print.jpg'].map(f=>'data:image/jpeg;base64,'+fs.readFileSync(path.join(root,'assets/paintings',f)).toString('base64'))
for(const item of data.cut){
 const points=data.extra[item.key]
 if(points&&(points[0][0]!==item.clock||points.length!==item.end-item.start+1))throw Error('Camera time '+item.key)
}
const bin=fs.readFileSync(path.join(web,'world.bin.gz'))
if(data.nbytes!==gunzipSync(bin).length)throw Error('Incomplete buffer')
const src=esbuild.buildSync({
 entryPoints:[path.join(root,'src','atlas.js')],write:false,bundle:true,platform:'browser',format:'iife',
 nodePaths:[path.join(web,'node_modules')],target:'es2022',charset:'utf8',minify:true,legalComments:'inline'
}).outputFiles[0].text
const license=read('work/web/node_modules/three/LICENSE')
const output=read('src/atlas.html').replace('@@APP@@',()=>('/*! '+license+' */\n'+src).replace(/<\/script/gi,'<\\/script')).replace('@@DATA@@',()=>JSON.stringify(data).replace(/</g,'\\u003c')).replace('@@WORLD@@',()=>bin.toString('base64'))
const file=path.join(root,'蜀王府·空间导览.html')
fs.writeFileSync(file,output)
console.log(file,fs.statSync(file).size,'bytes',data.cut.length,'shots',data.parts.length,'groups',data.draw,'triangles')
