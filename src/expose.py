"""Second unit. A take has its own camera, uses source-time physics, and outputs local frame numbers.
blender -b JinCheng-150.blend -P src/expose.py -- extra 2560 24 fruit
Multiple names and the options preview, cpu and texlim can follow."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
exec(compile((root/'src/core.py').read_text(encoding='utf8'),'core.py','exec'),globals())
args=sys.argv[sys.argv.index('--')+1:]
dest,width,spp=args[:3];width=int(width);spp=int(spp)
# Blender instances may start in separate PowerShell sessions. Acquire a per-project
# OS lock for the entire GPU job before initialising Cycles. The lock expires with
# the process even on a driver reset. This never waits on a stale log file.
def gpu_exclusive():
 stream=(root/'work/gpu.lock').open('a+b')
 stream.seek(0,2)
 if stream.tell()==0:
  stream.write(b'0');stream.flush()
 stream.seek(0)
 if os.name=='nt':
  import msvcrt,errno
  since=time.perf_counter();warn=False
  while True:
   try:
    msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1);break
   except OSError as e:
    if e.errno not in (errno.EACCES,errno.EAGAIN,errno.EDEADLK):raise
    if not warn:note('GPU_QUEUE','waiting for an active camera');warn=True
    if time.perf_counter()-since>18000:raise TimeoutError('Local GPU still busy')
    time.sleep(3)
 else:
  import fcntl
  fcntl.flock(stream,fcntl.LOCK_EX)
 return stream
if 'cpu' not in args:serial_gpu=gpu_exclusive()
if 'cpu' in args:
 S.cycles.device='CPU';S.cycles.denoising_use_gpu=False;S.render.threads_mode='FIXED';S.render.threads=10
else:gpu();S.cycles.denoising_use_gpu=True
S.cycles.denoiser='OPENIMAGEDENOISE';S.cycles.samples=spp
S.cycles.adaptive_min_samples=max(2,spp//4)
S.render.resolution_percentage=100
S.render.resolution_x=width;S.render.resolution_y=width*9//16
S.render.use_motion_blur='static' not in args
S.render.use_persistent_data=True
S.cycles.use_adaptive_sampling=True
if width<1700:
 S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2;S.cycles.max_bounces=4
 if 'cpu' in args:S.cycles.diffuse_bounces=1
if 'economy' in args:S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
if 'cpu' in args:args.append('texlim')
takes={v[0]:v for v in json.loads((root/'records/takes.json').read_bytes())}
normal={int(o.name[:2]):o for o in S.objects if o.type=='CAMERA' and o.name[:2].isdigit() and '｜' in o.name}
S.timeline_markers.clear()
if 'rear' in args and any(opt.startswith('rear_') for opt in args):run('nearward')
if 'courtyard' in args and 'focus_test' in args:run('life_camera')
if not D.objects.get('南街 · 浅洼雨水') or not D.objects['南街 · 浅洼雨水'].data.materials[0].name.startswith('南街 · 清水薄层'):
 if 'deepglass' not in args and any(key in args for key in ['bridge','market','stove','fruit','craft','lion','side']):run('puddles')
if not D.collections.get('38｜街市纵深') and 'barelane' not in args and any(key in args for key in ('market','bridge','fruit','stove','craft','lion','side','street')):run('streetlife')
if not S.get('群演数') and any(k in args for k in ('main2','main12','east','rear')) and D.collections.get('42｜王府执事 · 值守与递送'):
 run('skyline')
run('budget')
def garden_lens(key):
 # Keep the animated rotation of a polarising filter on the low travelling camera only.
 # Other units have a fixed, neutral filter. Do not reuse a different camera's viewpoint.
 me=D.objects['回字水池 · 随风'].data
 origin=D.materials['双水 · 浅影']
 if key not in ('park','terrace') or 'spinning' in args:
  me.materials[0]=origin
  return
 label='回池 · 高机位实景反射'
 second=D.materials.get(label)
 if second is None:
  second=origin.copy();second.name=label
  nt=second.node_tree
  output=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
  shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
  nt.links.new(shader.outputs[0],output.inputs[0])
  note('FIXED ANALYSER',key)
 me.materials[0]=second
def setprofile(key,number,code):
 global activeShot
 activeShot=-1
 garden_lens(key)
 for o in S.objects:
  if o.type!='LIGHT':continue
  if o.name.startswith('门洞 · '):o.hide_render=code!='gate'
  if o.name.startswith('榭下 · '):o.hide_render=key!='terrace'
  if o.name.startswith('殿内 · '):o.hide_render=key not in ('main8','painting','throne')
  if o.name.startswith('书阁 · '):o.hide_render=key not in ('library','main9')
  if o.name.startswith('沿河 · 街光'):o.hide_render=code not in ('food','bank')
 if code=='bank':run('indirect')
 if key=='street':run('market_light')
 vis([0,1,133,241,361,481,625,769,865,937,1009,1129,1249][number])
 for o,(x,y,z,c,n) in visited.items():
  if c.startswith(('41','42','43','44','45','46')):
   if c.startswith(('41','42','43')):o.hide_render=key not in ('main5','main6','courtyard','main2','east','main12','rear','bracket','column','main7')
   if c.startswith(('44','45')):o.hide_render=key not in ('gate','main4','main2','east','main12','rear','side','main5')
   if c.startswith('46'):o.hide_render=key not in ('park','main2','east','main12','rear')
   if number in (2,12) and key!='street':
    if c.startswith(('42','43','45')):o.hide_render=True
    if n.startswith(('庭植 · 草汀','庭植 · 野蕨','庭植 · 野草','花台 · 露根','庭菊 ·','庭下 ·')):o.hide_render=True
    if n.startswith(('庭植 · 矮丛','庭植 · 苔石')) and key!='rear':o.hide_render=True
    if n.startswith('庭植 · 芙蓉') and key in ('main12','east'):o.hide_render=True
   elif c.startswith('46') and key=='park':o.hide_render=x<0 or y<190 or n.startswith(('庭菊 ·','庭植 · 草汀','庭植 · 野蕨','庭植 · 野草'))
  if c.startswith('47'):o.hide_render=key not in ('park','terrace','pool','servants')
  if c.startswith('46c'):o.hide_render=key not in ('park','main2','main12','east','rear','terrace','servants','pool')
  if c.startswith(('53','54')):
   o.hide_render=key not in ('park','pool','terrace','servants','rear','east','main12','main2') or c.startswith('54') and key in ('main2','main12','east')
  if c.startswith('52'):
   skyline=key in ('main2','main12','east','rear')
   if c=='52a':o.hide_render=True
   elif c=='52b':o.hide_render=not(skyline or key in ('park','pool','terrace','servants','main4','street','main3','main6','main5'))
   elif c=='52c':o.hide_render=not(skyline or key in ('park','street'))
   elif c=='52d':o.hide_render=not(skyline or key in ('side','street','bridge','market','lion','main3','main4'))
   else:o.hide_render=not(skyline or key=='street' and c=='52e')
  if c.startswith('51'):o.hide_render=key not in ('pool','servants','terrace','park','rear','east','main12','main2')
  if c.startswith('50'):
   distant=key in ('main2','rear','east','main12')
   local=key in ('park','pool','servants','terrace')
   street=key in ('main3','main4','bridge','street','side','market','fruit','stove','craft','lion','gate')
   here=key in ('main5','main6','courtyard','column','main7','bracket')
   keep=distant or local and (14<x<404 and 53<y<496) or street and abs(x)<389 and y< -116 or here and abs(x)<219 and -174<y<109
   if c=='50c':keep=(local and 92<x<217 and 204<y<357) or street and y< -175 and abs(x)<116
   if c=='50d':keep=distant or (local and y>224)
   if c=='50b' and key=='rear':keep=abs(x)<410 and y>-68
   if c=='50b' and key=='terrace':keep=27<x<327 and y>223
   if c=='50b' and key in ('stove','craft','fruit'):keep=0<x<258 and -275<y< -175
   o.hide_render=not keep
  if c.startswith('49'):o.hide_render=key not in ('main2','main4','rear','east','main12','gate','bracket','main5','main6','column','courtyard','main7','main8','library','painting','throne')
  if c.startswith('48'):o.hide_render=key not in ('main2','east','rear','main12')
  if c.startswith('31'):
   if code=='park':v=209<y<340
   elif code=='street':v=-373<y<-244
   elif code=='court' or code=='col':v=-118<y<10
   elif code in ('gate','side'):v=-215<y<-143 or -250<y<-217
   elif code=='lion':v=-291<y<-173
   elif code in ('bank','food'):v=-256<y<-194 and -104<x<77
   else:v=False
   if n.startswith('岸草 · 交错'):v=code in ('bank','food','lion','side')
   o.hide_render=not v
  if c.startswith('33'):o.hide_render=key not in ('library','main9') and not (n.startswith(('槛窗','西山 · ')) and number in (2,5,6,7,8,12))
  if c.startswith('62'):o.hide_render=key not in ('street','bridge','market','stove','fruit','craft','lion','side','main3','main2','east','main12')
  if c.startswith('61'):o.hide_render=key not in ('street','bridge','market','lion','side','main3','main2','east','main12')
  if c.startswith('60'):o.hide_render=key not in ('street','bridge','market','lion','side','main4','main3','main2','east','main12')
  if c.startswith('59'):
   if c=='59a':o.hide_render=key not in ('lion','side','bridge','market')
   elif c in ('59b','59c'):o.hide_render=key not in ('bridge','market','stove','fruit','craft','lion')
   elif c=='59d':o.hide_render=key not in ('main3','side')
  if c.startswith('58'):o.hide_render=key not in ('street','bridge','stove','fruit','craft','market','lion','side','main3','main2','east','main12')
  if c.startswith('57'):o.hide_render=key not in ('main3','bridge','market','side','main4','lion')
  if c.startswith('55'):o.hide_render=key not in ('library','main9','rear','east','main12','main2','main6')
  if c.startswith('56'):o.hide_render=key not in ('main8','painting','throne','main6','main5','column')
  if c.startswith('38'):
   if n.startswith('东街 · 过客') or n.startswith('东街 · 足'):o.hide_render=code not in ('bank','food','lion','side')
   else:o.hide_render=code not in ('street','bank','food','lion','side')
  if c.startswith('36'):
   o.hide_render=(code not in ('street','sky') and key not in ('main2','main12')) or code=='sky' and key=='rear' and not n.startswith(('寝殿','街市'))
  if c.startswith('37'):
   o.hide_render=code not in ('street','sky','park') and key!='main2'
   if n.startswith('内廷'):o.hide_render=code!='sky' and key!='main2'
   if n.startswith('庭阴'):o.hide_render=(code=='sky' and abs(y)>550 or code=='street' and y>-84 or code=='park' and (y<60 or x<0)) or code not in ('street','sky','park') and key!='main2'
  if c.startswith('35'):
   o.hide_render=code not in ('interior','col','court','gate','street','sky')
  if c.startswith('34'):
   o.hide_render=code not in ('bank','food','lion','street','side')
  if code in ['street','sky']:
   if code=='street':
    if c.startswith('28') or (c.startswith('18') and n.startswith(('过街','摊头','沿河','贮水','檐下'))):o.hide_render=False
    if c.startswith('14') and n.startswith('川西合院') and abs(x)>670:o.hide_render=True
    if c.startswith('16') and (abs(x)>589 or y< -424):o.hide_render=True
   continue
  if code=='park':
   if c.startswith('10') and n.startswith(('承运殿','承运门')):o.hide_render=False
   if c.startswith('15'):o.hide_render=False
  if code in ('food','bank','lion'):
   # The reverse shore shot must include the southern roofs behind the shops.
   if key in ('bridge','fruit','craft','stove'):
    if c.startswith('16') and (-554<y<-234 and -279<x<312):o.hide_render=False
    if c.startswith('14') and (n.startswith('川西合院') and abs(x)<466 and -897<y<-371):o.hide_render=False
    if c.startswith('27') and '里巷' in n:o.hide_render=False
   if code=='food':
    if c.startswith('16') and (x<0 or x>311 or y> -155 or y< -330):o.hide_render=True
    if key=='fruit' and c.startswith('16') and 73<x<310 and -258<y< -146:o.hide_render=False
    if c.startswith('14') or c.startswith('27'):o.hide_render=key!='fruit' or c.startswith('14') and (x<0 or y< -470 or x>579 or y>76)
    if c.startswith('26') and n.startswith('河'):o.hide_render=True
   if code=='lion':
    if c.startswith('10') and n.startswith(('承运门','承运殿')):o.hide_render=False
    if c.startswith('28'):o.hide_render=False
  if code=='side':
   # Re-open the southern row of stalls, market street and its occupied skyline
   # in the reverse view along the bridge. The court interior stays culled.
   if c.startswith(('18','27','34')):o.hide_render=False
   if c.startswith('14') and n.startswith('川西合院'):o.hide_render=not (abs(x)<466 and -961<y<-363)
   if c.startswith('36'):o.hide_render=not n.startswith(('街市','城南','临铺','寝殿 · 瓦垄 · 里巷','寝殿 · 瓦垄 · 礼仪'))
   if c.startswith('37'):o.hide_render=n.startswith('内廷') or (n.startswith('庭阴') and (abs(x)>350 or y>-149))
   if c.startswith('16') and y<-242 and abs(x)<297:o.hide_render=False
   if c.startswith('28'):o.hide_render=False
   if c.startswith('16') and y< -151 and abs(x)<166:o.hide_render=False
  if code=='gate':
   if c.startswith('19b') and y<-193.5 and abs(x)<5:o.hide_render=True
   if c.startswith('24') and '丹墀' in n:o.hide_render=False
  if code in ('col','court','interior'):
   if c.startswith('23') or n=='前殿 · 屏座书案':o.hide_render=False
   if n in ('缠枝勾头 · 窑口','望板 · 木钉与椽头'):o.hide_render=code!='col'
   if code=='interior' and c.startswith(('16','17','14','24','26','11','13','19b','18')):o.hide_render=True
  if code in ('bank','food') and c.startswith('17') and n.startswith('秋荷'):o.hide_render=y>0
 # A split carved body and its original seat always travel together.
 for suffix,side in (('','西'),('.001','东')):
  seat=D.objects.get('石狮 · 桥南'+suffix);lion=D.objects.get('桥南 · 青石狮 '+side)
  if seat and lion:
   lion.hide_render=seat.hide_render
   D.objects['桥南 · 须弥座卷草与仰覆莲 '+side].hide_render=seat.hide_render
   assert key not in ('lion','side') or not seat.hide_render
 if 'cpu' in args:S.cycles.texture_limit_render='512'
def take(key):
 row=takes[key];_,name,n,start,number=row[:5]
 code=row[12] if len(row)>5 else 'sky' if number==12 else 'principal'
 folder=root/dest/key if dest!='frames' else root/dest
 folder.mkdir(parents=True,exist_ok=True)
 cam=D.objects['镜 · '+key] if len(row)>5 and row[5] is not None else normal[number]
 S.camera=cam
 setprofile(key,number,code)
 if 'compact' in args:run('set_holdout')
 frameids=range(1,n+1)
 if 'preview' in args:frameids=[max(1,n//2)] if 'single' in args else [1,n//2,n]
 if 'slice' in args:
  ab=args.index('slice');frameids=[int(v) for v in args[ab+1].split(',')]
 for i in frameids:
  destfile=folder/('%04d.png'%(start+i-1 if dest=='frames' else i))
  if 'skip' in args and destfile.is_file() and destfile.stat().st_size>10000:
   with destfile.open('rb') as f:
    f.seek(16);ww=int.from_bytes(f.read(4),'big');f.seek(-12,2)
    if ww==width and f.read()==b'\x00\x00\x00\x00IEND\xaeB\x60\x82':continue
  ini=time.perf_counter()
  S.frame_set(start+i-1);S.camera=cam;S.render.filepath=str(destfile)
  b.ops.render.render(write_still=True)
  note('TAKE',key,i,'origin',S.frame_current,cam.name,width,spp,'sec',round(time.perf_counter()-ini,3))
for key in args[3:]:
 if key in takes:take(key)
note('ALL_DONE')
