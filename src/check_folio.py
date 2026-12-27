"""Run the close grip test without loading the city. No renders or writes."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
from mathutils.bvhtree import BVHTree
args=['skip']
def test():
 R.seed(163846)
 actor=obj('test')
 skin=material('skin')
 old=[obj('掌',parent=actor),obj('掌',parent=actor)]
 carrier=Mesh();carrier.box(0,0,0,.4,.27,.11,skin);carrier=carrier.finish('布包',parent=actor)
 honey=rose=edge=skin
text=(root/'src/folio.py').read_text(encoding='utf8')
code=Path(__file__).read_text(encoding='utf8')
exec(code[code.index('def test():'):code.index('text=(root')]+text[text.index(' # Marks on dry linen'):text.index('archive_bearer()',text.index(' # Marks on dry linen'))]+'test()')
