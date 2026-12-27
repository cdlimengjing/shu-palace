"""Production checks on the east-garden actors, using only existing animation."""
from pathlib import Path
src=Path(__file__).resolve().parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
raw=(src/'paper_rain.py').read_text('utf8')
exec('if True:\n'+raw[raw.index(' def curves(ob):'):raw.index(' cast=json.loads')],globals())
a=D.objects['65 · 临水停步']
shoe=[o for o in a.children_recursive if o.name.startswith('履')]
for f in range(1114,1145):
 box=[]
 for so in shoe:
  M=np.asarray(at(so,f));p=np.asarray([v.co[:] for v in so.data.vertices])@M[:3,:3].T+M[:3,3]
  box.append([round(x,4) for x in (*p.mean(0)[:2],p[:,2].min())])
 note('FEET',f,*box)
if args:
 key=args[0]
 take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
 origin=take[3]
 out=root/'work/performance'/('eastqa-'+key)
 out.mkdir(exist_ok=True)
 run('perf_eastclock')
note('FINISHED')
