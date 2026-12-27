import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=n=>document.getElementById(n),V=T.Vector3,space=$('space'),scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.012,70)
const renderer=new T.WebGLRenderer({antialias:true,alpha:true})
space.prepend(renderer.domElement)
renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.8))
const controls=new OrbitControls(camera,renderer.domElement)
controls.minDistance=.36;controls.maxDistance=10;controls.maxPolarAngle=Math.PI*.64
function size(){let w=space.clientWidth,h=space.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)}
new ResizeObserver(size).observe(space);size()
const loader=new GLTFLoader()
function glb(x){let raw=atob(packet[x]),u=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u[i]=raw.charCodeAt(i);return loader.parseAsync(u.buffer,'')}
function sun(x,y,z,c,p){let l=new T.DirectionalLight(c,p);l.position.set(x,y,z);scene.add(l)}
sun(-3,4,3,0xffe6cc,2.1);sun(3,3,-3,0xfff0cf,2.34);sun(2,2,4,0xc4e4ff,.92)
scene.add(new T.HemisphereLight(0xfff6eb,0xd1b7a3,1.05))
const grid=new T.GridHelper(12,48,0xadada1,0x899484);grid.material.transparent=true;grid.material.opacity=.135;scene.add(grid)
const paths=new T.Group();scene.add(paths)
let mode='walk',frame=56,playing=false,rate=1,clock=0,old=new V(),follow=true
const hips=packet.pose.map(x=>v(x.Hips[0]))
function v(p){return new V(p[0],p[2]-.04,-p[1])}
function focus(i){let p=hips[i-1].clone();p.y=.86;return p}
const line=new T.CatmullRomCurve3(hips.filter((p,i)=>i%6===0&&i<122).map(p=>new V(p.x,.006,p.z)))
paths.add(new T.Mesh(new T.TubeGeometry(line,88,.004,6,false),new T.MeshBasicMaterial({color:0xcfa871})))
let marks=[]
for(let p of packet.steps){
 let geo=new T.CapsuleGeometry(.048,.132,5,14);geo.rotateX(Math.PI*.5)
 let m=new T.Mesh(geo,new T.MeshBasicMaterial({color:p.side<0?0xf9c687:0x84c8be,transparent:true,opacity:.46}))
 m.scale.y=.035;m.position.set(p.x+.049*Math.sin(p.yaw),.006,-p.y+.049*Math.cos(p.yaw));m.rotation.y=p.yaw
 paths.add(m);marks.push([p.frame,m])
}
function dot(c,r){return new T.Mesh(new T.SphereGeometry(r,14,9),new T.MeshStandardMaterial({color:c,roughness:.65}))}
const joints=new T.Group;scene.add(joints)
let sticks=[]
for(const n of Object.keys(packet.pose[0])){
 let c=n.endsWith('.R')?0xf5bd77:n.endsWith('.L')?0x79c6be:0xf3edda
 let a=dot(c,.034),z=dot(c,.024),s=new T.Mesh(new T.CylinderGeometry(.013,.019,1,10),new T.MeshStandardMaterial({color:c}))
 if(n==='Head'){z.scale.set(3.8,5.1,4.2)}
 joints.add(a,z,s);sticks.push([n,a,z,s])
}
const mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.89,metalness:0,side:T.DoubleSide})
async function run(){
 const [g,r]=await Promise.all([glb('walk'),glb('raw')])
 const actor=g.scene,raw=r.scene
 for(const x of [actor,raw])x.traverse(o=>{if(o.isMesh){o.material=mat;o.frustumCulled=false;if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals()}})
 actor.position.y=-.04
 const box=new T.Box3().setFromObject(raw),c=box.getCenter(new V()),k=1.74/(box.max.y-box.min.y)
 raw.scale.setScalar(k);raw.position.set(-k*c.x,-k*box.min.y,-k*c.z)
 scene.add(actor,raw)
 const mixer=new T.AnimationMixer(actor),clip=g.animations[0],action=mixer.clipAction(clip)
 action.loop=T.LoopOnce;action.clampWhenFinished=true;action.play()
 function drawFrame(f){
  frame=Math.max(1,Math.min(144,Math.round(f)));let target=focus(frame)
  if(follow&&mode!='raw'){camera.position.add(target.clone().sub(old));controls.target.add(target.clone().sub(old))}
  old.copy(target)
  action.paused=false;mixer.setTime(Math.min(clip.duration-.00001,(frame-1)/24))
  for(let [n,a,z,s]of sticks){
   let [p,q]=packet.pose[frame-1][n].map(v)
   a.position.copy(p);z.position.copy(q);s.position.lerpVectors(p,q,.5);s.scale.y=p.distanceTo(q)
   s.quaternion.setFromUnitVectors(new V(0,1,0),q.sub(p).normalize())
  }
  for(const [f,m]of marks)m.material.opacity=f<=frame?.57:.14
  $('time').value=frame;$('count').textContent=String(frame).padStart(3,'0')+' / 144'
 }
 function reset(top=false){
  follow=!top;const f=mode==='raw'?new V(0,.87,0):focus(frame);old.copy(f)
  if(top&&mode!=='raw')f.set(-.37,.47,.03)
  const dist=Math.max(3.94,1.64/camera.aspect)
  controls.target.copy(f);camera.position.copy(f).add(top?new V(.0001,Math.max(5.2,8.05/camera.aspect+1.12),.04):new V(.54,.42,dist));controls.update()
 }
 function play(b){playing=b&&mode!=='raw';clock=(frame-1)/24;$('play').textContent=playing?'Ⅱ':'▶'}
 function change(m){
  mode=m;let src=m==='raw';play(false)
  actor.visible=m==='walk';joints.visible=m==='bone';raw.visible=src
  for(const id of ['walk','bone','raw'])$(id).classList.toggle('on',m===id)
  for(const el of document.querySelectorAll('footer button,footer input,#path,#marks button'))el.disabled=src
  paths.visible=!src&&$('path').classList.contains('on')
  $('label').textContent=src?'原始网格　/　104,404 个三角面':m==='walk'?'实时模型　/　约 3.4 米':'15 根骨骼　/　橙右 · 青左'
  $('info').textContent=src?'同一张全身图经本机 TripoSR 重建。保留了原模的连指与面部误差，方便对照。':m==='walk'?'拖动查看衣摆和双手。这里省略了发丝与布料细纹，片场效果请看视频。':'由 Blender 逐帧读取关节位置。曲线为骨盆水平轨迹，色块为左右脚支撑位置。'
  reset();drawFrame(frame);if(src)$('count').textContent='静态原模'
 }
 for(let m of ['walk','bone','raw'])$(m).onclick=()=>change(m)
 $('time').oninput=e=>{play(false);drawFrame(+e.target.value)}
 $('home').onclick=()=>reset();$('top').onclick=()=>reset(true)
 $('path').onclick=()=>paths.visible=$('path').classList.toggle('on')
 $('prev').onclick=()=>{play(false);drawFrame(frame-1)};$('next').onclick=()=>{play(false);drawFrame(frame+1)}
 $('speed').onclick=()=>{rate=rate===1?.5:rate===.5?.25:1;$('speed').textContent=rate+'×'}
 $('play').onclick=()=>play(!playing)
 document.querySelectorAll('[data-f]').forEach(e=>e.onclick=()=>{play(false);drawFrame(+e.dataset.f)})
 document.addEventListener('keydown',e=>{if(e.code==='Space'&&mode!=='raw'&&e.target.tagName!=='BUTTON'){e.preventDefault();play(!playing)}})
 change('walk')
 let prev=performance.now()
 function loop(t){let dt=Math.min(.25,(t-prev)*.001);prev=t;if(playing){clock=(clock+dt*rate)%6;let f=Math.floor(clock*24)+1;if(frame!==f)drawFrame(f)}controls.update();renderer.render(scene,camera);requestAnimationFrame(loop)}
 loop(prev);document.body.dataset.ready='yes'
}
run().catch(e=>{$('error').textContent=String(e);console.error(e)})

