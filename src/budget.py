"""Shot visibility decisions for the PNG sequence. These are never saved into the editable .blend."""
visited={}
activeShot=-1
lodlinks={}
fullMotion=S.render.use_motion_blur
def view_profile(aerial):
 # Never write these limits or substitutes into the artist's scene. Primary subjects retain their texture maps.
 S.render.use_simplify=aerial or 'texlim' in args
 S.cycles.texture_limit_render='512' if aerial else '1024' if 'texlim' in args else 'OFF'
 S.render.simplify_subdivision_render=4
 S.render.use_motion_blur=fullMotion and (not aerial or 'skyshutter' in args)
 for o,(hi,lo) in lodlinks.items():
  o.data=lo if aerial else hi
def optimise():
 if hasattr(S.cycles,'volume_max_steps'):S.cycles.volume_max_steps=86
 if hasattr(S.cycles,'volume_step_rate'):S.cycles.volume_step_rate=3.
 if hasattr(S.cycles,'volume_preview_step_rate'):S.cycles.volume_preview_step_rate=4.
 cats={o:co.name for co in D.collections for o in co.objects}
 far_trees=sorted([me for me in D.meshes if me.name.startswith(('庭中樟','落木黄')) and len(me.polygons)<45000],key=lambda m:m.name)
 broad=sorted([a for a in D.meshes if a.users and a.name.startswith('樟朴 · 2级')],key=lambda m:m.name)
 lightwillow=sorted([a for a in D.meshes if a.users and a.name.startswith('垂柳 · 枝序') and len(a.polygons)<10000],key=lambda x:x.name)
 for o in S.objects:
  if o.type!='MESH':continue
  # Subpixel wind-displacement blur on foliage and water costs another geometry copy.
  # Keep the physical motion, and preserve motion blur on moving rigid bodies and people.
  if o.data.shape_keys and not o.name.startswith(('衣裾','面 ·','掌','通袖')):
   o.cycles.use_deform_motion=False
  if o.hide_render or cats.get(o,'').startswith(('19e','63')):continue
  if o.animation_data and o.name.startswith(('飞过庭墙','翼根','飞羽','细雨','檐.','阶水','篷边','炊烟','蒸气','盏上','晨岚')):continue
  colname=cats.get(o,'')
  if not o.data.name.startswith('樟朴') and (colname.startswith('16') and o.name.startswith(('庭中樟','岸柳','落木黄')) or colname.startswith(('41','44','46')) and o.name.startswith(('庭植 · 香樟','庭植 · 近樟'))) and len(o.data.polygons)>50000 and far_trees:
   order=sum(ord(c) for c in o.name)
   lodlinks[o]=(o.data,far_trees[order%len(far_trees)])
  if broad and o.data.name.startswith(('樟朴 · 0级','樟朴 · 1级')) and not colname.startswith(('41','44','46')):
   lodlinks[o]=(o.data,broad[sum(ord(k)*(i+1) for i,k in enumerate(o.name))%len(broad)])
  if colname.startswith('50'):
   if lightwillow and o.name.startswith('垂柳 · 临水'):lodlinks[o]=(o.data,lightwillow[int(o.get('种植编号',0))%len(lightwillow)])
   elif far_trees and not o.data.name.startswith('樟朴') and o.name.startswith(('杂林 · 樟朴','杂林 · 将黄','杂林 · 幼树')) and len(o.data.polygons)>45000:lodlinks[o]=(o.data,far_trees[int(o.get('种植编号',1))%len(far_trees)])
  belonged=colname[:3]
  p=o.matrix_world.translation
  visited[o]=(p.x,p.y,p.z,belonged,o.name.split('.')[0])
