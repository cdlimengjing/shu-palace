"""Visual QC using actual decoded frames of the two published films, including a ground-locked detail."""
from rev5_conform import *
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(3)
old=dest/(prefix+'1080P.mp4')
poses={a['frame']-1:a for a in map(json.loads,(w/'poses.jsonl').read_text('utf8').splitlines())}
assert sorted(poses)==list(range(132))
pts=np.asarray([list(poses[i]['people'].values()) for i in range(132)])
assert pts.shape==(132,81,10)
steps=np.linalg.norm(np.diff(pts[:,:,:2],axis=0),axis=2)
travel=np.linalg.norm(pts[120,:,:2]-pts[96,:,:2],axis=1)
assert steps.min()>.019 and steps.max()<.061
foot=np.ptp(pts[:,:,8],axis=0);assert foot.min()>.35
record=dict(tracks=81,frames=132,step_min_m=steps.min(),step_max_m=steps.max(),travel_min_m=travel.min(),travel_max_m=travel.max(),min_foot_range_m=foot.min())
print(record)
def proj(i):
 m=np.asarray(poses[i]['projection'])
 return np.array([[960,0,0,960],[0,-540,0,540],[0,0,0,1]])@m@np.array([[1,0,0],[0,1,0],[0,0,.02],[0,0,1]])
def fixed(im,i,x,y,width,height,scale):
 h=np.array([[scale,0,width/2-scale*x],[0,scale,height/2-scale*y],[0,0,1]])@proj(108)@np.linalg.inv(proj(i))
 return cv2.warpPerspective(im,h,(width,height),flags=cv2.INTER_CUBIC)
def frames(f,start,num):
 reader=cv2.VideoCapture(str(f));assert reader.isOpened()
 if start:assert reader.set(cv2.CAP_PROP_POS_FRAMES,start)
 for i in range(start,start+num):
  ok,img=reader.read();assert ok
  yield img
 reader.release()
def font(sz,b=False):
 return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',sz)
def mkhead(heading,text,left,right):
 panel=Image.new('RGB',(1920,1080),'#101a1c');p=ImageDraw.Draw(panel)
 p.rectangle((52,48,59,94),fill='#be9655')
 p.text((82,39),heading,font=font(44,True),fill='#f7f0dc')
 p.text((1866,70),text,anchor='rm',font=font(28),fill='#cbb897')
 for x,s,c in [(52,left,'#b3bdb9'),(972,right,'#eed09b')]:
  p.text((x,983),s,font=font(32,True),fill=c)
 return np.ascontiguousarray(np.array(panel)[:,:,::-1])
head1=mkhead('府前桥市   /   行人动线','03.00 – 05.50 秒     ·     桥头定点放大     ·     半速','第五版初稿','修订版')
head2=mkhead('梨摊问价   /   双手捧梨','20.50 – 24.50 秒     ·     同帧放大     ·     原速','第五版初稿','修订版')
review=dest/'第五版·桥头与梨摊·对照短片.mp4'
def make():
 enc=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0','-c:v','libx264','-preset','fast','-crf','15','-threads','6','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(w/'proof.mp4')],stdin=sp.PIPE)
 samples=[]
 previous=None;changes=[]
 for i,img in enumerate(frames(film,0,132)):
  enc.stdin.write(img.tobytes())
  if i in (96,108,120):samples.append(fixed(img,i,923,500,1080,366,1.53))
  if previous is not None:changes.append(float(cv2.absdiff(img,previous).mean()))
  previous=img
 assert min(changes)>0.1
 record.update(frame_difference_min=min(changes),frame_difference_max=max(changes))
 for i,(l,r) in enumerate(zip(frames(old,72,60),frames(film,72,60)),72):
  panel=head1.copy()
  for x,img in [(52,l),(972,r)]:
   panel[138:954,x:x+896]=fixed(img,i,968,495,896,816,2.01)
  enc.stdin.write(panel.tobytes()*2)
 for i,(l,r) in enumerate(zip(frames(old,492,96),frames(film,492,96))):
  panel=head2.copy()
  for x,img in [(52,l),(972,r)]:
   panel[138:954,x:x+896]=cv2.resize(img[404:914,886:1446],(896,816),interpolation=cv2.INTER_CUBIC)
  enc.stdin.write(panel.tobytes())
 enc.stdin.close();assert enc.wait()==0
 # The preview plays the opening and the fruit exchange with the original sound.
 # Keep the location ambience continuous over the half-speed detail replay.
 af='[1:a]asplit=3[a][b][c];[a]atrim=start=0:end=5.5,asetpts=PTS-STARTPTS,afade=t=out:st=5.38:d=0.12[a0];[b]atrim=start=0.3:end=5.3,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.12,afade=t=out:st=4.88:d=0.12[b0];[c]atrim=start=20.5:end=24.5,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.12,afade=t=out:st=3.78:d=0.22[c0];[a0][b0][c0]concat=n=3:v=0:a=1[aout]'
 run('-i',w/'proof.mp4','-i',film,'-filter_complex',af,'-map','0:v','-map','[aout]','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','+faststart',review)
 assert int(stream(review)['nb_frames'])==348
 run('-i',review,'-f','null','-')
 strip=Image.new('RGB',(1080,3*370-4),'#172127')
 for j,img in enumerate(samples):
  strip.paste(Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)),(0,370*j))
  p=ImageDraw.Draw(strip);y=370*j
  p.rectangle((0,y,128,y+44),fill='#152120')
  p.text((16,y+5),['4.0 s','4.5 s','5.0 s'][j],fill='#f5ecd9',font=font(24,True))
 strip.save(w/'bridge.jpg',quality=97,subsampling=0)
 (w/'review.json').write_text(json.dumps(record,indent=2),encoding='utf8')
 print(review,review.stat().st_size,flush=True)
if __name__=='__main__':make()
