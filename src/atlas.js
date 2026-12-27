import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {survey} from './terrain'
import {stops,pins} from './places'
import {printMap} from './map'
const $=id=>document.getElementById(id),one=sel=>document.querySelector(sel)
const V=T.Vector3,vec=pos=>new V(...pos),U=new V(0,0,1)
const {sin,cos,min,max,atan2,abs,PI,round,floor}=Math
const limit=(x,l,h)=>max(l,min(h,x))
const small=()=>innerWidth<=720
const data=JSON.parse($('data').textContent),cut=data.cut
const sync=(p,t)=>{
 if(!p||!p.length)return null
 if(t<=p[0][0])return p[0]
 if(t>=p.at(-1)[0])return p.at(-1)
 let i=0,j=p.length-1
 while(j-i>1){let k=(i+j)>>1;if(p[k][0]<=t)i=k;else j=k}
 const a=p[i],b=p[j],s=(t-a[0])/(b[0]-a[0])
 return a.map((v,k)=>v+s*(b[k]-v))
}
for(const item of cut){
 item.points=data.extra[item.key]||data.cameras.filter(([t])=>t>=item.clock&&t<=item.clock+item.end-item.start)
}
const indexAt=f=>cut.findIndex(e=>f<=e.end)
const time=f=>[floor((f-1)/1440),floor((f-1)/24)%60,(f-1)%24].map(x=>String(x).padStart(2,'0')).join(':')
const progress=(amount,msg)=>{one('progress').value=amount;$('phase').textContent=msg}
let toast
function say(text){clearTimeout(toast);$('notice').textContent=text;$('notice').hidden=false;toast=setTimeout(()=>$('notice').hidden=true,3300)}
function makePaths(){
 const group=new T.Group(),staticLines=[],dots=[]
 const traceList=data.tracks.map(([label,job,prop,steps])=>({label,job,steps}))
 for(const [x,y,dx,dy] of data.rear)traceList.push({label:'内廷远行',job:'rear',steps:[[1249,x,y,0],[1442,x+dx,y+dy,0]]})
 for(const track of traceList){
  const path=track.steps.map(([t,x,y,z])=>new V(x,y,z+.16))
  const col=track.job==='rear'?0xf4cf81:0xe98354
  const shape=new T.BufferGeometry().setFromPoints(path)
  const line=new T.Line(shape,new T.LineBasicMaterial({color:col,transparent:true,opacity:.84,depthTest:false,depthWrite:false}))
  line.frustumCulled=false;line.renderOrder=22;staticLines.push(line);group.add(line)
  const ball=new T.Mesh(new T.SphereGeometry(1,8,6),new T.MeshBasicMaterial({color:col,depthTest:false,depthWrite:false,transparent:true,opacity:.94}))
  ball.renderOrder=23;group.add(ball);dots.push(ball)
 }
 function position(t,r,fixed){
  for(let i=0;i<traceList.length;i++){
   const pts=traceList[i].steps,a=pts[0][0],b=pts.at(-1)[0]
   const visible=!fixed||a<=t&&b>=t
   dots[i].visible=staticLines[i].visible=visible
   if(!visible)continue
   const [,x,y,z]=sync(pts,fixed?t:a+(t%(b-a+1)))
   dots[i].position.set(x,y,z+1.19)
   dots[i].scale.setScalar(limit(r*.0026,.045,1.15))
  }
 }
 return {group,position}
}
function movie(){
 let where=0
 const v=$('movie'),dialog=$('screen')
 function show(t){
  where=t
  $('caption').textContent='锦城雨歇　·　'+(where?cut[indexAt(round(where*24)+1)].label:'明代成都蜀王府')
  $('fail').hidden=true;v.hidden=false
  if(!dialog.open)dialog.showModal()
  if(!v.getAttribute('src')||v.error){v.src=data.film;v.load()}
  if(v.readyState>=1)v.currentTime=t
  v.play().catch(err=>{if(err.name!=='AbortError'&&!v.error)say('请在影片窗口中点击播放')})
 }
 v.addEventListener('loadedmetadata',()=>v.currentTime=where)
 v.addEventListener('error',()=>{v.hidden=true;$('fail').hidden=false})
 v.addEventListener('timeupdate',()=>{
  const frame=limit(floor(v.currentTime*24)+1,1,3600)
  $('caption').textContent='锦城雨歇　·　'+cut[indexAt(frame)].label+'　｜　'+time(frame)
 })
 $('closeFilm').onclick=()=>dialog.close()
 dialog.addEventListener('close',()=>v.pause())
 dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()})
 return show
}
const showFilm=movie()
$('film').onclick=()=>showFilm(0)
function createButton(parent,html,action){
 const b=document.createElement('button');b.innerHTML=html;b.onclick=action;$(parent).appendChild(b);return b
}
function failure(e){
 console.error(e);$('preloader').hidden=false;one('progress').hidden=true
 $('phase').innerText='三维导览未能启动。请在支持 WebGL 2 的新版 Chrome 或 Edge 中打开。\n'+e.message
}
async function start(){
 const host=$('viewport'),renderer=new T.WebGLRenderer({antialias:true,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false
 renderer.setPixelRatio(min(1.65,devicePixelRatio))
 renderer.outputColorSpace=T.SRGBColorSpace
 host.appendChild(renderer.domElement)
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(46,1,.1,6700)
 cam.up.copy(U);cam.position.set(362,-925,852)
 cam.updateProjectionMatrix()
 const controls=new OrbitControls(cam,renderer.domElement),target=controls.target
 controls.maxPolarAngle=PI*.497;controls.minPolarAngle=.001;controls.maxDistance=2400;controls.minDistance=.27
 controls.screenSpacePanning=false;controls.zoomToCursor=true;controls.enableDamping=false;controls.rotateSpeed=.58
 controls.zoomSpeed=.92;controls.panSpeed=.72
 target.set(0,57,4);controls.update()
 let state={place:true,tree:true,stream:false,route:false}
 let slot=0,chapter=-1,f=1,playing=false,anchor=0,base=1,tween=null,tab='geo',moving=false
 let dirty=true,settle=0,shifting=false,rendered=0,ready=false,needPins=false,lastActivity=0
 const paths=makePaths();scene.add(paths.group)
 const svg=$('needle'),playingIcon=$('runIcon')
 let terrain
 const redraw=(stable=false)=>{dirty=true;if(stable)settle=performance.now()+160}
 function pause(){
  playing=false;playingIcon.setAttribute('d','M6 4v16l14-8z');redraw(true)
 }
 function engage(){
  if(f>=3600)goFrame(1)
  playing=true;base=f;anchor=performance.now();playingIcon.setAttribute('d','M8 5v14M16 5v14')
  redraw()
 }
 function compact(v){
  $('app').classList.toggle('closed',v)
  $('switch').setAttribute('aria-expanded',String(!v))
  document.querySelector('aside').inert=v
  redraw(true)
 }
 function nav(key){
  tab=key
  for(const btn of document.querySelectorAll('[data-tab]')){
   const active=btn.dataset.tab===key
   btn.classList.toggle('active',active);btn.setAttribute('aria-pressed',String(active))
   $(btn.dataset.tab).hidden=!active
  }
  if(key==='geo'&&chapter>=0)leave(false)
 }
 for(const btn of document.querySelectorAll('[data-tab]'))btn.onclick=()=>nav(btn.dataset.tab)
 const sights=stops.map((stop,i)=>createButton('sights','<span>0'+(i+1)+'</span>'+stop[0],()=>select(i)))
 const shotButtons=cut.map((item,i)=>createButton('shotlist','<span>'+String(i+1).padStart(2,'0')+'</span><b>'+item.label+'</b><div class="time">'+item.timecode+'</div>',()=>chooseShot(i)))
 const labels=pins.map(([text,x,y,z,idx,guess],i)=>{
  const b=createButton('pins',text,()=>location(i))
  b.className='pin'+(guess?' hyp':'');b.hidden=true
  b.title=guess?'推演地点 · 查看附近':'查看附近'
  return {b,p:new V(x,y,z),idx,width:24+text.length*13}
 })
 function setFov(degree){
  cam.fov=degree
  cam.updateProjectionMatrix()
 }
 function drawLabels(){
  const w=host.clientWidth,h=host.clientHeight
  const rects=[[0,0,min(w,366),83],[w-106,0,w,123],[w-99,h-291,w,h],[0,h-80,w,h]]
  const dir=cam.getWorldDirection(new V())
  const available=state.place&&chapter<0&&cam.position.z>13
  for(let i=0;i<labels.length;i++){
   const {b,p,idx,width}=labels[i]
   if(!available||(i>12&&target.distanceTo(cam.position)>800)||(cam.position.z<80&&p.distanceTo(target)>147)||(target.distanceTo(cam.position)<485&&p.distanceTo(target)>315)||cam.position.distanceTo(p)>2650||p.clone().sub(cam.position).dot(dir)<0){b.hidden=true;continue}
   const q=p.clone().project(cam)
   const x=(.5+.5*q.x)*w,y=(.5-.5*q.y)*h-16
   const l=x-width*.5,r=x+width*.5,t=y-32,u=y+13
   let skip=q.z>1||q.z< -1||l<8||r>w-8||t<12||u>h-5||rects.some(([x1,y1,x2,y2])=>l<x2+4&&r>x1-4&&t<y2&&u>y1)
   if(!skip){
    b.style.left=x.toFixed(2)+'px';b.style.top=y.toFixed(2)+'px'
    b.classList.toggle('chosen',slot===idx)
    rects.push([l,t,r,u])
   }
   b.hidden=skip
  }
 }
 function showText(idx){
  const [short,title,tag,copy,qual,a,b,take]=stops[idx]
  slot=idx
  $('tag').textContent=tag;$('title').textContent=title;$('copy').textContent=copy;$('qual').textContent=qual
  $('jump').textContent='沿机位看「'+cut[take-1].label+'」 →'
  $('jump').onclick=()=>chooseShot(take-1)
  sights.forEach((b,i)=>b.classList.toggle('active',i===idx))
 }
 function shift(a,b,instant=false,deg=46){
  const from=cam.position.clone(),to=vec(a),end=vec(b)
  const size=to.distanceTo(from)
  if(instant||size<.1||matchMedia('(prefers-reduced-motion: reduce)').matches){
   tween=null;cam.position.copy(to);target.copy(end);setFov(deg)
   shifting=true;controls.update();shifting=false;redraw(true);return
  }
  tween={from,to,begin:target.clone(),end,at:performance.now(),span:limit(610+.84*size,590,1350),up:min(350,size*.39),startFov:cam.fov,deg}
  redraw()
 }
 function homePose(){
  const pivot=vec(stops[0][6]),k=max(.89,min(2.01,1.255/cam.aspect))
  return vec(stops[0][5]).sub(pivot).multiplyScalar(k).add(pivot).toArray()
 }
 function select(idx,instant=false){
  if(chapter>=0)leave(false)
  nav('geo');showText(idx)
  if(small())compact(true)
  const a=idx===0?homePose():stops[idx][5],b=stops[idx][6]
  shift(a,b,instant,idx===5?33:46)
  redraw(true)
 }
 function location(i){
  const [label,x,y,z,id]=pins[i]
  nav('geo');showText(id)
  if(small())compact(true)
  const scale=id===2?1.3:id===1?.86:1
  shift([x+74*scale,y-116*scale,84*scale+z],[x,y,z*.56])
 }
 function leave(home=true){
  pause();controls.enabled=true;chapter=-1
  $('transport').hidden=true;$('tips').hidden=false;$('mapTool').hidden=false
  shotButtons.forEach(b=>b.classList.remove('active'))
  if(home){select(slot,true);return}
  if(cam.position.z<0){cam.position.z=2;target.z=.9}
  setFov(46);redraw(true)
 }
 function goFrame(value,scroll=false){
  f=limit(round(value),1,3600)
  const s=indexAt(f),item=cut[s]
  if(chapter!==s){
   chapter=s
   shotButtons.forEach((b,j)=>b.classList.toggle('active',j===s))
   if(scroll||playing)shotButtons[s].scrollIntoView({block:'nearest'})
  }
  const t=f-item.start+item.clock
  const [,x,y,z,dx,dy,dz,lens,focus]=sync(item.points,t)
  cam.position.set(x,y,z);target.copy(cam.position).addScaledVector(new V(dx,dy,dz),limit(focus,1,1450))
  cam.lookAt(target)
  setFov(360/PI*Math.atan(18/lens/cam.aspect))
  $('take').textContent=String(s+1).padStart(2,'0')+'　'+item.label
  $('locate').textContent=time(f)
  $('cursor').value=f;redraw(!playing)
 }
 function chooseShot(i){
  tween=null;pause();controls.enabled=false;nav('chapter')
  $('transport').hidden=false;$('tips').hidden=true;$('mapTool').hidden=true
  if(small())compact(true)
  goFrame(cut[i].start,true)
 }
 function poseNorth(){
  if(chapter>=0)leave(false)
  nav('geo');showText(0)
  const d=max(1480,1280/cam.aspect)
  shift([0,112-d*.003,d],[0,112,0],false,48)
 }
 function zoom(k){
  if(chapter>=0)leave(false)
  tween=null
  cam.position.sub(target).multiplyScalar(k).add(target)
  controls.update();redraw(true)
 }
 function fit(){
  const w=host.clientWidth,h=host.clientHeight
  if(w<1||h<1)return
  renderer.setSize(w,h,false)
  cam.aspect=w/h;cam.updateProjectionMatrix()
  if(chapter>=0)goFrame(f)
  redraw(true)
 }
 function layer(key,change){
  if(change)state[key]=!state[key]
  $(key).classList.toggle('on',state[key]);$(key).setAttribute('aria-pressed',String(state[key]))
  if(key==='route'&&state.route)say('橙点为近景角色，黄点为后寝远行。自由视角下各路径循环演示。')
  redraw(true)
 }
 for(const key of Object.keys(state)){layer(key,false);$(key).onclick=()=>layer(key,true)}
 $('home').onclick=()=>select(0)
 $('switch').onclick=()=>compact(!$('app').classList.contains('closed'))
 $('plus').onclick=()=>zoom(.738);$('minus').onclick=()=>zoom(1.36)
 $('compass').onclick=poseNorth
 $('cursor').oninput=e=>{pause();goFrame(+e.target.value,true)}
 $('run').onclick=()=>playing?pause():engage()
 $('escape').onclick=()=>leave()
 $('see').onclick=()=>{pause();showFilm((cut[chapter].start-1)/24)}
 $('film').onclick=()=>{pause();showFilm(0)}
 $('mapTool').onclick=()=>{
  if(!ready)return
  tween=null
  try{printMap(renderer,scene,terrain,paths.group);say('已生成带地名和比例尺的北向总图')}
  catch(e){say('未能生成总图，请重试');console.error(e)}
  redraw(true)
 }
 host.addEventListener('dblclick',e=>{
  if(chapter>=0)return
  const rect=host.getBoundingClientRect(),ray=new T.Raycaster()
  ray.setFromCamera(new T.Vector2((e.clientX-rect.left)*2/rect.width-1,1-(e.clientY-rect.top)*2/rect.height),cam)
  const hit=ray.ray.intersectPlane(new T.Plane(U,0),new V())
  if(!hit||abs(hit.x)>870||abs(hit.y)>922)return
  const diff=cam.position.clone().sub(target).multiplyScalar(.48)
  if(diff.z<3)diff.z=3
  shift(hit.clone().add(diff).toArray(),hit.toArray())
 })
 controls.addEventListener('start',()=>{tween=null;moving=true;redraw()})
 controls.addEventListener('end',()=>{moving=false;redraw(true)})
 controls.addEventListener('change',()=>{if(!shifting)redraw(true)})
 document.addEventListener('keydown',e=>{
  if($('screen').open||e.altKey||e.ctrlKey||e.metaKey)return
  if(e.key==='Escape'&&chapter>=0)leave()
  if(e.target.closest('input,button,a'))return
  if(e.key===' '&&chapter>=0){e.preventDefault();$('run').click()}
  if(e.key==='Home')select(0)
  if(e.key==='ArrowRight'&&chapter>=0)chooseShot(min(chapter+1,29))
  if(e.key==='ArrowLeft'&&chapter>=0)chooseShot(max(0,chapter-1))
 })
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
 function draw(now,stable){
  const d=target.distanceTo(cam.position)
  if(chapter<0&&!tween&&cam.position.z<.13)cam.position.z=.13
  cam.near=limit(d*.006,.027,12)
  if(chapter>=0&&cam.position.z<20)cam.near=.038
  cam.far=d<50?2090:6700
  cam.updateProjectionMatrix();cam.updateMatrixWorld()
  const v=cam.getWorldDirection(new V())
  svg.setAttribute('transform','rotate('+atan2(-v.x,v.y)*180/PI+')')
  paths.group.visible=state.route
  if(state.route){
   const ts=chapter>=0?f-cut[chapter].start+cut[chapter].clock:now*.024
   paths.position(ts,d,chapter>=0)
  }
  terrain.u.tim.value=chapter>=0?(f-1)/24:now*.001
  terrain.choose(cam,target,renderer,state,stable)
  renderer.render(scene,cam)
  drawLabels();rendered=now;dirty=false
 }
 function update(now){
  if(tween){
   const {at,span,from,to,up,begin,end,deg,startFov}=tween
   const a=limit((now-at)/span,0,1),t=a*a*(3-2*a)
   cam.position.lerpVectors(from,to,t);cam.position.z+=up*sin(t*PI)
   target.lerpVectors(begin,end,t);cam.lookAt(target);setFov(deg*t+startFov*(1-t))
   if(a>=1){tween=null;shifting=true;controls.update();shifting=false}
   redraw(true)
  }
  if(playing){
   goFrame(base+(now-anchor)*.024)
   if(f>=3600)pause()
  }
  if(settle&&now>=settle){settle=0;dirty=true}
  const idleWater=chapter<0&&cam.position.z<76&&(abs(cam.position.y+222)<119||target.y>198)&&!matchMedia('(prefers-reduced-motion: reduce)').matches
  if(!$('screen').open&&(dirty||((idleWater||state.route&&chapter<0)&&now-rendered>85)))draw(now,!tween&&!moving&&!playing)
  requestAnimationFrame(update)
 }
 compact(small());new ResizeObserver(fit).observe(host);fit()
 select(0,true);redraw()
 terrain=await survey(data,scene,progress)
 progress(95,'正在投射檐影')
 draw(performance.now(),true);$('preloader').hidden=true;ready=true
 renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();say('显卡上下文中断，请重新载入本页')})
 document.body.dataset.ready='yes'
 requestAnimationFrame(update)
}
start().catch(failure)
