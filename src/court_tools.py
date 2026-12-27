"""Performances in the principal courtyard. Read actors' tools, never rebuild the production materials."""
import ast
from mathutils.bvhtree import BVHTree
def definitions(module,names=()):
 path=root/'src'/(module+'.py')
 tree=ast.parse(path.read_text(encoding='utf8'))
 tree.body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and (not names or q.name in names)]
 exec(compile(tree,str(path),'exec'),globals())
for nm in ['faces','robes','carry']:definitions(nm)
definitions('shop',('basket','vase'))
definitions('ground',('courtZ',))
definitions('greenery',('breeze','curveleaf'))
definitions('garden_live',('flower',))
def needed(n):
 if not D.materials.get(n):raise RuntimeError('Material missing: '+n)
 return D.materials[n]
for nm,matname in [('brass','包铜'),('blackhat','乌纱'),('liner','里衣'),('sole','纳底'),('shoes','千层布'),('leather','鞣革'),('ochre','织边'),('wood','楠木'),('porcelain','青瓷'),('crock','褐釉'),('redwood','望板 · 赭'),('coaleye','瞳'),('sclera','白睛'),('fibre','眉睫'),('reed','篾条'),('reed2','青篾'),('twine','棕绳'),('paper','皮纸'),('shoot','青枝细梗'),('pollen','花药'),('whiteveg','菜梗')]:
 globals()[nm]=needed(matname)
def series(n,k):return [needed(n+' · '+str(j)) for j in range(k)]
skins=series('面色',7);ashair=series('鬓发',6);lips=series('唇色',4)
bolts=[needed('布匹 · %02d'%{0:7,5:14,23:13}.get(j,j)) for j in range(27)]
petals=series('芙蓉',6);foliage=series('叶脉',12)
veg=series('菜叶',7)
parchment=series('油纸伞',5)
facemap,facepoly,eyeinds=read_head()
run('actors')
