import * as T from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
const $=q=>document.querySelector(q), canvas=$('#study'), holder=$('#stage'), light=$('#sun'), status=$('#status'), chips=Array.from(document.querySelectorAll('.chip'))
async function exhibition(){
 const arr=atob($('#data').textContent.trim()),packed=Uint8Array.from(arr,x=>x.charCodeAt(0))
 const src=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 const [N,W,H,K]=new Int32Array(src,0,4)
 const data=new Float32Array(src,16)
 if(data.length!==N*W*H*K||N!==12||K!==6)throw Error('数据未完整载入')
 const gl=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'low-power'})
 gl.setClearColor(0,0);gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.13
 const scene=new T.Scene(),eye=new T.PerspectiveCamera(29,1,1,2100)
 const gallery=new RoomEnvironment(),env=new T.PMREMGenerator(gl)
 const sky=env.fromScene(gallery,.038).texture
 scene.environment=sky;scene.environmentIntensity=.327
 env.dispose();gallery.dispose()
 const rig=new T.Group();scene.add(rig)
 const key=new T.DirectionalLight(0xffe6c1,3.54),rim=new T.DirectionalLight(0xd0eeff,1.77)
 const bounce=new T.HemisphereLight(0xf7eed5,0xb7c4c0,.543)
 rim.position.set(1.05,.74,-.86)
 scene.add(key,bounce,rim)
 let index=0,mode=2,yaw=-.411,pitch=.113,scale=1,queued=false,geo,mesh,spray,points,indices
 const clay=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.5,metalness:0,clearcoat:1,clearcoatRoughness:.185,ior:1.481,specularIntensity:.73})
 const state={value:mode}
 clay.onBeforeCompile=shader=>{
  shader.uniforms.finishMode=state
  shader.vertexShader='attribute vec3 ash; varying vec3 localClay; varying vec3 clayField;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlocalClay=position;clayField=ash;')
  shader.fragmentShader=`varying vec3 localClay;
  varying vec3 clayField;
  uniform float finishMode;
  float salt(vec3 p){
   p=fract(p*vec3(.1031,.11369,.13787));
   p+=dot(p,p.yzx+19.19);
   return fract((p.x+p.y)*p.z);
  }
  float mottled(vec3 p){
   vec3 cell=floor(p),u=fract(p);u=u*u*(3.0-2.0*u);
   vec2 c=vec2(0.,1.);
   return mix(mix(mix(salt(cell),salt(cell+c.yxx),u.x),mix(salt(cell+c.xyx),salt(cell+c.yyx),u.x),u.y),mix(mix(salt(cell+c.xxy),salt(cell+c.yxy),u.x),mix(salt(cell+c.xyy),salt(cell+c.yyy),u.x),u.y),u.z);
  }
  `+shader.fragmentShader
  shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   vec3 p=localClay;
   float relief=clamp(clayField.x,0.,1.);
   float grain=mottled(p*1.17);
   float dust=mottled(p*.42+.5);
   float pool=.46*mottled(p*.041)+.29*mottled(p*.11+.64)+.25*dust;
   float vein=mottled(p*vec3(.244,.047,.142)+.717*grain);
   float raw=clamp(clayField.y,0.,1.);
   float bare=finishMode<.5?1.:max(raw,1.-smoothstep(-22.,-13.,p.z));
   float wet=step(1.5,finishMode)*(.22+.53*clayField.z+.27*vein)*(1.-bare);
   float dark=smoothstep(.34,.74,1.-pool)*(.81-.52*relief);
   vec3 brown=mix(vec3(.169,.071,.032),vec3(.334,.158,.066),dust);
   vec3 green=mix(vec3(.012,.053,.037),vec3(.074,.176,.113),smoothstep(.21,.83,pool));
   green=mix(green,vec3(.182,.292,.197),.53*relief+.082*vein);
   green=mix(green,vec3(.046,.036,.009),.428*dark);
   green=mix(green,brown*.48,smoothstep(.69,.86,.54*dust+.46*grain));
   diffuseColor.rgb=mix(green,brown,bare)*(.679+.33*grain+.212*vein)*(1.-wet*.205);
  `)
  shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
   roughnessFactor=clamp(.265+.203*grain+.319*bare+.074*dark-.227*wet,.145,.934);
  `)
  shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   float height=.71*grain+.53*dust+.418*vein+.327*relief-.22*raw;
   vec2 grad=vec2(dFdx(height),dFdy(height));
   normal=normalize(normal-vec3(grad,0.)*(.176+.194*bare-.072*wet));
  `)
  shader.fragmentShader=shader.fragmentShader.replace('#include <lights_physical_fragment>',`#include <lights_physical_fragment>
   material.clearcoat=clamp((1.-bare)*(.273+.75*wet),0.,1.);
   material.clearcoatRoughness=clamp(.165+.079*pool-.13*wet,.061,.33);
  `)
 }
 const V=(x,y,z)=>new T.Vector3(x,y,z), edge=[]
 for(let i=0;i<H-1;i++)edge.push(i*W)
 for(let i=0;i<W-1;i++)edge.push((H-1)*W+i)
 for(let i=H-1;i>=1;i--)edge.push(i*W+W-1)
 for(let i=W-1;i>=1;i--)edge.push(i)
 const bubble=new T.SphereGeometry(1,11,8)
 const glass=new T.MeshPhysicalMaterial({color:0xb8ded5,roughness:.041,metalness:.08,transparent:true,opacity:.43,clearcoat:1,clearcoatRoughness:.033,envMapIntensity:1.41})
 function build(){
  if(geo){rig.remove(mesh,spray);geo.dispose();spray.dispose()}
  const coords=[],attr=[],ix=[]
  function append(x,y,z,a,b,c){coords.push(x,y,z);attr.push(a,b,c)}
  const base=index*W*H*K
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){
   let k=j*W+i,q=base+k*K
   append(data[q],93-data[q+1],data[q+2]-111,data[q+3],data[q+4],data[q+5])
   if(i<W-1&&j<H-1)ix.push(k,k+W,k+W+1,k,k+W+1,k+1)
  }
  let last=edge
  for(const [shrink,dist] of [[.0008,1.64],[.0102,12.3],[.0257,19.1],[.044,20.5]]){
   const next=[]
   for(const v of edge){
    let i=v*3
    next.push(coords.length/3)
    let z=coords[i+2]-dist
    if(shrink>.02)z=Math.min(z,-5.5)
    append(coords[i]*(1-shrink),coords[i+1]*(1-shrink)+21.2*shrink,z,attr[i]*.23,attr[i+1],attr[i+2]*.14)
   }
   for(let j=0;j<last.length;j++){let k=(j+1)%last.length;ix.push(last[k],last[j],next[j],last[k],next[j],next[k])}
   last=next
  }
  let mid=coords.length/3
  append(0,21.2,-28,0,0,0)
  for(let j=0;j<last.length;j++)ix.push(last[(j+1)%last.length],last[j],mid)
  geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(coords,3))
  geo.setAttribute('ash',new T.Float32BufferAttribute(attr,3))
  geo.setIndex(ix);geo.computeVertexNormals();geo.computeBoundingSphere()
  mesh=new T.Mesh(geo,clay);rig.add(mesh)
  let seed=8232484+index*4142
  function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const sizes=[...Array(49)].map((_,n)=>n===0?2.16:.31+rand()**1.83*1.11)
  const tmp=new T.Object3D()
  spray=new T.InstancedMesh(bubble,glass,sizes.length)
  sizes.forEach((v,n)=>{
   const y=n===0?H-1:Math.round(11+(H-24)*rand())
   const x=n%3===0?Math.round((W-1)*.5+(n===0?0:8*(rand()-.5))):Math.round(6+(W-14)*rand())
   const k=y*W+x
   const normal=V(0,0,0).fromBufferAttribute(geo.attributes.normal,k).normalize()
   tmp.position.fromBufferAttribute(geo.attributes.position,k)
   tmp.position.addScaledVector(normal,n?.14:.18)
   if(n===0)tmp.position.y-=1.1
   tmp.quaternion.setFromUnitVectors(V(0,0,1),normal)
   tmp.scale.set(v,v*(n?1.18:1.44),v*(n?.645:.86))
   tmp.updateMatrix();spray.setMatrixAt(n,tmp.matrix)
  })
  spray.visible=mode===2;rig.add(spray)
  $('#idx').textContent=String(index+1).padStart(2,'0')
  points=coords.length/3;indices=ix.length/3
 }
 function paint(){
  queued=false
  const rad=+light.value*Math.PI/180
  key.position.set(Math.sin(rad),.635,Math.cos(rad))
  rig.rotation.set(pitch,yaw,0,'YXZ')
  eye.position.set(0,0,(467/scale)*Math.max(1,1.076/eye.aspect));eye.lookAt(0,0,0)
  gl.render(scene,eye)
  window.modelCheck=[index,mode,points,indices,+light.value,scale,yaw,pitch]
 }
 function request(){if(!queued){queued=true;requestAnimationFrame(paint)}}
 function resize(){
  let w=holder.clientWidth,h=holder.clientHeight
  gl.setPixelRatio(Math.min(2,window.devicePixelRatio||1))
  gl.setSize(w,h,false);eye.aspect=w/h;eye.updateProjectionMatrix();request()
 }
 function material(m){mode=m;state.value=m;chips.forEach((c,j)=>c.setAttribute('aria-pressed',j===mode?'true':'false'));spray.visible=mode===2;request()}
 function move(n){index=(index+n+N)%N;build();request()}
 function limit(x){return Math.max(.69,Math.min(3.2,x))}
 function reset(){yaw=-.411;pitch=.113;scale=1;light.value=-53;request()}
 function rotate(x,y){yaw+=x;pitch=Math.min(1.561,Math.max(-1.561,pitch+y));request()}
 $('#prev').onclick=()=>move(-1);$('#next').onclick=()=>move(1);$('#return').onclick=reset
 light.oninput=request;chips.forEach((c,i)=>c.onclick=()=>material(i))
 canvas.ondblclick=reset
 canvas.addEventListener('keydown',e=>{
  switch(e.key){
   case 'ArrowLeft':rotate(-.27,0);break
   case 'ArrowRight':rotate(.27,0);break
   case 'ArrowUp':rotate(0,-.17);break
   case 'ArrowDown':rotate(0,.17);break
   case '+':case '=':scale=limit(scale*1.12);break
   case '-':scale=limit(scale/1.12);break
   case 'Home':reset();break
   default:return
  }
  e.preventDefault();request()
 })
 canvas.addEventListener('wheel',e=>{e.preventDefault();scale=limit(scale*Math.exp(-e.deltaY*.0011));request()},{passive:false})
 const touch=new Map()
 const loc=e=>new T.Vector2(e.clientX,e.clientY)
 const span=()=>{const p=Array.from(touch.values());return p[0].distanceTo(p[1])}
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);touch.set(e.pointerId,loc(e))}
 canvas.onpointermove=e=>{
  if(!touch.has(e.pointerId))return
  const p=loc(e),last=touch.get(e.pointerId)
  if(touch.size===1){const r=Math.min(holder.clientHeight,holder.clientWidth);rotate(4*(p.x-last.x)/r,3.17*(p.y-last.y)/r);touch.set(e.pointerId,p)}
  else{let x=span();touch.set(e.pointerId,p);if(x>3)scale=limit(scale*span()/x);request()}
 }
 canvas.onpointerup=canvas.onlostpointercapture=canvas.onpointercancel=e=>touch.delete(e.pointerId)
 build();resize();new ResizeObserver(resize).observe(holder)
 paint();status.hidden=true;window.ready=true
}
exhibition().catch(e=>{status.hidden=false;status.textContent='请用开启了图形加速的新版浏览器打开此文件。';window.problem=e.message;console.error(e)})
