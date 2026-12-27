"""Relief geometry for the seven shop tablets and the three cloth shop flags.
The brush typeface is Ma Shan Zheng (OFL). Its subset lacks traditional 餅.
Draw the food radical and 并 in production instead of substituting a modern glyph."""
from inscriptions import ROOT,outline
from PIL import Image, ImageDraw,ImageFont
from shapely import Polygon,orient_polygons,union_all,constrained_delaunay_triangles
import cv2, numpy as np,json,hashlib
cake=[
'M21 412 C113 315 223 124 210 60 Q261 57 296 126 L270 163 Q366 187 423 242 C448 282 423 321 395 306 Q358 285 252 199 Q121 382 28 429',
'M176 289 C210 295 314 320 299 362 Q285 389 260 376 Q241 355 176 289',
'M93 388 Q123 382 168 403 Q302 382 337 360 Q352 346 387 374 Q431 399 411 419 Q398 433 380 572 Q374 637 340 616 L321 594 L184 624 L179 805 Q242 778 297 747 Q328 731 321 756 Q208 864 176 908 Q154 927 120 873 Q110 857 121 831 Q148 761 135 489 Q132 431 93 388 M180 443 L182 583 L319 555 L336 407 Q254 421 180 443',
'M165 491 Q246 482 285 466 Q326 471 314 496 Q248 522 166 531',
'M363 596 Q430 628 414 645 Q369 670 307 694 Q276 701 294 680 Q352 640 363 596',
'M218 642 Q343 696 415 777 C452 824 412 887 382 850 C333 764 260 703 218 642',
'M463 171 Q557 191 597 239 C617 276 586 318 556 292 Q527 267 463 171',
'M746 55 Q822 61 842 122 Q770 241 674 301 Q635 316 657 282 Q759 133 746 55',
'M426 343 Q518 350 774 289 Q844 269 895 308 Q923 349 803 344 L493 393 Q454 391 426 343',
'M411 551 C533 552 788 491 905 484 Q981 489 967 536 Q953 557 867 543 Q650 541 479 599 Q437 596 411 551',
'M510 379 Q581 358 608 414 C592 665 532 808 394 909 Q345 942 357 912 C466 798 571 555 510 379',
'M692 362 Q729 336 780 385 Q763 459 780 821 Q777 935 731 971 Q714 978 705 920 Q727 546 692 362']
labels=['茶食','陶器','果子','蒸餅','清茶','酒','麻油']
path=ROOT/'assets/lettering/MaShanZheng-Regular.ttf'
font=ImageFont.truetype(str(path),1000)
def shape(ch):
 if ch=='餅':return union_all([outline(cmd) for cmd in cake]).buffer(1.45).simplify(.72)
 assert bytes(font.getmask(ch))!=bytes(font.getmask('𰻞')),ch
 im=Image.new('L',(1240,1460));ImageDraw.Draw(im).text((120,110),ch,255,font)
 rings,num=cv2.findContours((np.array(im)[::-1]>=96).astype('uint8'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
 geoms=[]
 for i,c in enumerate(rings):
  if num[0][i,3]>=0 or len(c)<3:continue
  loops=[v[:,0,:] for j,v in enumerate(rings) if num[0][j,3]==i and len(v)>2]
  g=Polygon(c[:,0,:],loops).buffer(0).simplify(1.43)
  if g.area>15:geoms.append(g)
 return union_all(geoms)
def relief(ch):
 geom=orient_polygons(shape(ch));coords=[];faces=[];indices={};edges={}
 a,b,c,d=geom.bounds;w=max(c-a,d-b)
 def id(pt):
  if pt not in indices:
   indices[pt]=len(coords);coords.append([round((pt[0]-.5*(a+c))/w,6),round((pt[1]-.5*(b+d))/w,6)])
  return indices[pt]
 for triangle in constrained_delaunay_triangles(geom).geoms:
  f=[id(p) for p in orient_polygons(triangle).exterior.coords[:3]]
  faces.append(f)
  for i,j in zip(f,f[1:]+f[:1]):
   if (j,i) in edges:del edges[(j,i)]
   else:edges[(i,j)]=True
 assert len(coords)>33
 return dict(v=coords,f=faces,edges=list(edges))
glyphs={c:relief(c) for c in sorted(set(''.join(labels)+'瓷果'))}
doc=dict(typeface='Ma Shan Zheng, OFL 1.1',supplement='餅 original outlines',hash=hashlib.sha256(path.read_bytes()).hexdigest(),labels=labels,geometry=glyphs)
(ROOT/'work/trade_ink.json').write_text(json.dumps(doc,ensure_ascii=False),encoding='utf8')
im=Image.new('RGB',(2980,1080),'#261f19');d=ImageDraw.Draw(im)
for i,b in enumerate(labels):
 for j,ch in enumerate(b):
  x=(i%4+.5)*744+(len(b)-1-2*j)*147;y=(i//4+.5)*534
  v=glyphs[ch]['v']
  for f in glyphs[ch]['f']:d.polygon([(x+v[k][0]*263,y-v[k][1]*263) for k in f],fill='#ceb381')
im.resize((1490,540),Image.Resampling.LANCZOS).save(ROOT/'work/trade-ink.png')
# Monochrome dye coverage in cloth space. The cloth is sewn, deformed and
# illuminated in 3D. One UV sheet is dyed on either side with the same stencil.
def textile(key,line,centres,sizes):
 w,h=1216,2432
 mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
 for j,ch in enumerate(line):
  a=glyphs[ch]
  x,y=centres[j];s=sizes[j]*w
  for f in a['f']:d.polygon([(x*w+a['v'][k][0]*s,y*h-a['v'][k][1]*s) for k in f],fill=255)
 mask.resize((608,1216),Image.Resampling.LANCZOS).save(ROOT/'assets/lettering'/('stencil-'+key+'.png'))
textile('porcelain','陶器',[(.477,.289),(.523,.695)],[.736,.721])
textile('wine','酒',[(.489,.476)],[.815])
textile('dough','蒸餅',[(.515,.279),(.471,.681)],[.732,.74])
textile('tea','茶',[(.495,.456)],[.802])
print('reliefs',len(glyphs),'triangles',sum(len(s['f']) for s in glyphs.values()))
