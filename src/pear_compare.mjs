import * as T from '../work/web/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../work/web/node_modules/three/examples/jsm/loaders/GLTFLoader.js'
import fs from 'node:fs'
const root='work/triposr/streetFinal/',pose=JSON.parse(fs.readFileSync(root+'performance.json')),input=fs.readFileSync(root+'walk.glb')
const obj=await new GLTFLoader().parseAsync(input.buffer.slice(input.byteOffset,input.byteOffset+input.byteLength),'')
const mixer=new T.AnimationMixer(obj.scene),clip=obj.animations[0],act=mixer.clipAction(clip);act.loop=T.LoopOnce;act.clampWhenFinished=true;act.play()
const nodes={};obj.scene.traverse(o=>{if(o.isBone)nodes[o.name]=o})
let max=0,problems=[],bones=0
for(let f=0;f<144;f++){
 mixer.setTime(Math.min(f/24,clip.duration-1e-5));obj.scene.updateMatrixWorld(true)
 for(const [name,pts]of Object.entries(pose[f])){
  let n=nodes[name.replace('.','')];if(!n)throw Error(name+' / '+Object.keys(nodes))
  let p=new T.Vector3(...pts[0])
  let d=1000*n.getWorldPosition(new T.Vector3()).distanceTo(new T.Vector3(p.x,p.z,-p.y))
  max=Math.max(max,d);bones++
  if(d>.15)problems.push([f+1,name,d])
 }
}
let info={clipSeconds:clip.duration,frames:pose.length,bonePositions:bones,maxDifferenceMM:max,mismatches:problems.length,examples:problems.slice(0,5)}
fs.writeFileSync(root+'glb-audit.json',JSON.stringify(info,null,2))
console.log(info)
