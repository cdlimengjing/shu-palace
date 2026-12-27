"""Bill beads, asynchronous head gestures and several wet down colours.
The wake centres, stroke phase and feeding impulses are immutable."""
def bird_details():
 raw=(root/'src/paper_rain.py').read_text('utf8')
 ns=globals().copy();exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],ns)
 at=ns['at'];curves=ns['curves']
 flock=json.loads((root/'records/flock.json').read_bytes())['performance']
 heads=[]
 def step(f,a,b):
  t=min(1.,max(0.,(f-a)/(b-a)));return t*t*(3.-2*t)
 def look(f,a,b,c,d):return step(f,a,b)*(1.-step(f,c,d))
 for i,r in enumerate(flock):
  parent=D.objects[r['name']]
  head=next(o for o in parent.children if o.name.startswith('凫首'))
  heads.append(head)
  spin=curves(head)['rotation_euler',2]
  pitch=curves(head)['rotation_euler',1]
  assert len(spin.keyframe_points)>120
  # The nearest feeding bird looks at the lily to its right after it lifts
  # its beak. Across the pond two of the flock look up at separate sounds.
  for fc in (spin,pitch):
   for pt in fc.keyframe_points:
    f=float(pt.co.x)
    if f<1040 or f>1138:continue
    watching=[(-.213,1083,1094,1101,1118),(.351,1064,1079,1091,1117),(-.143,1054,1064,1072,1082),(.18,1089,1096,1106,1114),(.443,1071,1089,1115,1137),(-.566,1040,1058,1083,1101),(.291,1093,1106,1121,1139)][i]
    amt=look(f,*watching[1:])
    if fc==spin:delta=watching[0]*amt
    else:delta=([.052,-.052,.083,-.02,-.065,.149,.124][i]*amt)
    pt.co.y+=delta
   fc.update()
  # Markings and down have slightly different values on each bird.
  for ob in parent.children_recursive:
   if ob.type!='MESH' or not ob.name.startswith(('凫身','凫首','凫颈')):continue
   if ob.data.users>1:continue
   for j,mat in enumerate(list(ob.data.materials)):
    if not mat.name.startswith('凫羽 · '):continue
    mt=mat.copy();mt.name=mat.name+' '+str(i)
    ob.data.materials[j]=mt
    t=Shader('',tree=mt.node_tree);t.bs=next(n for n in t.nt.nodes if n.type=='BSDF_PRINCIPLED')
    c=t.bs.inputs['Base Color'];base=c.links[0].from_socket if c.is_linked else c.default_value[:]
    p=t.tex();mul=lambda x,y:t.op('MULTIPLY',x,y)
    field=t.noise(t.vec('MULTIPLY',p,(.446,1.,1.41)),283.,3.55,.727,.316)
    damp=t.noise(t.vec('MULTIPLY',p,(.691,1.,1.18)),37.,4.233,.641,.421)
    col=t.mix(1.,base,t.remap(field,.225,.781,.616,1.412),'MULTIPLY')
    if '喙' not in mat.name:
     col=t.mix(1.,col,[1.09,.866,1.137,.818,.928,.983,1.013][i],'MULTIPLY')
     if not any(k in mat.name for k in ('翼镜','墨绿','白颈','尾翎')):
      col=t.mix(t.remap(damp,.558,.694,.0,.381),col,'432f23' if i in (0,2,3,5) else '504d41')
     spec=t.remap(damp,.43,.728,.024,.314)
     t.set('Coat Weight',spec);t.set('Coat Roughness',t.remap(field,.246,.79,.137,.52))
    else:
     t.set('Coat Weight',.461);t.set('Coat Roughness',.154)
    t.set('Base Color',col)
 # Gravity takes the droplet from the actual moving nail. Give the
 # beads different breakup phases, after the bill has left the surface.
 wave=np.memmap(root/'work/shoal.f32',mode='r',dtype='<f4',shape=(256,512,512))
 def height(x,y,f):
  u=(x-158.5)*512./12.;v=(y-254.)*512./12.;ix=int(u);iy=int(v)
  f0=int(f);a=f-f0
  wake=0.
  for src,weight in [(f0,1-a),(f0+1,a)]:
   wake+=weight*.83*sum(wave[src-1001,iy+j,ix+i]*(1-abs(u-ix-i))*(1-abs(v-iy-j)) for i in (0,1) for j in (0,1))
  x-=155.;y-=275.
  return -.25+wake+sum(amp*sin(x*kx+y*ky+.37*sin(x*2+y*.6+j*.42)+vel*f/24) for j,(kx,ky,amp,vel) in enumerate([(1.85,3.54,.0037,1.48),(-2.25,5.17,.0022,2.42),(.91,.69,.0061,.98)]))
 t=Shader('池雨 · 喙边水珠','e9eee7',.054);t.set('IOR',1.334);t.set('Transmission Weight',.91)
 t.set('Coat Weight',.137);t.set('Coat Roughness',.047)
 events=[]
 for k,start in [(0,1073),(2,1110),(3,1059)]:
  h=heads[k]
  for j,(release,pt,rad) in enumerate([(start+1.09,(.089,.0073,-.0341),.00341),(start+1.727,(.082,-.0121,-.034),.00249),(start+3.683,(.101,-.002,-.0332),.00217)]):
   seed=V(pt);p=at(h,release)@seed
   v=(at(h,release+.09)@seed-at(h,release-.09)@seed)*(24/.18)
   v.x*=.918;v.y*=.918;v.z*=.56
   v.z-=.113+.021*j
   def flight(f):
    time=(f-release)/24.
    return p+v*time+V((.015*time*time,.008*time*time,-4.9033*time*time))
   def sep(f):
    q=flight(f);return q.z-height(q.x,q.y,f)
   assert sep(release)>0.
   lo=release;hi=min(1139.,release+15.)
   assert sep(hi)<0.
   for n in range(20):
    mid=(hi+lo)/2.
    if sep(mid)>0:lo=mid
    else:hi=mid
   ending=(hi+lo)*.5
   m=Mesh();m.ball((0.,0.,0.),(1.,1.,1.),t.m,10,6)
   o=m.finish('池雨 · 掠喙珠',col=h.users_collection[0])
   times=sorted(set([start-2.,start-.41,release-.19,release,ending-.11,ending,ending+.21]+[float(v) for v in range(start,ceil(ending)) if abs(v-ending)>.12]))
   for f in times:
    if f<=release:
     force=step(f,start-1.6,release)
     size=rad*(.021+.979*force)
     scale=1.+.738*force;pos=at(h,f)@seed-V((0,0,size*.731))
    else:
     size=rad*(1.-.9999*step(f,ending-.07,ending+.203))
     scale=1.+.38*(1.-step(f,release,release+1.7));pos=flight(f)-V((0,0,rad*.731))
    put(o,f,tuple(pos),scale=(size,size,size*scale))
   for fc in curves(o).values():
    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
   events.append([k,release,ending,*flight(ending)[:]])
 assert len(events)==9
 note('BEADS',len(events),'HITS',np.round(np.array(events)[:,2],2).tolist())
 (out/'bill-drops.json').write_text(json.dumps(events,indent=1))
bird_details()
