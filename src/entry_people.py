"""Gate detail. Relate the dark foreground passage to the wider, open gathering space beyond it."""
run('court_tools')
group('45｜仪门 · 班直与通报')
castlist.extend(json.loads((root/'records/cast.json').read_bytes()))
castlist.extend(json.loads((root/'records/court_cast.json').read_bytes()))
firstid=len(castlist)
def gate_cast():
 def at(n,x,y,a,v,color,post='service',prop='',hat='cap',detail=0,scale=1.):
  j=len(castlist)
  base=action(n,(x,y),.01275,a,341,495,v,post,prop,False,color,[14,17,24,1][j%4],[8,17,22][j%3],hat,scale,.201+abs(.311*sin(j*16.173)),detail,1021+j,(-1)**j*.283,1.076+.067*cos(j))
  base['所司']=n
  castlist[-1].update(id=j+1,object=base.name,kind=hat,dye=color)
 for sg in [-1,1]:
  at('仪门 · 侧侍',3.634*sg,-158.167,-sg*19.38,0,19,'uniform','','keeper',1,1.032+.009*sg)
  at('承运门外 · 当直',5.346*sg,-107.291,-sg*17,0,21,'uniform','','keeper',0,1.012)
  at('阶旁侯传',11.241*sg,-125.127,-sg*29.817,0,19,'uniform','','keeper',0,.983)
 at('西垣入内',-4.65,-147.831,163.27,.853,15,'service','parcel','cap',1,.954)
 at('随员领路',-3.552,-146.361,162.83,.906,21,'service','','keeper',1,1.017)
 at('东廊传事',8.107,-132.01,-83.01,.957,0,'service','parcel','keeper',1,.948)
 at('东廊伴行',9.719,-130.981,-82.88,.958,18,'service','','cap',1,1.021)
 at('引班入内',-8.673,-113.882,138.63,.826,19,'uniform','','official',0,1.044)
 at('引班随行',-9.579,-115.669,138.01,.867,8,'service','parcel','cap',0,.921)
 at('丹道 · 回禀',5.279,-143.847,-40.2,0,7,'custom','','keeper',1,.945)
 at('丹道 · 接引',4.493,-144.88,148,0,25,'service','','cap',0,1.045)
gate_cast()
for o in headpool.values():kill(o)
for n,record in [('entry_cast',castlist[firstid:]),('entry_steps',contact_log)]:
 (root/'records'/(n+'.json')).write_text(json.dumps(record,ensure_ascii=False,indent=1),encoding='utf8')
note('GATE STAFF',len(castlist)-firstid,len(contact_log))
