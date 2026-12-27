"""Temporary headless Blender host for the official Tripo Bridge 1.1."""
from pathlib import Path
import bpy as b, sys, time, queue, functools, os, hashlib
root=Path(__file__).resolve().parents[1]
w=root/'work/cast6'
sys.path.insert(0,str(w/'bridge'))
from Tripo3d_Blender_Bridge.core import ws_server as ws, task
ws.serve=functools.partial(ws.serve,origins=['https://studio.tripo3d.com'])
out=w/'incoming';out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
class QueueTimers:
 def __init__(self):self.q=queue.Queue()
 def register(self,cb,first_interval=0):self.q.put(cb)
timers=QueueTimers()
mgr=task.TaskManager()
received=set()
original=ws.loader._import_model_file
def save_and_import(file_path,file_format,model_name=None):
 p=Path(file_path)
 if p.suffix.lower() not in ('.glb','.fbx','.zip'):raise ValueError('Unexpected file type')
 with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 target=out/(h[:18]+p.suffix.lower())
 if not target.exists():os.link(p,target)
 print('RECEIVED',target.name,p.stat().st_size,str(model_name)[:70],flush=True)
 result=original(file_path,file_format,model_name)
 received.add(h)
 print('IMPORTED',len(received),[(ob.name,len(ob.data.polygons))for ob in b.context.scene.objects if ob.type=='MESH'],flush=True)
 return result
ws.loader._import_model_file=save_and_import
import asyncio,traceback,threading
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
mgr.start()
mgr.ws_server._import_tasks=ws.ImportTaskManager(timers)
deadline=time.monotonic()+1200
flag=w/'pause-bridge.txt'
time.sleep(2)
if not ws.Server._server:
 traceback.print_stack(sys._current_frames()[mgr.ws_thread.ident])
 print('Waiting for bridge',flush=True)
try:
 last=None
 while time.monotonic()<deadline and mgr.ws_thread.is_alive() and not flag.exists():
  connected=mgr.ws_server.has_connections()
  if connected!=last:print('CONNECTED',connected,flush=True);last=connected
  try:cb=timers.q.get(timeout=.35)
  except queue.Empty:continue
  cb()
  b.ops.wm.read_factory_settings(use_empty=True)
  if len(received)>=5:time.sleep(1);break
finally:
 print('BRIDGE STOP',mgr.stop(),flush=True)
