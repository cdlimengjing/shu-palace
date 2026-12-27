import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=n=>document.getElementById(n),V=T.Vector3,space=$('space'),scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.012,70)
const renderer=new T.WebGLRenderer({antialias:true,alpha:true})
space.prepend(renderer.domElement)
renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.8))
const controls=new OrbitControls(camera,renderer.domElement)
controls.minDistance=.36;controls.maxDistance=10;controls.maxPolarAngle=Math.PI*.64
let dirty=true;controls.addEventListener("change",()=>{dirty=true});function size(){dirty=true;let w=space.clientWidth,h=space.clientHeight;camera.aspect=w/h*(mode==="pair"?.5:1);camera.updateProjectionMatrix();renderer.setSize(w,h,false)}
new ResizeObserver(size).observe(space)
const loader=new GLTFLoader()
function glb(x){let raw=atob(packet[x]),u=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)u[i]=raw.charCodeAt(i);return loader.parseAsync(u.buffer,'')}
function sun(x,y,z,c,p){let l=new T.DirectionalLight(c,p);l.position.set(x,y,z);scene.add(l)}
sun(-3,4,3,0xffe6cc,2.1);sun(3,3,-3,0xfff0cf,2.34);sun(2,2,4,0xc4e4ff,.92)
scene.add(new T.HemisphereLight(0xfff6eb,0xd1b7a3,1.05))
const grid=new T.GridHelper(12,48,0xadada1,0x899484);grid.material.transparent=true;grid.material.opacity=.135;scene.add(grid)
const paths=new T.Group();scene.add(paths)
let detail=false,showHands=false
const recent=[]
function trails(){
 let group=new T.Group()
 for(let hand of ['R','L']){
  const col=hand==='R'?0xffc279:0x78dfd7
  for(let n=0;n<12;n++){
   const point=new T.Mesh(new T.SphereGeometry(.011*(1-n*.042),9,7),new T.MeshBasicMaterial({color:col,transparent:true,opacity:.91*(1-n/13),depthTest:false,depthWrite:false}))
   point.renderOrder=10;group.add(point);recent.push([point,hand,n,group])
  }
 }
 scene.add(group);group.visible=false;return group
}
const trailsV4=trails(),trailsV3=trails()
let mode='pair',frame=14,playing=false,rate=1,clock=0,old=new V(),follow=true
const hips=packet.pose.map(x=>v(x.Hips[0]))
function v(p){return new V(p[0],p[2]-.04,-p[1])}
function focus(i){let p=hips[i-1].clone();p.y=detail?1.21:.86;if(detail)p.x-=.109*Math.max(0,Math.min(1,(i-90)/23));return p}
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
 const [g,r]=await Promise.all([glb('walk'),glb('prior')])
 const actor=g.scene,raw=r.scene
 for(const x of [actor,raw])x.traverse(o=>{if(o.isMesh){o.material=mat;o.frustumCulled=false;if(!o.geometry.attributes.normal)o.geometry.computeVertexNormals()}})
 actor.position.y=-.04
 raw.position.y=-.04
 let fabric,eyes=[]
 actor.traverse(o=>{if(o.isMesh&&o.name.includes('围腰'))fabric=o;if(o.isMesh&&o.name.includes('眸'))eyes.push(o)})
 if(!fabric||eyes.length!==2)throw Error('人物缺少眼球或围布')
 const meshMat=new T.MeshBasicMaterial({wireframe:true,color:0xebd2a3,transparent:true,opacity:.91,side:T.DoubleSide})
 const wire=new T.Mesh(fabric.geometry,meshMat)
 wire.morphTargetInfluences=fabric.morphTargetInfluences;wire.frustumCulled=false;wire.visible=false
 fabric.add(wire);meshMat.depthWrite=false
 let gaze=new T.Group();scene.add(gaze)
 const pointers=eyes.map(o=>{
  const arrow=new T.ArrowHelper(new V(0,0,1),new V(),.42,0xfad192,.025,.014)
  gaze.add(arrow);return arrow
 })
 let showGaze=false
 const prevMixer=new T.AnimationMixer(raw),prevAction=prevMixer.clipAction(r.animations[0])
 prevAction.loop=T.LoopOnce;prevAction.clampWhenFinished=true;prevAction.play()
 scene.add(actor,raw)
 const mixer=new T.AnimationMixer(actor),clip=g.animations[0],action=mixer.clipAction(clip)
 action.loop=T.LoopOnce;action.clampWhenFinished=true;action.play()
 function drawFrame(f){dirty=true;
  frame=Math.max(1,Math.min(144,Math.round(f)));let target=focus(frame)
  if(follow&&mode!='face'){camera.position.add(target.clone().sub(old));controls.target.add(target.clone().sub(old))}
  old.copy(target)
  prevAction.paused=false;prevMixer.setTime(Math.min(clip.duration-.00001,(frame-1)/24))
  action.paused=false;mixer.setTime(Math.min(clip.duration-.00001,(frame-1)/24))
  actor.updateMatrixWorld(true)
  for(const [i,o]of eyes.entries()){
   const p=o.getWorldPosition(new V()),dir=new V(0,0,1).applyQuaternion(o.getWorldQuaternion(new T.Quaternion()))
   pointers[i].position.copy(p.addScaledVector(dir,.019))
   pointers[i].setDirection(dir.normalize())
  }
  for(let [n,a,z,s]of sticks){
   let [p,q]=packet.pose[frame-1][n].map(v)
   a.position.copy(p);z.position.copy(q);s.position.lerpVectors(p,q,.5);s.scale.y=p.distanceTo(q)
   s.quaternion.setFromUnitVectors(new V(0,1,0),q.sub(p).normalize())
  }
  for(const [point,hand,n,owner]of recent){
   const list=owner===trailsV4?packet.pose:packet.oldPose
   point.visible=frame>n
   if(point.visible)point.position.copy(v(list[frame-n-1]['Hand.'+hand][0]))
  }
  for(const [f,m]of marks)m.material.opacity=f<=frame?.57:.14
  $('time').value=frame;$('count').textContent=String(frame).padStart(3,'0')+' / 144'
 }
 function reset(top=false){
  follow=!top;const f=mode==='face'?new V(0,.87,0):focus(frame);old.copy(f)
  if(top&&mode!=='face')f.set(-.37,.47,.03)
  const dist=detail?Math.max(2.255,2.33/camera.aspect):Math.max(3.94,2.24/camera.aspect)
  controls.target.copy(f);camera.position.copy(f).add(top?new V(.0001,Math.max(5.2,8.45/camera.aspect+1.18),.04):new V(detail?.13:.54,detail?.12:.42,dist));controls.update()
 }
 function play(b){playing=b&&mode!=='face';clock=(frame-1)/24;$('play').textContent=playing?'Ⅱ':'▶'}
 function angle(s){
  $('oldface').src=packet.photos[s][0];$('newface').src=packet.photos[s][1]
  document.querySelectorAll('[data-angle]').forEach(x=>x.classList.toggle('on',x.dataset.angle===s))
 }
 function change(m){
  mode=m;let pics=m==='face';play(false);size()
  actor.visible=m==='walk'||m==='pair';joints.visible=m==='bone';raw.visible=false
  for(const id of ['pair','face','walk','bone'])$(id).classList.toggle('on',m===id)
  for(const id of ['aTag','bTag'])$(id).hidden=m!=='pair'&&!pics
  $('divider').hidden=m!=='pair'
  $('portraits').style.display=pics?'grid':'none'
  $('angles').style.display=pics?'flex':'none'
  document.querySelector('footer').style.display=pics?'none':'flex'
  $('path').hidden=pics||m==='pair';$('top').hidden=pics||m==='pair';$('home').hidden=pics
  $('tip').hidden=pics
  $('probe').hidden=pics||m==='bone';$('aim').hidden=pics
  $('hand').hidden=pics;$('detail').hidden=pics
  $('tip').textContent=showHands?'过去半秒的腕部位置　·　橙为右手，青为左手':'拖动旋转　·　滚轮缩放　·　右键平移'
  paths.visible=!pics&&m!=='pair'&&$('path').classList.contains('on')
  $('label').textContent=({pair:'同步播放　/　第三版与第四版',face:'左右拖动中线　/　同光位 · 同焦距',walk:'第四版　/　约 3.4 米',bone:'20 根骨骼　/　橙右 · 青左'})[m]
  $('info').textContent=({pair:'第四版可显示围布网格和双眼方向。旋转至侧面再看转身和落脚。实时材质简化，光影以影片为准。',face:'同一角色在固定光线下的近景。切换下方角度，拖动中线比较颧骨、下颌与嘴角。',walk:'「布面」显示围布模拟网格，「视线」显示眼球朝向。按轨迹键可以显示足印。',bone:'曲线为骨盆水平轨迹，色块为左右脚支撑位置。按俯视键查看整段路线。'})[m]
  if(m==='bone'&&!paths.visible){paths.visible=true;$('path').classList.add('on')}
  if(pics){$('wipe').value=50;$('wipe').oninput({target:$('wipe')});angle('neutral')}
  reset();drawFrame(frame)
 }
 $('wipe').oninput=e=>{let v=+e.target.value;$('clip').style.clipPath='inset(0 '+(100-v)+'% 0 0)';$('bar').style.left=v+'%'}
 for(let e of document.querySelectorAll('[data-angle]'))e.onclick=()=>angle(e.dataset.angle)
 for(let m of ['pair','walk','bone','face'])$(m).onclick=()=>change(m)
 $('time').oninput=e=>{play(false);drawFrame(+e.target.value)}
 $('detail').onclick=()=>{detail=!detail;$('detail').classList.toggle('on',detail);$('detail').textContent=detail?'全身':'半身';reset();drawFrame(frame)}
 $('hand').onclick=()=>{showHands=!showHands;$('hand').classList.toggle('on',showHands);dirty=true;$('tip').textContent=showHands?'过去半秒的腕部位置　·　橙为右手，青为左手':'拖动旋转　·　滚轮缩放　·　右键平移'}
 $('probe').onclick=()=>{wire.visible=!wire.visible;$('probe').classList.toggle('on',wire.visible);dirty=true}
 $('aim').onclick=()=>{showGaze=!showGaze;$('aim').classList.toggle('on',showGaze);dirty=true}
 $('home').onclick=()=>{detail=false;$('detail').classList.remove('on');$('detail').textContent='半身';reset();drawFrame(frame)};$('top').onclick=()=>reset(true)
 $('path').onclick=()=>{dirty=true;paths.visible=$('path').classList.toggle('on')}
 $('prev').onclick=()=>{play(false);drawFrame(frame-1)};$('next').onclick=()=>{play(false);drawFrame(frame+1)}
 $('speed').onclick=()=>{rate=rate===1?.5:rate===.5?.25:1;$('speed').textContent=rate+'×'}
 $('play').onclick=()=>play(!playing)
 document.querySelectorAll('[data-f]').forEach(e=>e.onclick=()=>{if(mode==='face')change('pair');play(false);drawFrame(+e.dataset.f)})
 document.addEventListener('keydown',e=>{if(e.code==='Space'&&mode!=='face'&&e.target.tagName!=='BUTTON'){e.preventDefault();play(!playing)}})
 function paint(){
  if(mode==='face')return
  const w=space.clientWidth,h=space.clientHeight
  const parts=mode==='pair'?2:1,mid=Math.floor(w/2)
  renderer.setScissorTest(true)
  for(let i=0;i<parts;i++){
   let x=i*mid,span=parts===1?w:i===0?mid:w-mid
   if(parts===2){raw.visible=i===0;actor.visible=i===1}
   trailsV3.visible=showHands&&parts===2&&i===0;trailsV4.visible=showHands&&!trailsV3.visible
   gaze.visible=showGaze&&(parts===1||i===1)
   renderer.setScissor(x,0,span,h);renderer.setViewport(x,0,span,h)
   renderer.render(scene,camera)
  }
  renderer.setScissorTest(false)
 }
 change('pair')
 let prev=performance.now()
 function loop(t){let dt=Math.min(.25,(t-prev)*.001);prev=t;if(playing){clock=(clock+dt*rate)%6;let f=Math.floor(clock*24)+1;if(frame!==f)drawFrame(f)}controls.update();if(dirty){paint();dirty=false}requestAnimationFrame(loop)}
 loop(prev);document.body.dataset.ready='yes'
}
run().catch(e=>{$('error').textContent=String(e);console.error(e)})
