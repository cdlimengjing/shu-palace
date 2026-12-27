import * as T from 'three'
const V=T.Vector3
const table=new Uint8Array(256)
for(let i=0;i<256;i++) table[i]=Math.min(255,Math.round(255*T.ColorManagement.colorSpaceToWorking(new T.Color(i/255,0,0),T.SRGBColorSpace).r))
const baseMaterial=(tree=false)=>new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true,flatShading:true,shadowSide:T.DoubleSide,color:tree?0xe0edcf:0xfff9eb})
const fixed=new Set(['tiles','endtiles','detail','bracket','wares','stone','furniture'])
const lod={tiles:373,endtiles:128,bracket:199,detail:82,wares:145,stone:257,furniture:63,posts:590,yards:535}
const sea=new T.Color(0x366760)
function carrier(shape,mats,mat,name,kind,Terrain){
 const count=mats.length
 let mesh=count===1?new T.Mesh(shape,mat):new T.InstancedMesh(shape,mat,count)
 if(count===1){mesh.matrixAutoUpdate=false;mesh.matrix.copy(mats[0])}
 else{
  for(let i=0;i<count;i++)mesh.setMatrixAt(i,mats[i])
  mesh.computeBoundingSphere()
 }
 mesh.name=name
 mesh.userData.kind=kind
 mesh.receiveShadow=true
 mesh.castShadow=!fixed.has(kind)&&kind!=='street'&&kind!=='posts'&&!name.startsWith('层土')
 mesh.updateMatrixWorld(true)
 if(!shape.boundingSphere)shape.computeBoundingSphere()
 const sphere=count===1?shape.boundingSphere.clone().applyMatrix4(mesh.matrix):mesh.boundingSphere
 Terrain.list.push({mesh,kind,centre:sphere.center,r:sphere.radius})
 Terrain.root.add(mesh)
 return mesh
}
function geometry(xyz,idx,col){
 const geom=new T.BufferGeometry()
 geom.setIndex(new T.BufferAttribute(idx,1))
 geom.setAttribute('position',new T.BufferAttribute(xyz,3))
 geom.setAttribute('color',new T.BufferAttribute(col,3,true))
 // Vertex normals also provide an offset for the shadow pass.
 geom.computeVertexNormals()
 return geom
}
function crown(name,low,span){
 // Six broad, uneven whorls with individually displaced vertices, in each original tree's local bounding box.
 const verts=[],colors=[],indices=[],tmp=new V()
 let seed=193+name.split('').reduce((s,c)=>(s*17+c.charCodeAt(0))%98761,81)
 const r=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 const pine=name.startsWith('侧柏')
 const palette=pine?[0x52603c,0x455938,0x586442]:[0x65774a,0x677849,0x546941,0x6e743c,0x657447]
 const col=new T.Color(palette[Math.floor(r()*palette.length)]).multiplyScalar(.90+r()*.19)
 function shape(g,c,center,s){
  const p=g.getAttribute('position')
  let prev=verts.length/3
  for(let j=0;j<p.count;j++){
   tmp.fromBufferAttribute(p,j).multiply(s).add(center);verts.push(...tmp)
   colors.push(Math.round(c.r*255),Math.round(c.g*255),Math.round(c.b*255))
  }
  for(let j=0;j<(g.index?.count??p.count);j++)indices.push(prev+(g.index?g.index.getX(j):j))
  g.dispose()
 }
 const h=span[2],sx=span[0],sy=span[1],cx=low[0]+sx*.5,cy=low[1]+sy*.5
 shape(new T.CylinderGeometry(.076,.185,1,4).rotateX(Math.PI/2),new T.Color(0x69553b),new V(0,0,.294*h),new V(1,1,.61*h))
 for(let i=0;i<6;i++){
  const a=i*2.39+r()*.38,sc=i?(.16+r()*.08):.31,amount=i?.245:0
  shape(new T.IcosahedronGeometry(1,0).rotateY(a).rotateZ(.6*a),
    col.clone().multiplyScalar(.83+r()*.315),new V(cx*.55+sx*amount*Math.cos(a),cy*.55+sy*amount*Math.sin(a),(i?.52+r()*.237:.73)*h),
    new V(sx*sc,sy*sc,i?.18*h:.28*h))
 }
 return geometry(new Float32Array(verts),new Uint16Array(indices),new Uint8Array(colors))
}
function waterPlane(w,d,x,y,z,terrain){
 // The non-rectangular basins on the flanks keep the water polygons exported from Blender.
 const geom=new T.PlaneGeometry(w,d)
 const mat=new T.ShaderMaterial({
  uniforms:terrain.u,side:T.DoubleSide,vertexShader:`
  varying vec3 vP;
  void main(){vec4 p=modelMatrix*vec4(position,1.); vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
  fragmentShader:`
  varying vec3 vP;
  uniform float tim;
  uniform float study;
  void main(){
   vec2 p=vP.xy; float t=tim;
   vec3 E=normalize(cameraPosition-vP);
   float k=sin(dot(p,vec2(1.85,3.54))+1.48*t)+.7*sin(dot(p,vec2(-2.25,5.17))+2.42*t)+.25*sin(dot(p,vec2(6.6,9.32))-.9*t);
   float f=.08+.68*pow(1.-clamp(abs(E.z)+.037*k,0.,1.),4.);
   vec3 base=mix(vec3(.038,.115,.10),vec3(.053,.146,.134),.46+.28*k);
   vec3 water=mix(mix(base,vec3(.62,.72,.72),f),vec3(.028,.403,.5),study*.87);
   gl_FragColor=vec4(water,1.);
   #include <colorspace_fragment>
  }`
 })
 const mesh=new T.Mesh(geom,mat);mesh.name='水面'
 mesh.position.set(x,y,z);terrain.root.add(mesh)
}
export async function survey(data,scene,progress) {
 const root=new T.Group(),list=[],trees=[],mats=baseMaterial(),treeMat=baseMaterial(true)
 const terrain={root,list,trees,u:{tim:{value:0},study:{value:0}}}
 const text=document.getElementById('world')
 const zip=Uint8Array.fromBase64?Uint8Array.fromBase64(text.textContent):Uint8Array.from(atob(text.textContent),ch=>ch.charCodeAt(0))
 text.remove()
 progress(17,'正在展开建筑与园林')
 const bytes=await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 if(bytes.byteLength!==data.nbytes)throw new Error('数据长度异常，请重新生成导览文件')
 const waterGeo=new T.MeshBasicMaterial({color:sea,side:T.DoubleSide,polygonOffset:true,polygonOffsetUnits:-2,polygonOffsetFactor:-1})
 const texs=await Promise.all(data.pictures.map(async src=>{
  const texture=await new T.TextureLoader().loadAsync(src)
  texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=4
  return new T.MeshBasicMaterial({color:0xf8ecd4,map:texture,side:T.DoubleSide})
 }))
 const frame=()=>new Promise(r=>setTimeout(r,0))
 for(let index=0;index<data.parts.length;index++) {
  const [name,kind,v,nt,ni,low,span,ofs]=data.parts[index]
  const q=new Uint16Array(bytes,ofs[0],v*3),c=new Uint8Array(bytes,ofs[1],v*4)
  const pos=new Float32Array(v*3),col=new Uint8Array(v*3)
  const ids=new (v<65536?Uint16Array:Uint32Array)(bytes,ofs[2],nt*3),matrix=new Float32Array(bytes,ofs[3],ni*12)
  let hasWater=false
  for(let i=0,a=0,b=0;i<v;i++,a+=3,b+=4){
   pos[a]=low[0]+q[a]*span[0]/65535;pos[a+1]=low[1]+q[a+1]*span[1]/65535;pos[a+2]=low[2]+q[a+2]*span[2]/65535
   col[a]=table[c[b]];col[a+1]=table[c[b+1]];col[a+2]=table[c[b+2]]
   if(c[b+3]!==0)hasWater=true
  }
  const ms=[]
  for(let k=0;k<ni;k++)ms.push(new T.Matrix4().set(...matrix.subarray(12*k,12*k+12),0,0,0,1))
  const geo=geometry(pos,ids,col)
  let shade=kind==='trees'?treeMat:mats
  if(name.startsWith('绢本 · 侧屏书画')||name.startsWith('案上 · 明代山水手卷')){
   const long=name.startsWith('案上')
   shade=texs[long?2:name.endsWith('.001')?1:0]
   const uv=new Float32Array(v*2),n=long?139:18,h=long?37:48
   if(v!==(n+1)*(h+1))throw Error('画幅网格未能对齐')
   // The scroll uses one material. The exporter's sorted vertex IDs keep the original row-major order.
   for(let i=0;i<v;i++){
    uv[i*2]=(i%(n+1))/n*(long?.929:1)+(long?.05:0)
    uv[i*2+1]=Math.floor(i/(n+1))/h*(long?.927:1)+(long?.037:0)
   }
   geo.setAttribute('uv',new T.BufferAttribute(uv,2))
  }
  const actual=carrier(geo,ms,shade,name,kind,terrain)
  if(kind==='trees'){
   const proxy=carrier(crown(name,low,span),ms,treeMat,name+' · 远','canopy',terrain)
   actual.frustumCulled=proxy.frustumCulled=false
   actual.castShadow=true
   trees.push({actual,proxy,ms,centres:ms.map(m=>new V().setFromMatrixPosition(m))})
  }
  if(hasWater&&!name.includes('贮水缸')){
   const water=[]
   for(let i=0;i<ids.length;i+=3)if(c[ids[i]*4+3])water.push(ids[i],ids[i+1],ids[i+2])
   if(water.length){
    const g=geometry(pos,new Uint32Array(water),col)
    const m=new T.Mesh(g,waterGeo)
    m.applyMatrix4(ms[0]);m.position.z+=.012;m.receiveShadow=true
    root.add(m)
   }
  }
  if(index%45===0){progress(26+Math.floor(63*index/data.parts.length),'正在装配木构、道路与水道');await frame()}
 }
 waterPlane(362,38.1,0,-222,-2.60,terrain)
 waterPlane(64.14,42.18,155,275,-.25,terrain)
 const sun=new T.DirectionalLight(0xffedd2,2.6)
 sun.position.set(-240,-270,460)
 sun.shadow.mapSize.set(3072,3072)
 sun.castShadow=true
 sun.shadow.bias=-.00004;sun.shadow.normalBias=.059
 const sky=new T.HemisphereLight(0xeef7ff,0xe8c6a9,1.49)
 sky.position.set(0,0,1)
 const fill=new T.DirectionalLight(0xfff0da,.41)
 fill.position.set(10,4,8)
 scene.add(root,sun,sun.target,sky,fill)
 scene.background=new T.Color(0xd1ddd9)
 scene.fog=new T.FogExp2(0xc6d3d0,.00057)
 let lastCentre=new V(-1e6,0,0),extent=0,treeCheck=null,lastWater=null
 function shadowRegion(centre,radius,renderer,forest,force=false){
  const heavy=radius>680
  const r=heavy?825:radius>245?407:radius>100?201:radius>42?104:45
  if(!force&&extent===r&&lastCentre.distanceTo(centre)<r*.34&&treeCheck===forest)return
  lastCentre.copy(centre);extent=r;treeCheck=forest
  let o=heavy?new V(0,110,0):centre
  sun.target.position.copy(o)
  sun.position.set(-.68,-.76,1.214).multiplyScalar(r*1.3).add(o)
  Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:.2,far:4.3*r+120})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias=Math.max(.002,r*.00033)
  renderer.shadowMap.needsUpdate=true
 }
 function choose(camera,target,renderer,state,settled){
  const dist=target.distanceTo(camera.position)
  scene.fog.density=.00026+.00036*(1-Math.min(dist/1540,1))
  if(dist<35)scene.fog.density=.00123
  const water=!!state.stream
  if(lastWater!==water){
   waterGeo.color.set(water?0x329fac:0x416e67)
   lastWater=water;terrain.u.study.value=water?1:0
  }
  for(const {mesh,kind,centre,r} of list){
   if(kind==='trees'||kind==='canopy')continue
   const max=lod[kind]
   mesh.visible=!max||camera.position.distanceTo(centre)<r+max
   if(!settled&&fixed.has(kind)&&dist>78&&kind!=='stone')mesh.visible=false
   if(kind==='street'&&dist<100&&Math.abs(camera.position.x)<175&&camera.position.y>-166)mesh.visible=false
  }
  const lim=dist<500?Math.min(180,Math.max(52,dist*.76))*(settled?1:.68):0
  const clip=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
  const sphere=new T.Sphere(new V(),21)
  for(const {actual,proxy,ms,centres} of trees){
   actual.visible=proxy.visible=state.tree
   if(!state.tree)continue
   let real=0,far=0
   for(let i=0;i<centres.length;i++){
    const c=centres[i],d=c.distanceTo(camera.position)
    if(d<lim&&(sphere.center.copy(c),clip.intersectsSphere(sphere)))actual.setMatrixAt(real++,ms[i])
    else if(d>lim||d<180)proxy.setMatrixAt(far++,ms[i])
   }
   actual.count=real;actual.visible=real>0;proxy.count=far
   actual.instanceMatrix.needsUpdate=true;proxy.instanceMatrix.needsUpdate=true
  }
  if(settled||!extent)shadowRegion(target,dist,renderer,state.tree)
 }
 return {...terrain,choose,shadowRegion}
}
