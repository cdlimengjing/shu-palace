import * as T from 'three'
const $=id=>document.getElementById(id)
const info=[
 ['hall','正殿','承运殿','木　构','把柱网、斗栱与上下层屋面分开，逐层对位。','《明史》记载面阔十一间，屋架与具体尺度为推演。',-32,19,.76],
 ['eave','檐口','勾头与滴水','瓦　作','圆瓦当与尖滴水相间，沿檐口逐件排布。','瓦缘的缺口、釉痕和细小偏角随件变化。',-24,10,.79],
 ['tablet','匾额','承運殿','题　额','从右向左排字，分开制作边框、缠枝纹与字面。','题字为本次拟写，原匾样式未能确证。',-9,-6,.718],
 ['lion','石狮','桥南石狮','石　作','先定蹲姿与重心，再把鬃毛卷纹并入石雕表面。','志书记有桥南石狮，雕饰和姿态为造型推演。',28,10,.72],
 ['craft','手势','托碗落案','动　作','指腹托住碗壁，圈足触案后再松手。','逐帧校验手、碗和木案的间隙，落案在本镜第 68 帧。',155,26,.71],
 ['tree','树林','从枝干到叶冠','植　被','用 C++ 生成枝条和叶簇，再把不同树形植入场景。','这株样树含 532 条分枝。叶片按高度展开，便于观察。',28,9,.75],
 ['duck','游鸭','回池游凫','生　态','拆开覆羽、长颈与脚蹼，按入水节奏调整姿态。','七只鸭各有行进方向，划水和尾波沿同一轨迹变化。',42,8,.71]
]
const src=JSON.parse($('data').textContent)
$('data').remove()
const film=location.hash.startsWith('#film')
if(film)document.body.classList.add('film')
const area=document.querySelector('main'),canvas=$('stage'),Z=new T.Vector3(0,0,1),scene=new T.Scene()
let cam=new T.OrthographicCamera(-1,1,1,-1,.01,40),r,group,model,iw,ih,item,tile,az,el,zoom,ref,mode=2,spread=0,serial=0,ready=false,drag
const fmt=n=>String(n).padStart(2,'0')
const error=e=>{$('message').textContent='模型加载失败。请用新版 Chrome 或 Edge 打开本地文件，或播放随附视频。';window.problem=String(e);console.error(e)}
const hide=()=>{area.classList.remove('isStill');$('result').classList.remove('sel')}
const visible=()=>area.classList.contains('isStill')
const compare=()=>{if(visible()){hide();draw();return}area.classList.add('isStill');$('result').classList.add('sel')}
async function prepare(){
 r=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:film,powerPreference:'low-power'})
 r.setClearColor(0,0);r.setPixelRatio(film?1:Math.min(devicePixelRatio,1.75))
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap
 r.shadowMap.autoUpdate=false
 cam.up.copy(Z)
 const amb=new T.HemisphereLight(0xfffcf4,0x929287,1.48);amb.position.set(0,0,1);scene.add(amb)
 function sun(x,y,z,col,intensity,shadow=false){
  const l=new T.DirectionalLight(col,intensity);l.position.set(x,y,z)
  l.castShadow=shadow;scene.add(l)
  if(shadow){
   Object.assign(l.shadow.camera,{left:-1.64,right:1.64,bottom:-1.64,top:1.64,near:.1,far:14})
   l.shadow.camera.updateProjectionMatrix()
   l.shadow.mapSize.set(2048,2048);l.shadow.bias=-.00016;l.shadow.normalBias=.00155;l.shadow.radius=3
  }
  return l
 }
 sun(-3.3,-4.7,6.5,0xfff4df,1.91,true)
 sun(4.6,2.7,3,0xe0f1ff,1.48)
 sun(1,4,.6,0xfff2df,.35)
 await load(0)
 window.ready=true
}
function drop(){
 if(!group)return
 scene.remove(group)
 group.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})
}
async function load(idx){
 const rq=++serial;ready=false;hide()
 $('message').textContent=film?'':'正在展开模型…'
 item=info[idx]
 let [key,title,name,kind,a,b]=item
 document.querySelectorAll('#chapters button').forEach((c,i)=>c.classList.toggle('sel',i===idx))
 tile=src[key]
 $('name').textContent=name;$('type').textContent=kind+'　·　蜀王府'
 $('num').textContent=fmt(idx+1)+'　/　07'
 $('desc').textContent=a;$('sub').textContent=b
 $('still').src='data:image/jpeg;base64,'+tile.img
 const buf=Uint8Array.from(atob(tile.bin),x=>x.charCodeAt(0))
 const data=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 if(rq!==serial)return
 if(data.byteLength!==tile.bytes)throw Error('file size')
 drop()
 group=new T.Group();scene.add(group)
 const pieces=tile.meshes.map(m=>{
  const geo=new T.BufferGeometry(),wire=new T.BufferGeometry()
  const v=new Uint16Array(data,...m.v),p=new Float32Array(v.length)
  for(let i=0;i<v.length;i++)p[i]=m.lo[i%3]+m.span[i%3]*v[i]/65535
  const pos=new T.BufferAttribute(p,3)
  geo.setAttribute('position',pos);wire.setAttribute('position',pos)
  const ind=m.wide?Uint32Array:Uint16Array
  geo.setIndex(new T.BufferAttribute(new ind(data,...m.t),1))
  wire.setIndex(new T.BufferAttribute(new ind(data,...m.e),1))
  geo.computeVertexNormals()
  return [geo,wire]
 })
 const center=new T.Vector3().fromArray(tile.hi).add(new T.Vector3().fromArray(tile.lo)).multiplyScalar(.5)
 const scl=2/Math.max(...tile.hi.map((a,j)=>a-tile.lo[j]))
 const objects=[],palette=[0x9f4530,0x366861,0xd2a558,0x846440,0xb3afa1,0xaccdc4,0xc48c71,0x987550]
 tile.nodes.forEach((node,i)=>{
  const pair=pieces[node.g],m=new T.Matrix4().set(...node.m)
  const parent=new T.Group();parent.applyMatrix4(m)
  const trans=parent.position.sub(center).multiplyScalar(scl);parent.scale.multiplyScalar(scl)
  const ob=new T.Mesh(pair[0],new T.MeshStandardMaterial({side:T.DoubleSide,roughness:.82,metalness:.0,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1,flatShading:['hall','tablet'].includes(key)}))
  const line=new T.LineSegments(pair[1],new T.LineBasicMaterial({color:0x183e3c,transparent:true,opacity:.47,depthWrite:false}))
  const c=new T.Color(palette[node.c])
  const explode=new T.Vector3(0,0,0)
  ob.receiveShadow=ob.castShadow=true
  if(key=='hall'){
   explode.z=(node.level-1)*.26
   if(node.n.includes('重檐'))explode.z=.062
   if(node.n==='承运殿 · 十一间'){
    ob.material.onBeforeCompile=sh=>{
     sh.vertexShader='varying float plinth;\n'+sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nplinth=1.0-smoothstep(3.345,3.42,position.z);')
     sh.fragmentShader='varying float plinth;\n'+sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb=mix(diffuseColor.rgb,vec3(.454,.441,.395),plinth*smoothstep(.05,.23,diffuseColor.r-diffuseColor.g));')
    }
   }
  }
  if(key=='tablet'){explode.y=(1-node.level)*.205;if(node.level===0)c.set(0x422724)}
  if(key=='lion'){explode.z=node.level===2?.135:-.065;if(node.level===1)c.set(0x92836a)}
  if(key=='eave'){explode.x=parent.position.x*.18;explode.z=(i%2?1:-1)*.101;c.set([0x477c72,0x5d8270,0x708978][i%3])}
  if(key=='craft'){if(node.c===6){const bbox=new T.Box3().setFromBufferAttribute(ob.geometry.attributes.position);const mid=bbox.getCenter(new T.Vector3()).applyMatrix4(m);explode.x=Math.sign(mid.x-center.x)*.35;explode.z=.09}}
  if(key=='tree'){
   c.set([0x604836,0x65523a,0x776245,0x354426,0x384f2d,0x435b32,0x526c37,0x617942,0x708644,0x81914c,0x8c9c59,0xa6ae68][node.level])
   if(node.level>2)explode.z=.35
  }
  if(key=='duck'){
   if(node.level===1)explode.z=.222
   if(node.level===2){explode.z=-.12;c.set(0xcd853a)}
   if(node.n.includes('眼'))c.set(0x212523)
   if(node.n.includes('首'))c.set(0x66493a)
  }
  parent.add(ob,line);group.add(parent);objects.push({ob,line,c,level:node.level,start:trans.clone(),explode,parent})
 })
 const floor=new T.Mesh(new T.PlaneGeometry(9,9),new T.ShadowMaterial({opacity:.145,color:0x504230}))
 floor.receiveShadow=true;floor.position.z=(tile.lo[2]-center.z)*scl-.016;floor.visible=['hall','lion'].includes(key)
 group.add(floor)
 model={objects,floor,z:floor.position.z}
 $('message').textContent='';ready=true;reset();r.shadowMap.needsUpdate=true;draw()
}
function dimensions(){
 if(!r)return
 iw=area.clientWidth;ih=area.clientHeight;r.setSize(iw,ih,false)
}
function framing(){
 const rad=Math.PI/180
 cam.position.set(5*Math.sin(az*rad)*Math.cos(el*rad),-5*Math.cos(az*rad)*Math.cos(el*rad),5*Math.sin(el*rad))
 cam.lookAt(0,0,0);cam.updateMatrixWorld(true)
 const box=new T.Box3(),v=new T.Vector3()
 group.updateMatrixWorld(true)
 for(const x of model.objects){
  const g=x.ob.geometry
  if(!g.boundingBox)g.computeBoundingBox()
  const {min,max}=g.boundingBox
  for(let j=0;j<8;j++)box.expandByPoint(v.set(j&1?max.x:min.x,j&2?max.y:min.y,j&4?max.z:min.z).applyMatrix4(x.ob.matrixWorld).applyMatrix4(cam.matrixWorldInverse))
 }
 const y=box.getCenter(v).y
 const aspect=iw/ih
 const h=Math.max((box.max.y-box.min.y)/(2*(film?.666:.68)),(box.max.x-box.min.x)/(2*aspect*item[8]))/zoom
 const x=(box.max.x+box.min.x)/2
 cam.left=x-h*aspect;cam.right=x+h*aspect;cam.bottom=y-h*1.025;cam.top=y+h*.975
 cam.updateProjectionMatrix()
}
let treeTime=1
function draw(w,shade){
 if(!ready)return
 if(w==null)w=mode===0?1:0
 if(shade==null)shade=mode===2?1:0
 const clay=new T.Color(0xe3dfcf),blueprint=new T.Color(0xadc1b9)
 for(const {ob,line,c,level,start,explode,parent} of model.objects){
  parent.position.copy(start).addScaledVector(explode,spread)
  ob.material.color.copy(clay).lerp(blueprint,w).lerp(c,shade)
  line.visible=w>.005;line.material.opacity=w*(item[0]==='lion'?.24:item[0]==='hall'?.54:.45)
 }
 if(item[0]==='tree'&&film)for(const x of model.objects){
  const j=x.level
  const amount=j<1?1:j===1?ease(-.03,.19,treeTime):j===2?ease(.05,.27,treeTime):ease(.245,.807,treeTime)
  x.ob.geometry.setDrawRange(0,Math.floor(amount*x.ob.geometry.index.count/3)*3)
  x.line.geometry.setDrawRange(0,Math.floor(amount*x.line.geometry.index.count/2)*2)
  r.shadowMap.needsUpdate=true
 }
 if(model.floor.visible)model.floor.position.z=model.z-spread*(item[0]==='lion'?.065:.24)
 if(model.old!==spread){model.old=spread;r.shadowMap.needsUpdate=true}
 framing();r.render(scene,cam)
}
function select(n){
 hide();mode=n
 ;['wire','clay','color'].forEach((id,j)=>$(id).classList.toggle('sel',n===j))
 $('tech').textContent=['模型线框','白模检查','构件分色'][mode]
 document.querySelectorAll('.step i').forEach((o,i)=>o.classList.toggle('active',i<=mode))
}
function reset(){
 drag=null;az=item[6];el=item[7];zoom=1;spread=0;$('spread').value=0
 dimensions();select(2);draw()
}
function ease(a,b,t){const s=T.MathUtils.clamp((t-a)/(b-a),0,1);return s*s*(3-2*s)}
window.pose=async(idx,t)=>{
 if(info[idx]!==item)await load(idx)
 if(!ready)throw Error('pending frame')
 az=item[6]+(idx===4?-1:1)*((idx===0?38:idx===3?46:idx===6?45:34)*ease(-.23,1.3,t)-(idx===0?5:idx===6?24:17))
 el=item[7]+(idx===2?-4:6)*(1-ease(.0,1,t))
 zoom=1;treeTime=t;spread=idx===5?0:(1-ease(.17,.65,t))*.92
 const wire=1-ease(.189,.39,t),dye=ease(.556,.79,t)
 select(t<.3?0:t<.66?1:2);draw(wire,dye)
 if(idx===5)$('tech').textContent=t<.3?'树干与分枝':t<.66?'展开叶簇':'冠层分色'
}
window.grab=async(i,t)=>{await window.pose(i,t);return canvas.toDataURL('image/png')}
window.modelInfo=()=>({name:$('name').textContent,displayed:ready,mode,spread,zoom,az,el,triangles:r.info.render.triangles,compare:visible()})
info.forEach((v,i)=>{const button=document.createElement('button');button.textContent=v[1];button.onclick=()=>load(i).catch(error);$('chapters').appendChild(button)})
;['wire','clay','color'].forEach((id,i)=>$(id).onclick=()=>{select(i);draw()})
$('spread').oninput=e=>{hide();spread=+e.target.value/100;draw()}
$('reset').onclick=reset;$('result').onclick=compare;$('still').onclick=compare
canvas.ondblclick=reset
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,az,el]}
canvas.onpointermove=e=>{if(!drag)return;az=drag[2]-(e.clientX-drag[0])*.3;el=Math.min(84,Math.max(-65,drag[3]+(e.clientY-drag[1])*.3));draw()}
canvas.onpointerup=canvas.onpointercancel=()=>drag=null
canvas.onwheel=e=>{e.preventDefault();zoom=Math.max(.52,Math.min(3.3,zoom*Math.exp(-e.deltaY*.0012)));draw()}
window.onresize=()=>{dimensions();draw()}
prepare().catch(error)
