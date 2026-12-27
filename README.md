# 锦城雨歇 · 明代成都蜀王府

一部以明万历年间成都为背景的三维复原短片。全片 3 分钟，前 30 秒是制作快闪，接 150 秒、30 个镜头的正片。成片规格为 1920 × 1080、24 fps、BT.709、H.264、48 kHz 双声道 AAC。

本库用于复用方法、核验交付和定位工程逻辑。归档保留项目自写源码、历史判断、镜头表、采样索引和交付记录。视频保存在本机。仓库不含 Blender 场景、付费角色、参考图片、贴图、声音采样、缓存、云端凭据或私有下载链接。仅凭这里的代码无法还原原始三维工程或重拍相同镜头。

## 从这里开始

- [制作复盘与下一次的操作顺序](docs/production.md)
- [30 镜终版入点、出点和素材来源](docs/shots.md)
- [史料、推定范围与参考索引](docs/history.md)
- [本机梨摊主早期试验记录](docs/试镜说明.txt)
- [配乐、动作数据和原始素材致谢](evidence/制作与素材说明.txt)
- [动作检查](evidence/动作检查.json) · [正片核验](evidence/全片核验.json) · [最终交付校验值](evidence/交付核验.json)

### 校验与拆分

用 Python 3.11 以上版本运行。第一条命令无需模型或媒体，其他命令需要 FFmpeg、FFprobe 和原封不动的 180 秒终版。将 master.mp4 换为终版路径。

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

资料索引保留了原制作时的出处与陈述，所列附件不随本库分发。重新发布或复用时请逐项核对素材授权并保留必要署名。