opts=('树','竹','乔木','庭中樟','岸柳','落木黄','岩','榭')
def vis(f):
 global activeShot
 number=sum(1 for fr in (0,132,240,360,480,624,768,864,936,1008,1128,1248) if f>fr)
 if number==activeShot:return
 activeShot=number
 aerial=number in [2,12];garden=number in [10,11];centre=number in [5,6,7,8,9];entrance=number in [1,3,4]
 view_profile(aerial)
 hidden=0
 for o,(x,y,z,g,n) in visited.items():
  vis=True
  if g.startswith('19'):
   vis=(g=='19a' and number==1) or (g=='19b' and entrance) or (g=='19c' and centre) or (g=='19d' and garden) or aerial
  if g.startswith('18'):
   vis=number==1 or aerial or number==3 and '沿河' in n
  if g.startswith('16') or g.startswith('17'):
   if '小乔木' in n:vis=(number==1 and abs(y+243)<9) or (garden and abs(y-275)<56)
   elif g.startswith('17'):
    if n.startswith(('岸畔','临池','沿岸','市面')):vis=not centre
    elif aerial:vis=n.startswith(('修竹','木芙蓉','shrub_02'))
    elif garden:vis=y>85
    elif centre:vis=-177<y<77
    else:vis=y<-152
   elif aerial:vis=True
   elif number==1:vis=y<-129 and x<108 and x>-466
   elif number in (3,4):vis=y<14 and abs(x)<287
   elif garden:vis=40<y<496 and x>15 and x<613
   elif centre:vis=abs(x)<237 and -150<y<320
  if g.startswith('14') and not aerial and n.startswith('川西合院'):
   vis=number==1 and x<93 and x>-552 and y<-146 or number==3 and x<-200 and y<62 or garden and x<671 and x>263
  if g.startswith('26'):vis=(garden or aerial) if '苑' in n else (entrance or aerial)
  if g.startswith('23'):vis=centre
  if g.startswith('24'):
   if '南街' in n:vis=number==1 or aerial or number==3
   elif '丹墀' in n:vis=centre or aerial or number==4
   elif '三桥' in n:vis=entrance or aerial
   else:vis=entrance or aerial
  if g.startswith('22'):vis=centre or aerial
  if n in ('回字水池 · 随风','回池 · 水道与桥','回池 · 分券与水底') and not (garden or aerial):vis=False
  if n=='金水河 · 随风' and not (entrance or aerial):vis=False
  if n=='水上残叶':vis=not aerial and ((garden and y>0) or (entrance and y<0))
  if n=='前殿 · 屏座书案':vis=centre or aerial
  if n in ('缠枝勾头 · 窑口','望板 · 木钉与椽头') and number not in [5,6,7]:vis=False
  if aerial:
   if g.startswith('19'):vis=(g=='19e' or (g in ['19a','19b','19c','19d'] and number==2 and 'crowdhi' in args))
   if g.startswith('17'):vis=False
   if g.startswith('18'):vis=n.startswith(('沿河木铺','过街檐下','檐下布幌','市面铺石','摊头','市招'))
   if g.startswith('26'):vis=False
   if n in ('南街 · 浅洼雨水','南街 · 填缝与修补','南街 · 落叶泥草','前殿 · 屏座书案'):vis=False
  if not aerial:
   if g.startswith('13') and (not n.startswith('西岭') or number not in (1,3,4,6,11)):vis=False
   if g.startswith('10'):
    if n.startswith(('端礼门','棂星门')):vis=entrance or centre and number==6
    if n.startswith(('承运门','承运殿','额枋')):vis=centre or number in [3,4] or n.startswith('额枋') and (entrance or garden)
    if n.startswith('池心榭'):vis=garden
   if g.startswith('23'):vis=number in (8,9) or number in (5,6) and (n.startswith(('雕屏','门窗','落地')) or '屏' in n)
   if g.startswith('14') and not n.startswith('川西合院'):vis=False
   if g.startswith('19e'):vis=False
   if g.startswith('27'):vis=False
   if g.startswith('28'):vis=number in [1,3] and n.startswith(('石狮','石表'))
   if n.startswith('浅水 · '):vis=garden
   if g.startswith('24') and n.startswith('丹墀') and number in (8,9):vis=False
   if number==9:
    if g.startswith(('14','15','16','17','24','26','11','13','19b')):vis=False

  if 'plain_stone' in args and ('浅洼' in n):vis=False
  if o.hide_render==vis:o.hide_render=not vis
  if not vis:hidden+=1
 note('shot',number,'hidden',hidden)
 if number in [2,12] and 'aerialfreeze' in args:
  S.render.use_motion_blur=False
optimise()
