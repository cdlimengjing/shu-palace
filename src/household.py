run('court_tools')
group('42｜王府执事 · 值守与递送')
oldtable=json.loads((root/'records/cast.json').read_bytes())
castlist.extend(oldtable)
run('sweeping')
def courtyard_staff():
 def place(label,x,y,a,v,c,post='service',carry='',sex=False,hat=None,style=1,sd=None,times=(469,782),z=.033,scale=None):
  idx=len(castlist)
  if sd is None:sd=3557+idx*2
  rand=random.Random(sd)
  size=scale or rand.uniform(.893,.965) if sex else scale or rand.uniform(.949,1.044)
  age=rand.uniform(.14,.56)
  if not hat:hat='woman' if sex else 'keeper' if post=='uniform' else rand.choice(['cap','cap','keeper'])
  trim=rand.choice([6,18,4,17,14,1]) if post!='uniform' else 24
  base=action(label,(x,y),z,a,*times,v,post,carry,sex,c,trim,rand.choice([15,17,22,3,6]),hat,size,age,style,sd,rand.choice([-.26,.36,.187,-.32]),rand.uniform(.971,1.164))
  if style==2:
   for o in base.children:
    if o.name.startswith(('通袖','掌','衣裾','交领')):
     sub=o.modifiers.new('近处衣褶','SUBSURF');sub.levels=0;sub.render_levels=1
  base['所司']=label
  castlist[-1].update(id=idx+1,object=base.name,kind=hat,dye=c)
  note('PERSON',base.name)
  return base
 # On each side of the ceremonial axis the gate detail and the foot of the steps are distinct stations.
 for sg in (-1,1):
  place(('西' if sg<0 else '东')+'班 · 宿直',sg*7.62,-68.84,-sg*13.4,0,19,'uniform',style=1)
  place('仪门 · 近侍',sg*14.74,-77.85,-sg*69,0,25,'uniform',style=0)
  place('丹墀 · 当值',sg*7.66,-47.16,-sg*28.1,0,19,'uniform')
  place('偏阶 · 侍立',sg*17.87,-25.77,-sg*24.7,0,19,'uniform',style=0)
  place('次间 · 帘外听事',sg*24.63,-14.44,-sg*27,0,8,style=0,z=3.362)
 # The captain and the blue-robed attendant pass one another on the right of the gate.
 place('东序入班',12.1,-74.47,-175.12,.93,21,'uniform',hat='official')
 place('东序随从',13.008,-76.045,-175.44,.959,6,carry='parcel')
 place('内使回话',9.35,-53.983,4.9,.884,25)
 # From the western side, a pair with a tray and a wrapped delivery. The officer crosses behind.
 place('西廊 · 捧盏',-17.51,-62.04,128.86,.888,8,carry='tray',scale=.947)
 place('西廊 · 随行',-19.09,-62.95,127.41,.897,14,carry='parcel',scale=1.023)
 place('过厅 · 递文',-11.44,-52.63,-45.3,1.098,0,carry='parcel')
 place('西阶传禀',-14.08,-46.86,-171.3,.977,25,'uniform',hat='official')
 place('差役侍从',-12.77,-48.44,-171.45,.986,17,carry='parcel')
 # Distant groups use the sheltered space near the platform and the eastern passage.
 place('执事问话',12.03,-27.84,64.18,0,9,'custom',hat='keeper',style=0)
 place('东阶回禀',13.28,-28.24,-111.83,0,7,style=0)
 place('东廊引路',27.89,-33.94,-86.48,.903,21,style=0)
 place('从人捧卷',29.38,-32.855,-86.326,.914,4,carry='parcel',style=0)
 place('庑下端送',32.83,-59.08,169.54,.753,16,carry='tray',style=0)
 place('花匠收枝',34.18,-48.14,-47.6,0,2,'sweep','broom',hat='band',sd=956)
 place('西廊 · 庭下趋行',-45.13,-41.71,84.87,1.025,21,carry='parcel')
 place('西廊 · 说话',-46.19,-40.44,86.12,1.026,17)
 place('西角门听差',-43.61,-34.82,44.41,0,1,style=0)
 place('内使 · 往西庑',-28.24,-32.07,-92.14,.836,7)
 place('偏廊传茶',-29.616,-31.19,-92.32,.845,11,carry='tray',sex=True)
 # Passing deliveries traverse an unoccupied court at an angle. No planted obstacle crosses the axis.
 place('听差过庭',-5.236,-56.145,94.72,.994,20,carry='parcel',hat='keeper',style=2)
 place('西来随行',-6.713,-55.193,95.21,1.04,13,hat='cap',style=1)
 place('典膳所 · 送盏',6.368,-51.435,-84.19,.937,11,carry='tray',hat='cap',style=1)
 place('门中 · 传话',-4.724,-77.314,173.07,.927,7,hat='keeper',style=2)
 place('廊下 · 随行',-5.965,-79.079,173.422,.934,14,carry='parcel',hat='cap',style=1)
 # The west path is reserved for one continuous five-second foreground action.
 group('43｜西庑 · 收叶')
 gardener=place('扫花径',-33.78,-46.95,17.5,0,16,'sweep','broom',hat='band',style=2,sd=931,times=(582,773),scale=.988)
 sweep_leaves(gardener)
 return gardener
sweeper=courtyard_staff()
for o in headpool.values():kill(o)
newcast=castlist[len(oldtable):]
for n,record in [('court_cast',newcast),('court_steps',contact_log)]:
 (root/'records'/(n+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
note('HOUSEHOLD',len(newcast),len(contact_log),max(a['footStrikeDrift_mm'] for a in newcast))
