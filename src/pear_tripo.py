"""Local TripoSR inference. Upstream TSR code & weights are unchanged.
Uses scikit-image Lewiner marching cubes instead of CUDA torchmcubes for
the final zero level set. The tokenizer uses the official local DINO config.
No image outputs are generated here. Inputs with alpha follow TSR's tensor
preprocessing in run.py. Outputs are full XYZ meshes, not image planes.
"""
import os,sys,types,time,hashlib,json,math
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work/triposr'
sys.path.insert(0,str(w/'TripoSR-main'))
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
import numpy as np,torch,trimesh
from PIL import Image
from skimage.measure import marching_cubes
t=time.perf_counter()
def status(*q):print(round(time.perf_counter()-t,2),*q,flush=True)
def cubegen(level,iso):
 v,f,_,_=marching_cubes(level.detach().cpu().contiguous().numpy(),level=iso,gradient_direction='descent',allow_degenerate=False)
 return torch.from_numpy(v[:,::-1].copy()),torch.from_numpy(f.astype('int64').copy())
adapter=types.ModuleType('torchmcubes')
adapter.marching_cubes=cubegen
sys.modules['torchmcubes']=adapter
from tsr.system import TSR
from tsr.models.tokenizers import image as dino
from tsr.utils import resize_foreground
def local_config(repo_id,filename):
 assert (repo_id,filename)==('facebook/dino-vitb16','config.json')
 return str(w/'dino/config.json')
dino.hf_hub_download=local_config
def sha(f):
 with f.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
catalog=json.loads((w/'metadata.json').read_bytes())
ck=sha(w/'weights/model.ckpt')
assert ck==next(o['lfs']['sha256'] for o in catalog['siblings'] if o['rfilename']=='model.ckpt')
status('MODEL',catalog['id'],catalog['sha'],ck)
device='cuda:0' if torch.cuda.is_available() else 'cpu'
status('DEVICE',torch.cuda.get_device_name() if device.startswith('cuda') else device)
model=TSR.from_pretrained(str(w/'weights'),config_name='config.yaml',weight_name='model.ckpt')
model.renderer.set_chunk_size(131072)
model.eval().to(device)
status('READY')
for item in sys.argv[1:]:
 name,ratio,n=item.split(':');ratio=float(ratio);n=int(n)
 source=w/(name+'.png');dest=w/(name+'-%02d-%d'%(round(100*ratio),n));dest.mkdir(exist_ok=True)
 img=Image.open(source)
 assert img.mode=='RGBA'
 # Official foreground padding and plain 50% gray condition.
 rgb=np.asarray(resize_foreground(img,ratio),dtype='float32')/255.
 cond=rgb[:,:,:3]*rgb[:,:,3:4]+.5*(1.-rgb[:,:,3:4])
 status('INPUT',name,img.size,ratio,n)
 with torch.inference_mode():
  code=model([cond],device=device)
  status('TRIPLANE',tuple(code.shape))
  np.save(dest/'planes.npy',code.detach().cpu().numpy())
  mesh=model.extract_mesh(code,True,resolution=n)[0]
 if mesh.volume<0:mesh.invert()
 assert mesh.volume>0 and np.isfinite(mesh.vertices).all()
 mesh.export(dest/'raw.ply')
 # TripoSR is Z up and looks toward +X. Orient the glTF for a +Z viewer.
 display=mesh.copy()
 display.apply_transform(np.array([[0,1,0,0],[0,0,1,0],[1,0,0,0],[0,0,0,1]],dtype=float))
 display.export(dest/'raw.glb')
 info=dict(model=catalog['id'],revision=catalog['sha'],weights_sha256=ck,input=name+'.png',input_sha256=sha(source),foreground=ratio,grid=n,threshold=25.,vertices=len(mesh.vertices),triangles=len(mesh.faces),bounds=mesh.bounds.tolist(),volume=mesh.volume,is_watertight=mesh.is_watertight,device=torch.cuda.get_device_name() if device.startswith('cuda') else device,peak_memory_MiB=round(torch.cuda.max_memory_allocated()/(2**20)) if device.startswith('cuda') else 0)
 status('GENERATED',info)
 (dest/'report.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
 torch.cuda.empty_cache()
