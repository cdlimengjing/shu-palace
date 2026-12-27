<p align="center">
  <strong>简体中文</strong>　 / 　<a href="README.en.md">English</a>
</p>

<p align="center">
  <a href="docs/gallery.md"><img width="100%" src="docs/frames/title.webp" alt="锦城雨歇 · 明代成都蜀王府 | After the Rain"></a>
</p>

<p align="center">
  <strong>明代成都蜀王府 · 三维复原短片</strong><br>
  <em>The Shu Princely Palace in Ming Chengdu</em>
</p>

<p align="center">
  <a href="docs/shots.md"><img src="docs/badges/film.svg" alt="03:00 · 1080p · 24 FPS"></a>
  <a href="docs/engineering.md"><img src="docs/badges/tools.svg" alt="Blender · C++ · Three.js"></a>
</p>

<p align="center">
  <a href="docs/gallery.md">镜头图录</a> &nbsp;·&nbsp; <a href="docs/history.md">复原依据</a> &nbsp;·&nbsp; <a href="docs/production.md">制作手记</a> &nbsp;·&nbsp; <a href="docs/engineering.md">工程指南</a>
</p>

万历年间，一场晨雨落在金水河两岸。镜头跟着挑夫穿过早市，越过石桥，沿王府中轴走到承运殿，最后停在东苑的水榭。

<p align="center">
  <a href="docs/frames/market.webp"><img width="49%" src="docs/frames/market.webp" alt="早市，挑夫从柳树下走向石桥"></a>
  <a href="docs/frames/tea.webp"><img width="49%" src="docs/frames/tea.webp" alt="东苑，侍女端茶穿过水榭"></a>
  <br><sub>00:47　行过早市　　　／　　　02:49　榭上奉茶</sub>
</p>

## 01　人物与步态 · Characters

<p align="center">
  <a href="docs/frames/portrait.webp"><img width="49%" src="docs/frames/portrait.webp" alt="梨摊主的白模、彩模、素描和全息转身"></a>
  <a href="docs/frames/gait.webp"><img width="49%" src="docs/frames/gait.webp" alt="第五版与定稿同步试走，随后是六名角色分组试走"></a>
  <br><sub>00:12　全息转身　　　／　　　00:20　两版试走</sub>
</p>

从一张梨摊主的画像起步，我们用 TripoSR 在本机试模，在 Blender 里做了五版试走。定稿时用 **Tripo Studio** 分别制作梨摊主、饼摊掌柜、脚夫、门卫、文吏和侍女。

换上新衣之后，文吏还能稳稳捧住书卷吗？我们保留了原有的手部动作和书卷位置，再按每个人的身高、鞋底和负重调整落脚时间。片头的全息特写则直接取自梨摊主模型，扫描线沿着眉骨、发髻和衣领起伏。

[早期试镜](docs/试镜说明.txt) · [全息渲染](src/overture_mesh.cpp) · [角色绑定](src/independent_bind.py) · [步态调整](src/cast6_stride.py)

## 02　梁枋与瓦作 · Architecture

<p align="center">
  <a href="docs/frames/assembly.webp"><img width="49%" src="docs/frames/assembly.webp" alt="承运殿从构件装配到雨中全景"></a>
  <a href="docs/frames/roof.webp"><img width="49%" src="docs/frames/roof.webp" alt="承运殿题额和檐下彩画"></a>
  <br><sub>00:00　木构装配　　　／　　　02:00　梁枋与格扇</sub>
</p>

远看，柱网和开间撑起整座殿的秩序。近看，同一排滴水瓦有 **12 种变体**。釉面的缺口、浮雕的磨损和雨水流过的路径各有差别。顺着屋檐往下看，廊下避雨的石面和庭中常有人走的地方，也留下了不同的痕迹。

[木构生成](src/joinery.cpp) · [滴水瓦几何](src/perf_rooftile.cpp) · [材质风化](src/patina.py)

## 03　河流与园池 · Water

![东苑回池，鸭群从荷叶间游过，倒影被水波打散](docs/frames/water.webp)

金水河的水绕过桥墩，在背水处打旋。到了东苑，水面静下来，只有雨点、鱼群和游鸭搅动倒影。回字形水池和护岸有[考古依据](docs/history.md)，这场雨、沿街的铺面和人物的日常则属于艺术推演。

[河流速度场](src/throughflow.cpp) · [池面尾波](src/pond_wake.py) · [岸边垂柳](src/willow.cpp)

## 04　影片档案 · Film Notes

前 30 秒是制作快闪，配乐《起势》。随后 150 秒由 [30 个镜头](docs/shots.md)组成，配乐《重阙》，全片无解说。

本仓库公开剧照、无声片段、制作代码与核验记录。完整影片、场景和原始模型未随库发布，无法仅凭仓库重新渲染全片。

<details>
<summary>如何核对 4,320 帧的交付记录？</summary>

在仓库根目录使用 Python 3.11 或更高版本运行，无需下载影片。

```bash
python tools/master.py
```

该命令核对镜头清单与已有记录。核对视频文件本身需要原始母版，详见[工程指南](docs/engineering.md)。

</details>

[制作与素材署名](evidence/制作与素材说明.txt) · [动作检查](evidence/动作检查.json) · [交付核验](evidence/交付核验.json)
