<h1 align="center">锦城雨歇 · 明代成都蜀王府</h1>

<p align="center">
  <strong>雨中的成都，约公元 1600 年</strong><br>
  <em>After the Rain · A 3D Reconstruction of the Shu Princely Palace in Ming Chengdu</em>
</p>

<p align="center">
  <a href="docs/frames/hall.webp"><img src="docs/frames/hall.webp" width="100%" alt="从承运门望向承运殿，雨水打湿殿前石路，行人穿过庭院"></a>
</p>

<p align="center">
  <strong>03:00</strong>　·　1920 × 1080　·　24 fps　·　30 个正片镜头　·　双声道原声与配乐
</p>

<p align="center">
  <a href="docs/shots.md">逐镜时码</a>　·　
  <a href="docs/history.md">史料与考古</a>　·　
  <a href="docs/production.md">制作复盘</a>　·　
  <a href="docs/engineering.md">工程指南</a>　·　
  <a href="evidence/制作与素材说明.txt">素材与署名</a>
</p>

如果从万历年间成都的一处早市出发，走到蜀王府的承运殿前，沿途能看见什么？

《锦城雨歇》把镜头放到行人的视线上。先从蒸笼升起的热气和梨摊前的问价声中穿过去，沿金水河走到桥头，再抬头看重檐下的题额。过了正殿，镜头转向书案、廊下候见的文吏和东苑水边的一盏茶。

前 **30 秒**展示模型如何进入画面，接下来的 **150 秒**沿街入府。以下剧照和三段无声动图均取自成片。完整影片未随仓库发布。

## 从街市到东苑

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/frames/market.webp"><img src="docs/frames/market.webp" alt="挑夫沿着湿石路向桥边走去"></a><br><sub>00:47　行过早市</sub></td>
    <td width="50%" align="center"><a href="docs/frames/city.webp"><img src="docs/frames/city.webp" alt="从空中俯瞰城墙、水道与府内中轴"></a><br><sub>01:06　御河转折</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="docs/frames/gate.webp"><img src="docs/frames/gate.webp" alt="从桥面仰望棂星门"></a><br><sub>01:25　仰看棂星门</sub></td>
    <td align="center"><a href="docs/frames/court.webp"><img src="docs/frames/court.webp" alt="扫帚沿着花台边缘拢起湿叶"></a><br><sub>01:42　西庑扫花</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="docs/frames/roof.webp"><img src="docs/frames/roof.webp" alt="承运殿匾额与檐下彩画"></a><br><sub>02:00　梁枋与格扇</sub></td>
    <td align="center"><a href="docs/frames/library.webp"><img src="docs/frames/library.webp" alt="书案、卷轴与透过格窗的天光"></a><br><sub>02:21　书房清供</sub></td>
  </tr>
  <tr>
    <td align="center"><a href="docs/frames/water.webp"><img src="docs/frames/water.webp" alt="鸭群穿过荷叶间的倒影"></a><br><sub>02:40　回池芙蓉</sub></td>
    <td align="center"><a href="docs/frames/tea.webp"><img src="docs/frames/tea.webp" alt="水榭中侍女端茶行过柱间"></a><br><sub>02:49　榭上奉茶</sub></td>
  </tr>
</table>

### 这座王府，有多少可以考证？

选择约 1600 年，是为了表现《四川总志》记载的 1608 年东府火灾与 1613 年承运殿、承运门等处火灾之前的府城。影片把证据较充分的空间关系和需要推演的生活细节分开处理。

- **遗迹可见**　东部苑囿曾发现转折的水道、红砂石护岸、桥墩和环绕台榭的回字形水池。它们决定了镜头从哪里临水、在哪里转弯。
- **文献可循**　地方志、王府规制和相关研究为金水河三桥、门殿次序和建筑用色提供依据。文献所记的初制不能直接当作万历年间的实测尺寸。
- **艺术推演**　商铺逐户的位置、人物容貌、书案陈设和这场初秋晨雨由创作设定。东苑遗迹也不足以证明西苑与它完全对称。

[查看分项可信度、原始文献与考古资料 →](docs/history.md)

## 一座殿如何落成

![承运殿从构件线框、白模、分色到雨中实景的四秒装配动画](docs/frames/assembly.webp)

*片头 00:00–00:04 · 承运殿从构件装配到实景。*

大殿的秩序来自轴线、开间和柱网，年代感则来自局部。以一块滴水瓦为例，纹饰与瓦身共用连续曲面。程序生成 12 种变体，分别记录浮雕、釉面破损和雨水冲刷路径。近看能辨认瓦口的差异，退回庭院仍能看清整条檐线。

