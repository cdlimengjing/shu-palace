"""Output-referred BGR8 finish for cut_print.py. Python 3.11+, NumPy, OpenCV.
Build from project root using:
  zig c++ -std=c++20 -O3 -shared -nostdlib++ -fno-rtti -fno-exceptions src/grade.cpp -o work/grade.dll
On Linux/macOS use the usual system c++ -std=c++20 -O3 -fPIC -shared src/grade.cpp -o work/grade.so
"""
import ctypes as ct,os
import numpy as np
from timeline import ROOT
# Aerial contrast, midtone lift in 8-bit levels, saturation factor.
profiles={
 'street':(.24,1.6,.956),'bridge':(.0,2.95,.942),'market':(.0,1.71,.953),
 'stove':(.0,1.62,.917),'fruit':(.0,2.18,.943),'craft':(.0,1.17,.924),
 'main2':(.88,1.9,1.027),'east':(.93,1.1,1.016),'rear':(.917,.73,1.015),
 'main12':(1.09,-.42,1.025),'park':(.316,1.97,.989),'main3':(.0,2.18,.948),
 'gate':(.0,4.86,.957),'main4':(.0,.983,.946),'main5':(.046,2.72,.957),
 'main6':(.05,2.14,.96),'column':(.0,1.74,.902),'bracket':(.0,5.33,.959),
 'main7':(.0,1.89,.961),'main8':(.0,1.37,.876),'main9':(.0,.69,.899),
 'painting':(.0,1.51,.895),'throne':(.0,1.375,.874),'library':(.0,2.17,.925),
 'pool':(.0,3.35,.993),'servants':(.0,2.01,.981),'terrace':(.0,2.24,.941)}
def grading(name,w,h):
 if name not in ('rain','subtle','clean'):raise KeyError(name)
 lib=ct.CDLL(str(ROOT/'work'/('grade.dll' if os.name=='nt' else 'grade.so')))
 fn=lib.finish
 fn.restype=ct.c_int
 fn.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]+[ct.c_float]*5
 def transform(a,s,i):
  assert a.shape==(h,w,3) and a.dtype==np.uint8 and a.flags.writeable
  x=np.ascontiguousarray(a)
  air,lift,sat=profiles.get(s.key,(0.,1.936,.966))
  strength=1. if name!='subtle' else .65
  grain=0. if name=='clean' else .916*min(1,w/2240.)
  if fn(int(x.ctypes.data),w,h,int(i),air,lift,sat,strength,grain)!=0:raise RuntimeError('Grade failed')
  return x
 return transform
if __name__=='__main__':
 import cv2,sys
 from timeline import INDEX
 width=2560;height=1440
 finish=grading('rain',width,height)
 for idx,keys in enumerate([('main2','main12','bridge','main3'),('library','column','terrace','main8'),('stove','main7','fruit','pool')]):
  rows=[]
  for key in keys:
   s=INDEX[key]
   n={'pool':14,'terrace':55,'stove':12,'fruit':61,'column':52}.get(key,s.size//2)
   p=s.path(n)
   if key in ('terrace','stove','fruit'):
    test=ROOT/'work'/('refined' if key=='fruit' else 'cloud/handfinish')/key/p.name
    if test.exists():p=test
   raw=cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
   if raw.shape[1]>width:raw=cv2.resize(cv2.GaussianBlur(raw,(3,3),.521),(width,height),interpolation=cv2.INTER_LANCZOS4)
   dst=finish(raw.copy(),s,s.start+n-1)
   assert np.array_equal(dst,finish(raw.copy(),s,s.start+n-1))
   print(key,np.mean(raw).round(1),np.mean(dst).round(1),round(100*np.mean(dst<2),3),round(100*np.mean(dst>253),3))
   rows.append(cv2.resize(np.hstack([raw,dst]),(1216,342),interpolation=cv2.INTER_AREA))
  cv2.imwrite('test/grade-'+str(idx)+'.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,95])
