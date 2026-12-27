"""南面题额墨稿。All brush outlines below are original artwork in a 1000-unit square.
This is a present-day proposal, not a transcription of a surviving inscribed board.
A shallowly rounded, gilt face passes into an ochre edge and a brown wood return.
"""
import math,re,json,hashlib
from pathlib import Path
from shapely.geometry import Polygon,MultiPolygon,Point
from shapely import union_all,constrained_delaunay_triangles,orient_polygons
ROOT=Path(__file__).resolve().parents[1]
# Logical reading order. The hanging sign will reverse this x order.
INK={
'承':[
# upper crossing with returning tip
'M235 137 C290 149 539 100 577 81 Q596 66 616 75 C643 85 718 130 708 156 C683 166 658 171 633 186 Q556 234 481 270 L469 255 Q529 195 562 149 C566 140 563 136 538 140 Q427 153 325 187 C302 193 260 183 235 137',
# long central hook, thickest in the lower half
'M386 260 Q379 239 425 239 C463 237 518 258 523 278 Q520 302 520 326 C540 511 553 707 529 820 C521 865 494 916 464 924 C450 924 442 903 428 881 Q413 849 330 805 Q311 790 340 793 Q426 809 441 793 C470 727 458 437 433 324 Q416 283 386 260',
'M342 375 Q455 356 537 319 Q574 301 611 331 C644 366 561 366 530 377 Q463 397 393 411 Q362 408 342 375',
'M352 496 Q406 496 548 445 Q582 434 608 451 C654 487 585 491 548 498 Q482 514 401 530 Q373 531 352 496',
'M305 638 Q366 636 550 586 Q613 561 650 590 C680 615 646 627 617 627 Q451 649 364 678 Q345 682 305 638',
# left water radical
'M64 457 C95 462 210 422 245 394 Q266 369 285 383 C321 394 360 416 353 440 Q337 454 320 483 C241 654 148 758 27 810 Q6 818 19 797 C126 701 208 577 249 452 Q225 452 139 496 C116 511 63 478 64 457',
'M752 264 Q743 235 765 241 Q824 250 859 302 Q869 325 837 333 Q808 343 688 432 Q642 459 647 438 C723 351 766 302 752 264',
# right sweep
'M578 368 C604 355 624 400 659 443 C768 585 830 651 958 703 Q997 720 958 725 C906 731 844 758 813 746 C753 720 673 521 608 411 Q581 384 578 368'
],
'運':[
# cover
'M313 99 Q330 78 355 144 Q513 126 711 91 C747 86 745 67 779 83 Q847 113 867 155 C871 179 839 165 822 174 Q784 186 729 222 Q714 224 726 207 Q758 148 746 144 Q678 136 354 188 C347 239 333 279 312 275 Q269 257 296 188 Q317 141 313 99',
'M375 258 Q492 252 647 203 Q691 193 711 225 C727 246 687 247 659 254 Q521 273 428 289 Q394 288 375 252',
# 車
'M317 329 Q351 325 391 345 C428 337 607 321 691 297 Q718 279 740 294 Q815 325 803 344 Q789 364 779 388 L741 511 C736 551 699 582 678 534 Q535 541 416 556 Q402 581 381 564 Q368 557 360 514 L337 380 Q333 354 317 329 M399 386 Q540 366 701 347 Q710 342 702 390 L683 492 Q552 504 415 521 L399 386',
'M387 442 Q507 433 654 398 Q675 391 694 402 L696 433 Q577 443 424 471 Q392 467 387 442',
'M256 623 Q331 633 700 572 Q792 548 823 583 C870 630 735 605 684 615 Q513 627 339 662 Q293 677 256 623',
'M491 158 Q528 136 589 173 Q610 191 601 217 C589 250 594 546 587 650 Q585 767 557 798 Q541 815 531 763 Q522 717 523 619 L518 250 Q513 198 490 176',
# movement radical
'M105 131 C169 125 265 176 219 241 Q197 267 162 226 Q134 175 105 146 Q92 134 105 131',
'M36 467 Q97 458 164 413 Q183 394 206 404 C263 427 272 452 243 477 C206 520 192 551 203 580 Q251 659 199 728 L173 739 Q181 677 152 611 Q124 549 167 466 Q133 478 95 507 Q71 523 36 467',
'M17 766 Q82 763 145 731 C237 671 396 822 614 817 Q739 825 944 810 Q976 813 958 826 Q909 853 841 896 Q795 930 686 906 C514 879 338 781 217 770 Q161 760 96 822 Q63 850 17 766'
],
'殿':[
# left eave, downstroke and rising lintels
'M108 131 Q141 124 184 145 Q293 125 353 103 Q382 86 411 96 Q465 117 470 137 Q470 150 447 165 L409 239 Q452 270 407 279 Q304 284 196 307 C183 564 135 729 32 825 Q11 845 20 811 C102 625 118 405 124 219 Q126 164 108 131 M202 184 L365 148 Q379 145 369 178 L352 239 L199 264 Q198 225 202 184',
'M195 448 Q240 447 390 399 Q444 370 464 413 C476 439 426 429 386 444 Q307 462 247 481 Q221 490 195 448',
'M194 339 Q185 321 225 327 C278 333 287 351 279 378 L283 610 L228 622 Q222 493 213 387 Q208 356 194 339',
'M321 309 Q359 287 410 323 Q428 334 414 357 Q390 426 386 578 L326 591 Q349 369 321 309',
'M137 622 Q219 624 401 565 Q482 540 487 590 Q485 600 449 606 Q241 637 188 666 Q164 669 137 622',
'M226 673 Q278 663 309 728 Q310 745 282 751 Q216 821 126 863 Q108 870 118 854 C176 798 242 707 226 673',
'M335 667 Q349 656 389 677 C447 705 471 784 424 799 Q396 798 381 762 Q360 704 335 667',
# 殳
'M461 170 Q510 168 551 182 Q586 174 640 147 Q677 117 707 137 Q756 160 754 179 Q751 189 733 203 C710 238 709 300 726 312 Q751 321 790 307 C811 304 805 225 819 216 Q828 210 837 242 Q852 288 884 302 C913 323 880 356 858 363 Q768 390 694 361 C631 339 658 252 657 193 L567 224 C560 351 514 395 441 437 Q415 445 436 424 C493 362 525 199 461 170',
'M464 493 Q534 484 687 428 Q721 400 749 420 Q808 451 813 469 Q798 487 783 500 C703 693 621 806 431 857 Q403 860 427 842 C556 776 670 615 700 481 Q646 495 532 532 Q493 539 464 493',
'M487 549 Q498 538 513 557 Q568 595 614 650 C694 736 832 795 967 818 Q986 826 970 833 C903 851 884 875 827 887 Q795 887 737 844 C657 785 579 646 487 549'
]
}
def outline(cmd):
 tokens=re.findall('[MLCQ]|-?\\d+(?:\\.\\d+)?',cmd)
 rings=[];i=0
 def pair(k):return complex(float(tokens[k]),float(tokens[k+1]))
 while i<len(tokens):
  op=tokens[i];i+=1
  if op=='M':
   r=[];rings.append(r);r.append(pair(i));i+=2;continue
  a=r[-1]
  n={'L':1,'C':3,'Q':2}[op];q=[a]+[pair(i+2*j) for j in range(n)];i+=2*n
  steps=1 if op=='L' else max(4,round(sum(abs(b-a) for a,b in zip(q,q[1:]))/11))
  for j in range(1,steps+1):
   v=q[:];t=j/steps
   while len(v)>1:v=[a*(1-t)+b*t for a,b in zip(v,v[1:])]
   r.append(v[0])
 rs=[[(p.real,1000-p.imag) for p in r] for r in rings]
 return Polygon(rs[0],rs[1:]).buffer(0)
