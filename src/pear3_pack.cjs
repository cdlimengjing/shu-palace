const fs=require('node:fs'),path=require('node:path')
const web=path.resolve('work/web'),build=require(path.join(web,'node_modules/esbuild'))
const read=x=>fs.readFileSync(x,'utf8').replace(/^\uFEFF/,'')
const dir='work/triposr/v3Final/'
const packet={oldPose:JSON.parse(read('work/triposr/v2Final/performance.json')),walk:fs.readFileSync(dir+'walk.glb').toString('base64'),prior:fs.readFileSync('work/triposr/v2Final/walk.glb').toString('base64'),pose:JSON.parse(read(dir+'performance.json')),steps:[]}
for(const row of JSON.parse(read(dir+'track.json'))){
 if(row.frame>0&&row.frame<=144&&row.swing===0&&row.event>=0&&!packet.steps.some(p=>p.event===row.event))packet.steps.push(row)
}
packet.photos={}
for(const tag of ['neutral','quarter','profile','greet'])packet.photos[tag]=['v2Final','v3Final'].map(t=>'data:image/jpeg;base64,'+fs.readFileSync('work/triposr/'+t+'/'+tag+'.jpg').toString('base64'))
const app=build.buildSync({entryPoints:['src/pear3_view.js'],write:false,bundle:true,format:'iife',minify:true,nodePaths:[path.join(web,'node_modules')]}).outputFiles[0].text
const license=read(path.join(web,'node_modules/three/LICENSE'))+'\n'+read('work/triposr/TripoSR-main/LICENSE')+'\nWBDS 31C + 31S / Claudiane Fukuchi, Reginaldo Fukuchi, Marcos Duarte. Adapted from https://doi.org/10.6084/m9.figshare.5722711.v6 (CC BY 4.0) https://creativecommons.org/licenses/by/4.0/'
fs.writeFileSync('阶段交付/人物试镜·梨摊/第三版·角色与步态/两版对照.html',read('src/pear3_view.html').replace('PAYLOAD',()=>JSON.stringify(packet)).replace('<script>APP</script>',()=>'<script>'+app+'</script>')+'\n<!--'+license+'-->')
