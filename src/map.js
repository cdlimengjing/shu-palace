import * as T from 'three'
export function mapCamera(aspect=1){
 const half=Math.max(662,574/aspect)
 const camera=new T.OrthographicCamera(-half*aspect,half*aspect,half,-half,5,2450)
 camera.up.set(0,1,0);camera.position.set(0,112,1595);camera.lookAt(0,112,0)
 camera.updateMatrixWorld();camera.updateProjectionMatrix()
 return camera
}
export function printMap(renderer,scene,terrain,paths,display=true){
 const dim=2450,h=3000,w=2750
 const out=document.createElement('canvas');out.width=w;out.height=h
 const g=out.getContext('2d')
 const size=renderer.getSize(new T.Vector2()),ratio=renderer.getPixelRatio()
 const cam=mapCamera()
 const cx=new T.Vector3(0,112,0)
 try{
  const before=paths.visible;paths.visible=false
  renderer.setPixelRatio(1);renderer.setSize(dim,dim,false)
  terrain.choose(cam,cx,renderer,{tree:true,stream:true},true)
  terrain.shadowRegion(cx,1595,renderer,true,true)
  renderer.render(scene,cam)
  g.fillStyle='#efe9d9';g.fillRect(0,0,w,h)
  g.drawImage(renderer.domElement,150,274,dim,dim)
  paths.visible=before
 }finally{
  renderer.setPixelRatio(ratio);renderer.setSize(size.x,size.y,false)
 }
 const family='"STZhongsong","SimSun",serif',ui='"Microsoft YaHei UI","SimHei",sans-serif'
 g.fillStyle='#283e36';g.textAlign='left'
 g.font='bold 78px '+family;g.fillText('明代成都蜀王府',150,146)
 g.font='32px '+ui;g.fillStyle='#695e4d';g.fillText('锦城雨歇　／　万历年间　约 1600 年　／　复原模型北向俯视',153,217)
 g.textAlign='right';g.fillText('门址与院落 · 水系与市街',2600,214)
 g.strokeStyle='#6b6758';g.lineWidth=2;g.strokeRect(149,273,dim+2,dim+2)
 function to(x,y){return [w/2+x*dim/1324,274+dim/2+(112-y)*dim/1324]}
 function label(text,x,y,dx,dy,guess=false){
  const [ox,oy]=to(x,y),tx=ox+dx,ty=oy+dy
  const c=guess?'#795c42':'#213f36'
  g.font='500 30px '+ui
  const width=g.measureText(text).width+36
  g.strokeStyle='#fff8e8';g.lineWidth=5;g.beginPath();g.moveTo(ox,oy);g.lineTo(tx,ty);g.stroke()
  g.strokeStyle=c;g.lineWidth=2;g.stroke()
  g.beginPath();g.arc(ox,oy,7,0,Math.PI*2);g.fillStyle='#ac4e35';g.fill();g.strokeStyle='#fff8e8';g.stroke()
  g.fillStyle=c;g.beginPath();g.roundRect(tx-width/2,ty-28,width,56,6);g.fill()
  g.strokeStyle='#fff8e8';g.lineWidth=1.8;g.setLineDash(guess?[6,5]:[]);g.stroke();g.setLineDash([])
  g.textAlign='center';g.fillStyle='#fcf5e2';g.fillText(text,tx,ty+11)
 }
 for(const args of [
  ['萧墙南门',0,-423,0,119],['桥南街市',-30,-307,-166,80,true],['金水河',180,-222,217,31],
  ['石狮、石表',11,-248,177,78],['三桥',0,-222,-142,71],['棂星门',0,-199,139,37],['端礼门',0,-175,-141,-11],
  ['承运门',0,-91,133,43],['东西庑',-71,-40,-139,35],['承运殿',0,0,115,-51],
  ['圜殿',0,89,-111,21],['存心殿',0,164,126,34],['寝殿',0,240,-108,31],['后寝',0,313,109,26,true],
  ['东府',160,37,69,103],['西府',-160,37,-96,73],['遵义门',-240,-58,-199,52],['体仁门',240,-58,185,58],
  ['西苑推演',-165,272,-117,-97,true],['东府回池',155,275,110,-106],['曲渠',197,170,-21,-90],
  ['西御河',-275,202,-181,-42],['东御河',275,212,181,26],['北段御河',165,471,128,-68],
  ['广智门',0,435,-123,-78],['宫墙',-93,435,-173,-66],['萧墙',-460,380,-109,-86],
  ['宗庙',122,-307,135,82,true],['坛址推定区',-206,-337,-146,89,true]
 ])label(...args)
 g.fillStyle='#f4eddc';g.beginPath();g.arc(2446,426,101,0,Math.PI*2);g.fill()
 g.fillStyle='#2b453c';g.font='bold 41px '+family;g.fillText('北',2446,400)
 g.fillStyle='#9b4734';g.beginPath();g.moveTo(2446,410);g.lineTo(2480,485);g.lineTo(2446,469);g.lineTo(2412,485);g.fill()
 g.textAlign='left';g.font='30px '+ui;g.fillStyle='#414b3e'
 g.fillText('虚线框为推演性较强的地点。比例尺按模型米制计算。',150,2816)
 g.font='27px '+ui;g.fillStyle='#746853'
 g.fillText('依据《四川总志》卷二、东华门遗址相关考古研究。街巷、园林与建筑细节属情境复原。',150,2892)
 const step=100*dim/1324,ax=2150
 for(let j=0;j<2;j++){g.fillStyle=j?'#d5c6a0':'#324839';g.fillRect(ax+j*step,2804,step,18)}
 g.strokeStyle='#324839';g.strokeRect(ax,2804,step*2,18);g.textAlign='center';g.fillStyle='#314a3b'
 for(let j=0;j<3;j++)g.fillText(j===2?'200 米':String(j*100),ax+j*step,2870)
 if(display){
  out.toBlob(blob=>{
   const a=document.createElement('a');a.download='蜀王府·北向总图.png';a.href=URL.createObjectURL(blob);a.click()
   setTimeout(()=>URL.revokeObjectURL(a.href),15000)
  },'image/png')
 }
 return out
}
