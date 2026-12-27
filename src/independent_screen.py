"""Same-frame comparison. Sample the identical window from both sources at 24 Hz."""
from independent_master import *
v5=ROOT/'阶段交付/锦城雨歇·完整版/锦城雨歇·明代成都蜀王府·第五版·开场与动作修订·1080P.mp4'
def compare(first='market',last='craft',n=None):
 a,b=INDEX[first],INDEX[last]
 steps=(b.end+1-a.start) if n is None else n
 assert steps<=(b.end+1-a.start) and a.key=='market'
 source=work/'审片'/f'{a.label}·六代·{steps}帧.mp4'
 if first==last and steps==a.size:source=work/'审片'/f'{a.seq:02d}·{a.label}.mp4'
 else:encode(source,a.start,a.start+steps-1)
 result=work/'审片'/f'{a.label}·五六代同步对比·{steps}帧.mp4'
 def label(name,x):
  return f"drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':text='{name}':x={x}:y=46:fontsize=32:fontcolor=0xffefcf:shadowx=0:shadowy=1:shadowcolor=black@0.8"
 # Identical track, then two locked fields on the pear bundle and porcelain bowl.
 crop="crop=w=960:h=1080:x='if(lt(n,132),948-3.85*n,if(lt(n,228),816,382))':y=0"
 vf=f"[0:v]setpts=PTS-STARTPTS,{crop}[a];[1:v]setpts=PTS-STARTPTS,{crop}[b];[a][b]hstack=shortest=1,drawbox=x=959:y=0:w=2:h=ih:c=0xe7d8b8@0.76:t=fill,"+label('第五版',48)+","+label('六代群像',1008)+"[v]"
 sp.run([ff,'-v','error','-y','-ss',str((a.start-1)/24),'-t',str(steps/24),'-i',str(v5),'-i',str(source),'-filter_complex',vf,'-map','[v]','-map','1:a','-c:a','copy','-c:v','libx264','-preset','fast','-threads','4','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','comment=Walk phase adapted from C. Fukuchi, R. Fukuchi and M. Duarte, WBDS 31C + 31S, doi:10.6084/m9.figshare.5722711.v6, CC BY 4.0.',str(result)],check=True)
 hashes=[l.split(',')[-1].strip()for l in sp.check_output([ff,'-v','error','-xerror','-i',str(result),'-an','-f','framemd5','-']).decode().splitlines() if not l.startswith('#')]
 assert len(hashes)==steps==len(set(hashes))
 print(result,steps,checksum(result))
if __name__=='__main__':compare('market',sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None)

