from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
from PIL import Image
from io import BytesIO
with ZipFile('Shu-Production.zip','w',compression=ZIP_DEFLATED,compresslevel=3) as z:
 for f in 'guide.md history.md shots.json palace.py detail.py extra.py garden.py interior.py final.py finish.py sound.py sound.wav survey.py plan.py'.split():z.write(f)
 for ver in ['v1','v2','v3']:
  for f in Path(ver).glob('*.png'):
   out=BytesIO();Image.open(f).convert('RGB').save(out,format='JPEG',quality=90);z.writestr('review/'+ver+'/'+f.stem+'.jpg',out.getvalue())
 frames=sorted(Path('stills').glob('*.png'))
 assert len(frames)==9
 for f in frames:
  with Image.open(f) as im:assert im.size==(3840,2160);im.verify()
  z.write(f)
with ZipFile('Shu-Production.zip') as z:print(len(z.namelist()),z.testzip())
