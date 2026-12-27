"""Verify the final movie, its original frame manifest and final audio independently."""
from independent_master import *
import numpy as np
from collections import Counter
import re
def verify_final():
 out=work/'锦城雨歇·明代成都蜀王府·六代群像·1080P.mp4'
 manifest=json.loads((ROOT/'records/六代群像·全片校验-print.json').read_bytes())
 checksum0=checksum(out)
 assert checksum0==manifest['hash'] and checksum0==json.loads(out.with_suffix('.json').read_bytes())['sha256']
 hashes=manifest['sources'];assert len(hashes)==3600
 reused=json.loads((logs/'reuse.json').read_bytes())
 assert len(reused)==16 and sum(r['frames'] for r in reused.values())==2004
 assert set(reused).isdisjoint(contact)
 for k,row in reused.items():
  s=INDEX[k];assert hashes[s.start-1:s.end]==row['hashes'],k
 shot=INDEX['stove']
 src=json.loads((ROOT/'work/cloud/bounds/CLOUD_RUN_ID.json').read_bytes())
 cloud={i:h for k,i,h in jsonlines(logs/(src['id']+'.ndjson'))if k==shot.key}
 assert [cloud[i]for i in range(1,97)]==hashes[shot.start-1:shot.end]
 probes=json.loads((work/'动作检查.json').read_bytes())
 assert not probes['exceptions']
 assert len(probes['street_4s_5s'])==81
 stats=json.loads(sp.check_output([probe,'-v','error','-show_entries','format=duration,size:stream=codec_name,start_time,duration,width,height,r_frame_rate,nb_frames,channels,sample_rate,color_space,pix_fmt','-of','json',str(out)]))
 v,a=stats['streams']
 assert float(v['start_time'])==float(a['start_time'])==0 and v['nb_frames']=='3600' and float(stats['format']['duration'])==150
 assert a['channels']==2 and v['color_space']=='bt709' and v['pix_fmt']=='yuv420p'
 audio=sp.check_output([ff,'-v','error','-xerror','-i',str(out),'-vn','-ar','48000','-ac','2','-f','f32le','-'])
 track=np.frombuffer(audio,dtype='<f4').reshape(-1,2)
 assert abs(len(track)-7200000)<2048
 rms=20*np.log10(np.maximum(1e-10,np.sqrt(np.mean(track.astype(float)**2,axis=0))))
 assert min(rms)>-60 and np.isfinite(track).all()
 logrows=[]
 for s in CUT:
  logrows.append(dict(shot=s.seq,name=s.label,tc=tc(s.start),frames=s.size,source='原片无损帧' if s.key in reused else '云端六代' if s.key=='stove' else '本机六代',distinct=len(set(hashes[s.start-1:s.end]))))
 data=dict(sha256=checksum0,streams=stats,unique_sources=len(set(hashes)),audio_dbfs=rms.round(2).tolist(),contacts=probes['total'],exceptions=probes['exceptions'],shots=logrows)
 write(work/'全片核验.json',data)
 print('FINAL',checksum0,stats,rms,len(set(hashes)),probes['total'],[s for s in logrows if s['distinct']!=s['frames']])
 status('complete')
if __name__=='__main__':verify_final()
