"""西梢间。推演一间可临时陈设书案的暖阁。撤换西面一间的墙身，
为槛窗留洞。原柱网、台基、栏杆和室外透视连续，装置可独立拆改。"""
def bay_base():
 R.seed(220358)
 gr=group('33｜西次间书具')
 # keep an intact anthology and the bound manuscript made for it
 manuscript=D.objects['书阁 · 杜诗四首']
 for ob in list(gr.objects):
  if ob!=manuscript:kill(ob)
 h=obj('西梢间 · 书案定位',pos=(-24.22,-7.502,3.362),angle=pi*.5)
 h['说明']='晚明室内情境推演，位置和式样未有定论。临西廊开槛窗。'
 def world(p):return (-24.22-p[1],-7.502+p[0],3.362+p[2])
 def made(M,n,bev=0):
  return M.finish(n,parent=h,bev=bev,uv=True)
 Mtl=D.materials
 manuscript.parent=h;manuscript.location=(18.405,2.145,-3.362)
 # take the eight vertices of the single thick infill out by connected component
 ob=D.objects['承运殿 · 十一间'];me=ob.data;bm=bmesh.new();bm.from_mesh(me)
 k=next(i for i,m in enumerate(me.materials) if m.name=='宫墙')
 face=next(f for f in bm.faces if f.material_index==k and abs((ob.matrix_world@f.calc_center_median()).x+27)<.4 and len(f.verts)==4 and min((ob.matrix_world@v.co).y for v in f.verts)<-9.8 and max((ob.matrix_world@v.co).y for v in f.verts)>9.8)
 verts=set(face.verts)
 for _ in range(4):verts|={e.other_vert(v) for v in verts for e in v.link_edges}
 assert len(verts)==8,len(verts)
 vv=np.array([ob.matrix_world@v.co for v in verts])
 bmesh.ops.delete(bm,geom=list(verts),context='VERTS');bm.to_mesh(me);me.update();bm.free()
 note('INFILL',vv.min(0),vv.max(0))
 M=Mesh();lime=Mtl['宫墙'];lac=Mtl['老漆木'];ash=Mtl['雨痕老木'];rim=Mtl['漆木 · 烟褐'];wood=Mtl['CY | Suanzhi']
 def panel(x0,x1,z0,z1):
  M.box((x0+x1)*.5,2.787,(z0+z1)*.5,x1-x0,.34,z1-z0,lime)
 panel(-2.505,-1.896,0,10);panel(1.896,17.496,0,10)
 panel(-1.896,1.896,0,.653);panel(-1.896,1.896,3.167,10)
 made(M,'西山 · 槛墙与窗楣',.004)
 M=Mesh()
 # Raw silk with a soft pale ground. Divided casements: transoms backed with
 # translucent paper. The centre below opens onto the real platform and gardens.
 t=Shader('暖阁 · 麻纸覆壁','d2b993',.815)
 p=t.tex();xx,yy,zz=t.split(p)
 c=t.noise(p,3.51,5,.66,.12);fiber=t.noise(t.vec('MULTIPLY',p,(1,1,2.914)),461.,2.37,.71)
 xx=t.op('ADD',xx,yy)
 rosette=t.op('MULTIPLY',t.op('SINE',t.op('MULTIPLY',xx,15.8)),t.op('SINE',t.op('MULTIPLY',zz,15.8)))
 lt=t.remap(t.op('ABSOLUTE',t.op('SUBTRACT',rosette,.851)),0,.035,.177,0)
 t.set('Base Color',t.mix(lt,t.mix(t.remap(c,.235,.773),'b79a72','dfc9a8'),'8b6240'))
 t.bump(fiber,.236,.0006);cream=t.m
 t=Shader('暖阁 · 透窗皮纸','ecdcc5',.719)
 tr=t.add('BsdfTranslucent');tr.inputs[0].default_value=col('f1e2cf')
 m=t.add('MixShader');m.inputs[0].default_value=.612
 t.connect(m.inputs[1],t.bs.outputs[0]);t.connect(m.inputs[2],tr.outputs[0]);t.connect(t.out.inputs[0],m.outputs[0])
 t.set('Emission Color',col('fff2d5'));t.set('Emission Strength',.568)
 paper=t.m
 for a in [-1,1]:
  M.box(a*1.883,2.729,1.931,.153,.46,2.768,rim)
  M.box(a*1.948,2.46,1.931,.068,.148,2.74,wood)
  M.box(a*1.837,2.453,1.931,.051,.13,2.735,lac)
  M.box(a*1.889,2.395,1.925,.0062,.021,2.536,lac)
  M.box(a*2.397,2.519,1.913,.874,.106,3.83,cream)
  # lateral partitions stop short of exterior posts and include sill and wall fabric
  # Cross-passage: a clear opening on the actual path of the attendant.
  M.box(a*2.439,-1.712,1.941,.134,5.59,3.882,cream)
  M.box(a*2.439,1.677,3.202,.134,1.209,1.347,cream)
  M.box(a*2.365,-1.711,.194,.12,5.59,.393,rim)
  M.box(a*2.311,-1.711,.417,.112,5.59,.068,lac)
  M.box(a*2.389,1.1,1.319,.185,.131,2.638,rim)
  M.box(a*2.371,1.631,2.538,.204,1.299,.157,rim)
  M.box(a*2.388,1.685,2.394,.184,1.242,.083,lac)
  for i in range(13):M.box(a*2.405,1.155+.077*i,2.46,.157,.024,.134,lac)
  if a<0:M.box(a*2.439,1.677,1.272,.136,1.207,2.54,cream)
  for j in ((-1,1) if a>0 else ()):
   M.box(a*3.74,1.666+j*.663,1.67,2.59,.078,3.348,rim)
   M.box(a*3.74,1.666+j*.607,1.39,2.59,.068,1.576,cream)
  for y in [-4.35,-2.37,-.58,2.325]:
   M.box(a*2.369,y,1.921,.161,.171,3.847,ash)
  for z in (3.174,3.431,3.769):M.box(a*2.34,-1.132,z,.143,6.783,.122,rim)
  M.box(a*1.944,-3.987,1.87,.773,.129,3.78,cream)
  for x in [1.55,2.271]:M.box(a*x,-3.93,1.932,.136,.147,3.84,rim)
 for z,s,w,d,c in [(.631,.152,4.07,.533,rim),(.709,.074,4.218,.621,wood),(.759,.044,4.082,.519,lac),(1.965,.118,3.796,.249,rim),(1.877,.044,3.68,.179,wood),(2.034,.044,3.688,.178,wood),(3.143,.193,4.28,.479,rim),(3.286,.11,4.556,.448,lac),(3.361,.067,4.521,.421,ash)]:
  M.box(0,2.712,z,w,d,s,c)
 M.box(0,2.447,.294,3.83,.135,.574,cream)
 M.box(0,2.354,.122,3.897,.172,.23,rim)
 M.box(0,2.34,.254,3.86,.089,.045,lac)
 for j in range(5):M.box((j-2)*.896,2.706,1.92,.061,.188,2.332,rim)
 def sash(x,z,w,ht,back):
  for a in [-1,1]:
   M.box(x+a*(w/2-.021),2.697,z,.042,.092,ht,lac)
   M.box(x,2.698,z+a*(ht/2-.022),w-.084,.091,.044,lac)
  if back:M.box(x,2.73,z,w-.072,.004,ht-.079,paper)
  for a in [-1,1]:
   for u in [.106,.162]:M.box(x+a*(w*.5-u),2.694,z,.019,.046,ht-.087,rim)
   for v in [.116,.169]:M.box(x,2.694,z+a*(ht*.5-v),w-.078,.048,.019,rim)
   for b1 in [-1,1]:
    cx=x+a*(w*.5-.158);cz=z+b1*(ht*.5-.163)
    for s in [-1,1]:
     M.box(cx+s*.071,2.674,cz,.018,.046,.154,wood)
     M.box(cx,2.674,cz+s*.073,.154,.043,.016,wood)
 for j in range(4):
  x=(j-1.5)*.896;sash(x,2.547,.829,1.01,True)
  if j in (0,3):sash(x,1.319,.829,1.062,False)
  else:
   for a in [-1,1]:
    M.box(x+a*.406,2.695,1.319,.024,.041,1.089,lac)
    M.box(x,2.694,1.319+a*.53,.809,.043,.022,lac)
 M.box(0,-1.11,3.872,4.81,7.41,.136,cream)
 for y in (-3.9,-1.68,.581,2.191):M.box(0,y,3.565,4.812,.234,.342,rim)
 for j in range(-8,9):M.box(.27*j,-1.113,3.774,.064,7.104,.058,lac)
 made(M,'槛窗 · 步步锦与开扇',.0027)
 # Bookseller now passes to the side of a seated reader, clear of the chair.
 original=D.objects['58 · 捧卷过廊']
 holder=obj('书阁 · 送册路径',pos=(13.602,16.014,-3.362),parent=h)
 # The second crossing has its own keys and its own garment deformation
 # clock. Stretch the complete performance, not just the displacement.
 clock=lambda t:747+(t-766)*1.402
 stats=[0,0]
 def retime(v):
  ad=v.animation_data
  if not ad or not ad.action:return
  act=ad.action.copy();ad.action=act
  stats[0]+=1
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:
       a,b1,c=k.handle_left.x,k.co.x,k.handle_right.x
       k.co.x=clock(b1);k.handle_left.x=clock(a);k.handle_right.x=clock(c)
       stats[1]+=1
      fc.update()
 def duplicate(o,dest):
  v=o.copy();gr.objects.link(v);v.name='西次间 · '+o.name;v.parent=dest;retime(v)
  if v.type=='MESH' and v.data.shape_keys:
   v.data=o.data.copy();retime(v.data.shape_keys)
  for child in list(o.children):duplicate(child,v)
 duplicate(original,holder)
 note('SECOND CLOCK',stats)
 if 'skip' not in args:
  newSteps=[[name,clock(fr),side,-24.22-(16.014+y),-7.502+13.602+x,z,who]for name,fr,side,x,y,z,who in json.loads((root/'records/steps.json').read_bytes()) if who==58]
  (root/'records/west_steps.json').write_text(json.dumps(newSteps,ensure_ascii=False),encoding='utf-8')
 # The shaded side yard gives cool reflected daylight. Lamps never shine through masonry.
 def area(n,p,q,power,w,tint,hgt=0):
  a=light('书阁 · '+n,world(p),world(q),power,w,tint)
  if hgt:a.data.shape='RECTANGLE';a.data.size_y=hgt
  return a
 area('窗外漫射',(-.12,3.517,2.14),(-.579,-.36,.663),428,3.018,(1,.916,.805),1.931)
 area('庭光',(-1.815,4.91,2.16),(.635,-.244,.494),265,1.483,(1,.857,.672),2.328)
 area('纸壁返照',(-1.873,-1.345,2.059),(.886,.018,1.351),34,1.483,(1,.787,.592))
 area('纸面散射',(.954,-1.441,2.941),(.431,.487,1.12),47.8,2.5,(.887,.902,1))
 return gr,h,world,made,area
studyGroup,studyBase,studyWorld,studyFinish,studyLight=bay_base()