同一场雨在两处水面留下不同的痕迹。金水河以驳岸和桥墩约束流向，桥墩背后有回流；东苑池面主要受雨滴、水鸟和鱼群扰动。沿岸柳枝的下垂幅度则取决于枝长、负重和着生高度。

[木构装配](src/joinery.cpp) · [滴水瓦几何](src/perf_rooftile.cpp) · [材质风化](src/patina.py) · [垂柳](src/willow.cpp) · [河流速度场](src/throughflow.cpp) · [池面尾波](src/pond_wake.py)

## 从一个梨摊主到六种人物

![梨摊主依次切换白模、彩模、素描与全息视图，镜头由面部拉到全身](docs/frames/portrait.webp)

*片头 00:12–00:18 · 同一角色的白模、彩模、素描和全息转身。*

最早的试验从一张人物图开始，用本机 TripoSR 重建体积，在 Blender 中经过五轮试走，调整脸型、衣褶和落脚。定稿使用 Tripo Studio 制作梨摊主、饼摊掌柜、脚夫、门卫、文吏和侍女六个独立原型。

全息镜头读取梨摊主原始模型的 **4,966,850 个三角面**。C++ 计算视角下的深度、法线和贴图坐标，扫描线随眉骨、发髻与衣领转折。这个数字描述的是单个展示模型，街上的群演另按拍摄距离分配细节。

![第五版与定稿人物同机位试走，随后是市井人物和府内人物分组行走](docs/frames/gait.webp)

*片头 00:20–00:23.5 · 两版同步试走与六人分组测试。*

换完人物，最容易出问题的是手和脚。捧卷的文吏需要在走动中保持双手与书卷相对稳定；同一套步态换上不同鞋底，脚掌支点也会变化。最终保留已通过检查的手部和持物动作，依据身高、步长、鞋底和石路重算支撑期，再单独调整前襟与袖口。

[早期试镜记录](docs/试镜说明.txt) · [角色绑定](src/independent_bind.py) · [步态适配](src/cast6_stride.py) · [全息光栅化](src/overture_mesh.cpp) · [表面着色](src/overture_scan.py)

## 声音与剪辑

| 段落 | 音乐设计 | 实现 |
|---|---|---|
| 00:00–00:30 《起势》 | 120 BPM，每拍 12 帧。全息亮起前留半拍，14.25 秒落重鼓，28 秒收束到片名。 | [编曲](src/palace_pulse.py) · [快闪剪辑](src/overture_cut.py) |
| 00:30–03:00 《重阙》 | 80 BPM，共 50 小节。圆号与低铜管领奏，殿前加入定音鼓，书房和园林收轻，尾声回到主旋律。 | [管弦编排](src/palace_ceremony.py) · [现场声混音](src/palace_mix.py) |

全片无解说。雨声、水流、街市人声、脚步与器物声随镜头距离变化。乐器采样来自 VSCO 2 Community Edition，步态参考与声音素材的来源见[制作与素材说明](evidence/制作与素材说明.txt)。

## 工程与核验

六代人物更新集中在观众能分辨动作和服饰的镜头。**14 镜更新了 1,596 帧，16 镜沿用了 2,004 帧**，复用量占正片的 55.7%。这是帧数比例，实际耗时还取决于每个场景的复杂度。

| 检查对象 | 记录 | 证据 |
|---|---|---|
| 群演与持物 | 检查开场 81 名重点行人的位移，执行 2,448 次接触检查。自动检查只覆盖指定人物与接触点。 | [动作检查](evidence/动作检查.json) |
| 正片 | 30 镜共 3,600 帧，各镜头的时码和来源可查。 | [镜头表](docs/shots.md) · [正片核验](evidence/全片核验.json) |
| 最终封装 | 片头 720 帧与正片 3,600 帧分别对照，合计 4,320 帧，音画均为 180 秒。 | [交付核验](evidence/交付核验.json) |

### 在本地检查归档

克隆后，在仓库根目录使用 Python 3.11 或更高版本运行以下命令。无需下载媒体、安装 Blender 或连接云服务。

```bash
python tools/master.py
```

这条命令核对镜头清单和既有检查记录。持有原始终版文件时，可进一步[校验影片、拆分片头和正片](docs/engineering.md)。

> **仓库范围**　这里保存制作源码、研究笔记、成片预览与核验数据。原始 Blender 场景、角色模型、贴图和音频分轨未随库发布，无法仅凭仓库重新渲染全片。部分历史脚本依赖原制作目录或会写入文件，云端执行入口已禁用。

[工程目录与依赖](docs/engineering.md) · [完整制作复盘](docs/production.md) · [步态数据与第三方素材署名](evidence/制作与素材说明.txt)
