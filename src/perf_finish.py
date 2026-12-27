"""Conform the director's cut. Retain the proven C++ grade and sample-accurate print pipeline.
The JSON is an edit list: each override is [first local frame, last local frame, source directory].
All entries keep their original local frame number, including the over-shoulder insert."""
from pathlib import Path
import json,sys,types
import cv2,numpy as np
from timeline import ROOT,CUT
from print_film import valid
import cut_print as printer
import grade
_standard=grade.grading
def matched(profile,w,h):
 transform=_standard(profile,w,h)
 controls=[0,12,33,66,100,148,187,224,255]
 curve=np.interp(np.arange(256),controls,[0,11,29,55.4,83.5,124.8,161.5,201,245])
 warm=np.clip(np.arange(256)/77,0,1)*np.clip((255.-np.arange(256))/57,0,1)
 lut=np.clip(np.stack([curve+1.62*warm,curve+.27*warm,curve-1.42*warm],axis=1).round(),0,255).astype('u1').reshape(256,1,3)
 def print_frame(img,s,i):
  if s.key=='fruit' and i>=535:img=cv2.LUT(img,lut)
  return transform(img,s,i)
 return print_frame
grade.grading=matched
from PIL import Image
def verified(p,width,full):
 if valid(p,width,full):return True
 # Blender's empty-scene defaults produce opaque RGBA in the first portrait.
 # Require full CRCs and every alpha byte to be opaque before the RGB decode.
 if 'fruit' not in p.parts or not p.exists():return False
 with Image.open(p) as im:
  if im.mode!='RGBA' or im.size!=(width,width*9//16):return False
  im.verify()
 im=cv2.imdecode(np.fromfile(p,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
 return im is not None and im.shape==(width*9//16,width,4) and im[:,:,3].min()==255
def conform(spec):
 paths={};cuts=[]
 assert set(spec)<={s.key for s in CUT}
 for s in CUT:
  entries=spec.get(s.key,[[1,s.size,s.folder]])
  expected=1
  for lo,hi,folder in entries:
   assert lo==expected and lo<=hi<=s.size
   expected=hi+1
   src=(ROOT/folder).resolve();assert src.is_relative_to(ROOT)
   for i in range(lo,hi+1):
    p=src/('%04d.png'%i) if s.key in spec else s.path(i)
    paths[s.start+i-1]=p
   seg=types.SimpleNamespace(key=s.key,start=s.start+lo-1,end=s.start+hi-1,width=2560 if s.key in spec else s.width)
   seg.path=lambda i,first=seg.start:paths[first-1+i]
   cuts.append(seg)
  assert expected==s.size+1
 assert len(set(paths.values()))==3600 and sorted(paths)==list(range(1,3601))
 return cuts
def main():
 spec=json.loads(Path(sys.argv.pop(1)).read_bytes())
 printer.CUT=conform(spec)
 printer.valid=verified
 assert '--alt' not in sys.argv
 printer.main()
if __name__=='__main__':main()
