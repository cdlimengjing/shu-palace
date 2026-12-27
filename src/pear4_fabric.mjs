import * as T from '../work/web/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../work/web/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import fs from 'node:fs'
const root='work/triposr/v4Final/',pose=JSON.parse(fs.readFileSync(root+'performance.json')),input=fs.readFileSync(root+'walk.glb')
const obj=await new GLTFLoader().parseAsync(input.buffer.slice(input.byteOffset,input.byteOffset+input.byteLength),'')
const mixer=new T.AnimationMixer(obj.scene),clip=obj.animations[0],act=mixer.clipAction(clip);act.loop=T.LoopOnce;act.clampWhenFinished=true;act.play()
const nodes={};obj.scene.traverse(o=>{if(o.isBone)nodes[o.name]=o})
const hands=[]
obj.scene.traverse(o=>{if(o.isMesh&&o.morphTargetDictionary?.['围腰 · 00']!==undefined)hands.push(o)})
hands.sort((a,b)=>a.name.localeCompare(b.name));console.log(hands.map(o=>o.name))
console.log(hands.map(o=>o.geometry.attributes.position.count));if(!hands.length)throw Error('Missing drape');let pos=new T.Vector3(),coords=[]
for(let f=0;f<144;f++){
 act.paused=false;mixer.setTime(Math.min(f/24,clip.duration-1e-5));obj.scene.updateMatrixWorld(true)
 for(let o of hands)for(let i=0;i<o.geometry.attributes.position.count;i++){
  o.getVertexPosition(i,pos).applyMatrix4(o.matrixWorld);coords.push(pos.x,pos.y,pos.z)
 }
}
fs.writeFileSync('work/triposr/v4Final/drape-three.bin',new Uint8Array(new Float32Array(coords).buffer))