def face(cmds):
 ink=union_all([outline(s) for s in cmds]).buffer(2.25,quad_segs=3).buffer(-1.4,quad_segs=3).simplify(.59)
 if isinstance(ink,MultiPolygon):ink=union_all([a for a in ink.geoms if a.area>38])
 return orient_polygons(ink)
def parts(s):return [s] if s.geom_type=='Polygon' else s.geoms
def proof(figs):
 from PIL import Image,ImageDraw
 im=Image.new('RGB',(3000,1000),'#2e2018');d=ImageDraw.Draw(im)
 for j,(nm,fig) in enumerate(reversed(list(figs.items()))):
  for poly in parts(fig):
   for m,r in enumerate([poly.exterior,*poly.interiors]):
    d.polygon([(round(x+1000*j),round(1000-z)) for x,z in r.coords],fill='#2e2018' if m else '#ddb271')
 im.resize((1500,500),Image.Resampling.LANCZOS).save(ROOT/'work/ink-proof.png')
if __name__=='__main__':
 figs={k:face(v) for k,v in INK.items()}
 proof(figs)
def chisel(poly,key):
 # z (outward from board) is the bevel height in units of one thousandth of an em.
 # Concentric contour rings clear even acute tips without self-intersecting mitres.
 import collections
 vertex=[];faces=[];indices=[];seen={}
 def ix(p,z):
  p0=(round(p[0],4),round(p[1],4),round(z,4))
  if p0 not in seen:seen[p0]=len(vertex);vertex.append(p0)
  return seen[p0]
 def add(ps,m):
  if len(set(ps))==len(ps):faces.append(ps);indices.append(m)
 poly=orient_polygons(poly)
 bands=[(0.,25.7),(1.3,29.1),(4.1,32.4),(8.4,35.3),(12.7,36.51),(20.,37.3)]
 def cap(p,m,z=None):
  for t in constrained_delaunay_triangles(p).geoms:
   pts=orient_polygons(t).exterior.coords[:3]
   zi=[z if z is not None else height[tuple(h)] for h in pts]
   ids=[ix(a,k) for a,k in zip(pts,zi)]
   add(ids[::-1] if m==3 else ids,m)
 def border(p):
  for item in parts(p):
   for r in [item.exterior,*item.interiors]:
    yield r.coords[:]
 cap(poly,3,-2.9)
 for r in border(poly):
  for a,b in zip(r,r[1:]):
   add([ix(a,-2.9),ix(b,-2.9),ix(b,25.7),ix(a,25.7)],2)
 prev=poly;last=25.7
 for d,h in bands[1:]:
  top=orient_polygons(poly.buffer(-d,quad_segs=4).simplify(.19))
  if not prev.contains(top):top=orient_polygons(prev.buffer(-d*.22,quad_segs=3))
  height={tuple(p):k for contour,k in [(prev,last),(top,h)] for r in border(contour) for p in r}
  cap(prev.difference(top),1 if h<32.41 else 0)
  prev=top;last=h
 cap(prev,0,last)
 edges=collections.Counter(tuple(sorted([a,b])) for fa in faces for a,b in zip(fa,fa[1:]+fa[:1]))
 missing=[e for e in edges if edges[e]!=2]
 print(key,len(vertex),'verts',len(faces),'f',len(missing),'nonmanifold edges')
 assert not missing
 return {'v':vertex,'f':faces,'m':indices}
if __name__=='__main__':
 report={k:chisel(fig,k) for k,fig in figs.items()}
 (ROOT/'records/inscriptions.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':')),encoding='utf-8')

