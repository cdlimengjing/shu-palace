# 工程指南与母版工具

[返回项目首页](../README.md) · [镜头图录](gallery.md) · [制作复盘](production.md) · [终版镜头表](shots.md)

## 校验与拆分

在仓库根目录用 Python 3.11 以上版本运行。第一条命令无需模型或媒体，其他命令需要 FFmpeg、FFprobe 和原封不动的 180 秒终版。将 master.mp4 换为终版路径。

```sh
python tools/master.py
python tools/master.py master.mp4
python tools/master.py master.mp4 --extract intro --out intro.mp4
python tools/master.py master.mp4 --extract feature --out feature.mp4
```

工具检查 SHA-256、格式、音画长度并完整解码，拒绝覆盖已有文件。拆分时直接复制视频流，音频按时间精剪并重新编码，快闪末尾做 0.75 秒淡出。拆出的正片包含终版配乐，不能取回独立环境声。交付报告中的短片哈希对应当时单独导出的文件，重新封装的文件哈希会变化。

## 工程索引

| 工作 | 入口 | 适合借鉴的部分 |
|---|---|---|
| 早期场景与总图 | prototype/、src/build.py、src/timeline.py | 把城市空间和镜头时间分开管理 |
| 木构、瓦件和风化 | src/joinery.cpp、src/perf_rooftile.cpp、src/patina.py | 先确定结构，再控制局部偏差和磨损 |
| 树、岸线与水流 | src/willow.cpp、src/throughflow.cpp、src/pond_wake.py | 区分树群与孤植、流水与池面扰动 |
| 角色与手部 | src/independent_bind.py、src/cast6_stride.py、src/contact5_block.py | 复用已验证的手、鞋和持物接触点 |
| 分镜渲染和核验 | src/independent_master.py、src/independent_reuse.py、src/independent_verify.py | 近景重拍、无损旧帧复用、接触审查 |
| 演示片与全息 | src/book_capture.cjs、src/overture_mesh.cpp、src/overture_scan.py、src/overture_cut.py | 三维表面取样、白模到成品的同机位过渡 |
| 终版配乐 | src/palace_band.py、src/palace_pulse.py、src/palace_ceremony.py、src/palace_mix.py | 分段编曲、主题回归、保留现场声音 |
| 封装 | src/overture_deliver.py | 保留正片视频流，拼接后对比解码帧 |

## 使用限制

src 和 prototype 是生产快照，包含历次试验、相对路径、本机盘符以及依赖旧目录的脚本。部分脚本在导入时会读写文件。移植时从隔离目录开始，先阅读入口和依赖。历史云执行入口已禁用，旧任务标识及具体账单核销逻辑已经移除。重新启用时需使用当期计费数据，单独复核任务上限。

资料索引保留了原制作时的出处与陈述，除首页和图录预览外，所列媒体附件不随本库分发。重新发布或复用时请逐项核对素材授权并保留必要署名。

## 声音与剪辑

| 段落 | 音乐设计 | 实现 |
|---|---|---|
| 00:00–00:30 《起势》 | 120 BPM，每拍 12 帧。全息亮起前留半拍，14.25 秒落重鼓，28 秒收束到片名。 | [编曲](../src/palace_pulse.py) · [快闪剪辑](../src/overture_cut.py) |
| 00:30–03:00 《重阙》 | 80 BPM，共 50 小节。圆号与低铜管领奏，殿前加入定音鼓，书房和园林收轻，尾声回到主旋律。 | [管弦编排](../src/palace_ceremony.py) · [现场声混音](../src/palace_mix.py) |

全片无解说。雨声、水流、街市人声、脚步与器物声随镜头距离变化。乐器采样来自 VSCO 2 Community Edition，步态参考与声音素材的来源见[制作与素材说明](../evidence/制作与素材说明.txt)。

## 工程与核验

六代人物更新集中在观众能分辨动作和服饰的镜头。**14 镜更新了 1,596 帧，16 镜沿用了 2,004 帧**，复用量占正片的 55.7%。这是帧数比例，实际耗时还取决于每个场景的复杂度。

| 检查对象 | 记录 | 证据 |
|---|---|---|
| 群演与持物 | 检查开场 81 名重点行人的位移，执行 2,448 次接触检查。自动检查只覆盖指定人物与接触点。 | [动作检查](../evidence/动作检查.json) |
| 正片 | 30 镜共 3,600 帧，各镜头的时码和来源可查。 | [镜头表](shots.md) · [正片核验](../evidence/全片核验.json) |
| 最终封装 | 片头 720 帧与正片 3,600 帧分别对照，合计 4,320 帧，音画均为 180 秒。 | [交付核验](../evidence/交付核验.json) |
