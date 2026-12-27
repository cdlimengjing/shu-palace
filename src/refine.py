# Re-use the pre-lighting assembly for fast look development only. The final scene is built by build.py.
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
for k,n in [('red','朱漆'),('stone','阶石'),('brass','包铜'),('gold','鎏金'),('teal','旋彩'),('white','石栏'),('reed','篾条'),('ebony','漆木 · 烟褐'),('wood','楠木'),('iron','铸铁'),('twine','棕绳'),('redwood','望板 · 赭'),('greenware','勾头 · 窑青'),('porcelain','青瓷'),('crock','褐釉'),('paper','皮纸'),('tile','暗碧'),('green','孔雀绿琉璃'),('blue','青枋'),('cream','彩作 · 白粉'),('edgered','彩作 · 绛'),('paint','彩作 · 青灰'),('slate','砖砌'),('timber','雨痕老木'),('boards','杉木横板'),('wall','宫墙'),('oldstone','岸石 · 苔衣'),('moss','苔地'),('road','巷石'),('brick','雨庭'),('soil','大地')]:
 globals()[k]=D.materials.get(n)
def alter(m):
 t=Shader('',tree=m.node_tree);t.bs=t.nt.nodes.get('Principled BSDF')
 def old(iname):
  a=t.bs.inputs[iname]
  if a.links:return a.links[0].from_socket
  return a.default_value[:] if hasattr(a.default_value,'__len__') else a.default_value
 return t,old
f0=(root/'src/greenery.py').read_text(encoding='utf8')
exec(f0[f0.index('def curveleaf'):f0.index('def tree_proto')],globals())
fol=[D.materials.get('叶脉 · '+str(i)) for i in range(12)]
tawny=[fol[j] for j in (0,5,6,6,7,7,8,9,9,11)];fresh=[fol[i] for i in (0,1,2,2,3,1,5,2,10,4)]
shoot=D.materials.get('青枝细梗')
pollen=D.materials.get('花药')
water=D.materials.get('双水 · 浅影')
for k,n in [('burnish','铜泛金'),('remgold','暗金 · 销金'),('bronze','镂铜 · 氧化'),('jade','嵌碧'),('carved','老漆木'),('plum','心板'),('bark3','香樟树皮'),('roughcourt','殿庭 · 青石'),('bronzetile','脊瓦 · 翠褐')]:globals()[k]=D.materials.get(n)
grays=[D.materials.get('筒瓦'+str(i)) for i in range(5)]
exec(f0[f0.index('def leafmat'):f0.index('fol=[')],globals())
file=(root/'src/objects.py').read_text(encoding='utf8')
exec(file[:file.index('burnish=')],globals())
file=(root/'src/surfaces.py').read_text(encoding='utf8')
exec(file[:file.index('# Old and new meshes')],globals())
file=(root/'src/temple.py').read_text(encoding='utf8')
exec(file[file.index('def prune'):file.index('def remove_canopy')],globals())
for part in ('cameras','aquatic','desk','court','polish'):
 if (root/'src'/(part+'.py')).exists() and '-'+part not in args:run(part)
run('render')
