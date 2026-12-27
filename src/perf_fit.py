from pathlib import Path
src=Path(__file__).parent
exec(compile((src/'core.py').read_text('utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
actor='05 · 果摊主人' if key=='fruit' else '58 · 捧卷过廊'
with D.libraries.load(str(root/('work/performance/'+key+'.blend')),link=False,relative=False) as (a,d):
 names=[n for n in a.objects if n.startswith((actor,'换重 · '+actor,'交领','通袖 · ','面 · '+actor[5:]))]
 d.objects=names
for o in d.objects:S.collection.objects.link(o)
take=next(v for v in json.loads((root/'records/takes.json').read_bytes()) if v[0]==key)
out=root/'work/performance/bench'/key
out.mkdir(parents=True,exist_ok=True)
args+=['tailored','probeweave','cloth']
run('perf_cloth')
run('perf_shoulders')
