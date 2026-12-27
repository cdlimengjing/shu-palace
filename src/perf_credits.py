"""Readable, sidecar credits. No estimates about compute costs or total tokens."""
from pathlib import Path
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'阶段交付/锦城雨歇·完整版'
folder=ROOT/'work/performance'
OUT.mkdir(exist_ok=True,parents=True)
def record(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
catalog=record(folder/'gait.json')
doi=record(folder/'doi.json')['data']['attributes']
assert doi['rightsList'][0]['rightsIdentifier']=='cc-by-4.0'
assert catalog['doi']==doi['doi']+'.v6'
assert len(doi['creators'])==3 and catalog['title']==doi['titles'][0]['title']
files=[f for f in catalog['files'] if 'walkO02' in f['name'] and (folder/f['name']).exists()]
mix=record(ROOT/'work/mixK/sound.json')
assert len(mix['sources'])==14
r=['锦城雨歇　·　明代成都蜀王府','复原说明与素材致谢','','一　影片中的成都','',
'时间设在约公元 1600 年，明万历年间，初秋。镜头从城南街市过金水河，沿府门和中轴进入承运殿，再转入书房和东部水苑，最后回望成都。雨从密到疏，清晨的天气是为影片设计的。',
'',
'宫墙、南北中轴、入口桥群、门殿先后和东部水苑参考了文献与考古资料。金水河的主流与桥墩背水面采用不同流速。内苑池面以雨圈、风、水鸟与游鱼引起的局部波纹为主。流速和气象来自场景模拟。',
'',
'上部建筑的详细做法、釉色和纹样，街巷店铺的逐户位置，人物衣貌、动作、器用和书画陈设，均含艺术推演。书房里的杜诗和书名用于交代阅读情境。画面不能用作精确测绘图、蜀藩藏书目录或同时代实录。','',
'二　历史资料','']
history=(ROOT.parent/'history.md').read_text('utf8')
for title,url in re.findall(r'\d+\. \[([^\]]+)\]\((https?://[^)]+)\)',history):
 r.extend((title,url,''))
assert len([i for i in r if i.startswith('http')])>=6
r.extend(['三　行走动作数据与人物','','、'.join(i['name'] for i in doi['creators']),catalog['title'],'https://doi.org/'+catalog['doi'],'Creative Commons Attribution 4.0 International (CC BY 4.0)','https://creativecommons.org/licenses/by/4.0/','',
'使用 WBDS 31、36 号参与者的地面慢行与常速步行片段。提取并对齐承重、骨盆起伏和转动的相位，再按角色身高、步距、负载、路面与足底支撑约束调整。手势、道具交互、视线与群体走位另行制作。并非全身动捕。数据作者未对本片作任何背书。','',
'The overground walking data were processed, phase-aligned and adapted to animated characters. No endorsement is implied.','','动作参考文献','https://doi.org/10.1371/journal.pone.0010047','https://doi.org/10.1016/j.cub.2018.03.008','','人物头部和手部采用 MPFB / MakeHuman 的 CC0 基础网格与形变数据，并在角色上调整骨相、姿势和表情。','','四　书画、字形和材质','',
'克利夫兰艺术博物馆开放馆藏。下列画作均为 CC0，影片按构图裁切、装裱及调整色调，用于时代陈设。'])
for code in ['1962.43','1968.213','1975.94']:
 a=record(ROOT/f'assets/paintings/{code}.json')
 assert a['share_license_status']=='CC0'
 r.extend(['',a['creators'][0]['name_in_original_language']+'　'+a['title']+'　'+a['creation_date'],a['url']])
r+=['','杜甫《堂成》《江村》《客至》《南鄰》用于书册。街市题字部分使用 Ma Shan Zheng（The Ma Shan Zheng Project Authors，SIL Open Font License 1.1）。书册字形经排版后转为模型，成片不附字体文件。','https://github.com/googlefonts/mashanzheng','','部分木石、植被、食物和天空素材取自 Poly Haven 资产库。','https://polyhaven.com/license','','五　声音','','全片无解说，按镜头距离混合雨声、水流、街市人声、脚步与器物声。以下为声音工程登记的 Freesound 原始素材，均标为 CC0，另含自行合成的雷声、落滴等拟音。声场是为场景重建的。','https://creativecommons.org/publicdomain/zero/1.0/']
for key,entry in mix['sources'].items():
 assert 'creativecommons.org/publicdomain/zero/1.0/' in entry['license']
 path=ROOT/f'assets/sound/{key}.mp3'
 assert path.exists() and sha(path)==entry['sha256'],key
 r+=['',entry['author']+'　'+entry['title'],entry['url']]
r+=['','六　制作与交互','',
'正片由 Blender / Cycles 渲染，结合 C++ 生成的构件、流场与调色处理。水面反光借鉴 cpp-3d-styles 第 581 例关于偏振与观察方向的原理。','https://github.com/petergpt/cpp-3d-styles','',
'附带的“檐前滴水”离线模型采用 Three.js 展示，与成片共用十二种瓦面几何数据。实时光照和电影光照有差异。Three.js 的 MIT 许可随查看器内嵌。','https://threejs.org/','']
p=OUT/'复原说明与素材致谢.txt';p.write_text('\n'.join(r),encoding='utf-8-sig')
print('verified',len(mix['sources']),'audio files',len(r),'lines',p.stat().st_size)
