"""Use the field sampled in river_clock, at the principal camera clock.
All this is native keyframe animation and survives disabling scripts."""
def drifting():
 R.seed(978014)
 g=group('57｜金水河 · 行水漂叶')
 meta=json.loads((root/'work/river-receipt.json').read_bytes());points=meta['points'];metrics=meta['metrics']
 assert metrics['CXX']==hashlib.sha256((root/'src/throughflow.cpp').read_bytes()).hexdigest()
 assert metrics['clock']==hashlib.sha256((root/'src/river_clock.py').read_bytes()).hexdigest()
 mv=np.load(root/'work/river-tracks.npz')
 bronze=D.materials['漂枝'];hair=D.materials['青枝细梗']
 tones=['a16725','ba8d44','674525','736732','766427','a07b46','916336','6c4826']
 blades=[]
 for j in range(8):
  s=Shader('秋泛 · '+str(j),tones[j],.32)
  p=s.tex();q=s.noise(p,52.66,4,.623,.38)
  s.set('Base Color',s.mix(1,tones[j],s.remap(q,.21,.774,.42,1.61),'MULTIPLY'))
  s.set('Coat Weight',.227);s.set('Coat Roughness',.173);s.bump(q,.16,.00044)
  M=Mesh();rows=[];l=U(.128,.182);w=U(.019,.046);side=U(-.27,.32)
  for i in range(19):
   t=i/18;v=sin(t*pi)**(.812+.11*cos(j))*(1.17-.58*t)+.001
   x=(t-.47)*l
   row=[]
   for a in range(-4,5):
    u=a*.25
    y=(u+.182*(t-.5))*w*v*(1+.033*sin(50*t+j)+side*u)
    z=.0039*u*u*v+.0031*sin(t*6.35+j)*u+.0021*cos(1.61-t*pi)+.006*(1-v)**2+.003*cos(j)*sin(t*1.91*pi)
    row.append((x,y,z))
   rows.append(row)
  M.grid(rows,s.m,True,False,True)
  M.tube([(-.596*l,.001,.008)]+[(r[4][0],r[4][1],r[4][2]+.0003) for r in rows],np.linspace(.00115,.000277,20),bronze,5)
  for a in [-1,1]:
   for t in range(2,15,3):
    M.tube([V(rows[t+u][4+a*u])+V((0,0,.00027)) for u in range(4)],(.00038,.000311,.000196,.000113),bronze,4)
  o=M.finish('流叶 · 原形');blades.append(o.data);kill(o)
 sheet=Shader('金水 · 薄沫','dfdbc8',.192);sheet.set('Transmission Weight',.228);sheet.set('IOR',1.333)
 sheen=Shader('金水 · 薄泡','d1d7bf',.079);sheen.set('Transmission Weight',.815);sheen.set('IOR',1.333)
 bubbles=[]
 for j in range(11):
  M=Mesh()
  for k in range(R.randint(4,13)):
   r=U(.00219,.0099)*(1.19 if k<2 else .79)
   x=U(-.094,.095);y=U(-.017,.021)+.013*sin(18*x+j)
   M.ball((x,y,.00018),(r,r*.93,r*.572),sheet.m if k%6 else sheen.m,7,5)
  source=M.finish('浮沫 · 原形');bubbles.append(source.data);kill(source)
 times=mv['frames'];a=mv['data']
 tracks=np.zeros((*a.shape[:2],6),dtype='f')
 tracks[:,:,:2]=a[:,:,:2];tracks[:,:,1]-=222.;tracks[:,:,5]=a[:,:,2]
 bias=np.array([.00169 if n.startswith('水上') else .00276 if n.startswith('河 ·') else .0012 if n.startswith('流叶') else .000741 for n,*_ in points],dtype='f')
 for k,f in enumerate(times):
  x,y,w=a[k].T
  h,nx,ny=get_swell(f,x,y)
  tracks[k,:,2]=-2.60+h+bias
  tracks[k,:,3]=ny*np.cos(w)-nx*np.sin(w)
  tracks[k,:,4]=-nx*np.cos(w)-ny*np.sin(w)
 for j,(name,x,y,angle,r,scale,style) in enumerate(points):
  bubble=name=='浮沫'
  if bubble or name=='流叶':
   part=instance((bubbles if bubble else blades)[style],(0,0,0),scale=scale,name='出券 · 破沫' if bubble else '出券 · 黄叶')
  else:
   part=D.objects[name];assert part.location.z< -1.6,(part.name,tuple(part.location))
   part.animation_data_clear()
  part['水路编号']=j
  for k,f in enumerate(times):
   pv=tracks[k,j]
   sc=None
   if bubble:sc=scale*(.687+.275*sin(f*.047+j*.513)+.054*sin(j+f*.138))
   put(part,int(f),tuple(pv[:3]),tuple(pv[3:]),sc)
 note('RIVER',len(points),'floaters',len(times),'key times',metrics['main'],metrics['lee'])
 if 'edition' in args and 'skip' not in args:
  (root/'records/river.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=1),encoding='utf8')
drifting()
