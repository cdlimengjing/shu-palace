"""在 Blender 文本编辑器里把 SHOT 改成 1 至 30 的镜号，Alt P 切换。0 恢复原来的十二台主机。"""
SHOT = 29
import bpy,json
def choose(number):
    S=bpy.context.scene
    D=bpy.data
    rows=json.loads(D.texts["cut.json"].as_string())
    assert S.get("锦城雨歇") and len(rows)==30 and 0<=number<=len(rows)
    # Remove only the camera bindings created at build time. Keep user cues.
    marks=json.loads(D.texts["机位索引.json"].as_string())
    ours={r["camera"] for r in marks["presets"]}|{r["camera"] for r in marks["original"]}
    for mark in list(S.timeline_markers):
        if mark.camera and mark.camera.name in ours:S.timeline_markers.remove(mark)
    if number==0:
        S.use_preview_range=False
        for m in marks["original"]:
            S.timeline_markers.new(m['name'],frame=m['frame']).camera=D.objects[m["camera"]]
        S.frame_set(1)
        S.camera=D.objects[marks['original'][0]['camera']]
    else:
        row=marks["presets"][number-1]
        S.use_preview_range=True
        S.frame_preview_start=1
        S.frame_preview_end=row['last']
        S.frame_preview_start=row['first']
        S.frame_set(row['first'])
        S.camera=D.objects[row['camera']]
        print(row)
    for a in bpy.context.screen.areas if bpy.context.screen else ():
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
    return S.camera.name
if __name__=='__main__':choose(SHOT)
