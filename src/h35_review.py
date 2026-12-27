from pathlib import Path
from PIL import Image
import base64, json,io
root=Path(__file__).resolve().parents[1]
folder=root/'阶段交付/人物试镜·梨摊/Tripo-H3.5'
work=root/'work/h35turn'
def encode(p):
 with Image.open(p) as im:
  buf=io.BytesIO()
  im.convert('RGB').save(buf,format='JPEG',quality=91,subsampling=0,optimize=True)
  return 'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
imgs=[encode(work/f'{i:04d}.png') for i in range(144)]
details=[encode(folder/(k+'.png')) for k in ('近景','侧脸','衣褶')]
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>梨摊主人 · 锦城雨歇</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#181b1a;color:#e8e4d8;font:15px/1.6 "Microsoft Yahei",sans-serif}main{display:grid;grid-template-columns: minmax(0,1.3fr) minmax(330px,1fr);max-width:1320px;margin:auto;align-items:center;min-height:100svh;gap:4vw;padding:2vw}figure{margin:0;position:relative;display:grid;place-items:center;touch-action:none;cursor:grab;user-select:none;background:#292b29;overflow:hidden;border-radius:4px}figure:active{cursor:grabbing}img{width:100%;height:90svh;object-fit:contain;pointer-events:none}section{padding:1em 4%}header{font:13px Georgia,serif;letter-spacing:3px;color:#d4ad78}h1{font:normal clamp(40px,4.2vw,72px) SimSun,serif;letter-spacing:.08em;margin:.4em 0}p{color:#abaea5}button{font:inherit;color:inherit;background:transparent;border:1px solid #525650;padding:9px 16px;cursor:pointer;border-radius:2px}button:hover,button[aria-pressed=true]{background:#e2c598;color:#201c18;border-color:#e2c598}nav{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0}footer{margin-top:32px;padding-top:16px;border-top:1px solid #41433f;font-size:12px;color:#a6a69e;letter-spacing:1px}input{width:100%;accent-color:#e2c598;cursor:ew-resize}label{display:flex;justify-content:space-between;font-size:13px;color:#d9cbb8}output{font-variant-numeric:tabular-nums} @media(max-width:720px){main{grid-template-columns:1fr;padding:12px;gap:0}img{height:55svh}h1{font-size:35px}section{padding:16px 3%}nav{margin:15px 0}footer{margin-top:15px}button{padding:6px 12px}}
</style>
<main><figure id="stage"><img id="photo" draggable="false" alt="梨摊主三维模型环视"></figure><section><header>锦城雨歇　/　人物试镜　01</header><h1>梨摊主人</h1><p>明代成都 · 南街市集</p>
<nav id="modes"><button aria-pressed="true">全身</button><button>面部</button><button>侧脸</button><button>衣褶</button></nav>
<label for="turn">左右拖动全身像，或用方向键旋转<output id="angle"></output></label>
<input id="turn" type="range" min="0" max="143" value="0" aria-label="环视角度">
<nav id="angles"><button>正面</button><button>侧面</button><button>背面</button><button id="play">自动环视</button></nav>
<footer>TRIPO H3.5　/　BLENDER CYCLES<br>4,966,850 三角面　·　4K 颜色贴图<br>静态模型试镜　·　144 个实渲角度　·　未绑定动作</footer>
</section></main>
<script>
const frames=FRAMES,details=DETAILS;
const q=s=>document.querySelector(s),pic=q('#photo'),stage=q('#stage'),bar=q('#turn'),btn=q('#play'),modes=[...q('#modes').children];
let idx=0,timer=null,start=null;
function mode(n){modes.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===n)));pic.src=n===0?frames[idx]:details[n-1];q('#angle').textContent=n?'':(idx*2.5)+'°';bar.value=idx}
function stop(){clearInterval(timer);timer=null;btn.textContent='自动环视'}
function turn(i){idx=((i%144)+144)%144;mode(0)}
modes.forEach((b,i)=>b.onclick=()=>{stop();mode(i)});
[0,36,72].forEach((n,i)=>q('#angles').children[i].onclick=()=>{stop();turn(n)});
btn.onclick=()=>{if(timer){stop();return}turn(idx);timer=setInterval(()=>turn(idx+1),1000/24);btn.textContent='暂停'};
bar.oninput=()=>{stop();turn(+bar.value)};
stage.onpointerdown=e=>{stop();stage.setPointerCapture(e.pointerId);start=[e.clientX,idx]};
stage.onpointermove=e=>{if(start)turn(start[1]+Math.round((e.clientX-start[0])*144/stage.clientWidth))};
stage.onlostpointercapture=()=>start=null;
document.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();stop();turn(idx+(e.key==='ArrowRight'?1:-1))}};
turn(0)
</script></html>"""
(folder/'梨摊主·环视.html').write_text(page.replace('FRAMES',json.dumps(imgs)).replace('DETAILS',json.dumps(details)),encoding='utf8')
