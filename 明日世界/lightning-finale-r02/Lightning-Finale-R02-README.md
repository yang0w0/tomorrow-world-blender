# 北京鸟巢《闪电》收官舞台 · R02（可编辑复刻候选）

这是基于 [2026-12-21 北京舞台交付件](https://github.com/yang0w0/tomorrow-world-blender/releases/tag/concert-3d-collection-20261221) 的独立候选，使用 Blender 5.2.0。没有覆盖原工程或主分支。

- **大屏**：保留约 80 米内弧 LED 形体；复刻从冷蓝/银色闪纹到深紫背景上玫粉的发光环与分叉闪电的主要视觉结构。主屏左右 IMAG、中央全幅和 FOH 的现场摄像可分别替换。本交付不复用原演唱会画面或仿造歌手，并未声称精确重制原 VJ。
- **舞台主体及中控台**：保留约 70 米凸弧主台、72 个独立升降区、延伸台及六角交汇点；冻结大/小中控、后部塔组原有位置与几何。桥与台沿灯带及台面光随时间由冷蓝变玫粉；FOH 四面高位屏用可编辑的深色摄影回传槽，不误复制主屏闪电；两面实拍可见的共有下部轮廓、粉色塔冠及小中控轮廓沿用现有模型。未将机位差或遮挡猜成几何改动。
- **可编辑动态彩带**：同工程同时支持 EEVEE 与 Cycles。当前为 250 帧压缩展示，约 10.4 秒，非歌曲实际逐拍复原。f70 开始彩带，f165 和 f220 适合看效果，f250 仍有飞舞；长矩形和爱心混合。大中控塔顶中心是有实拍依据的发射源；六角台边两处只是为表现覆面积添加、可关闭的推定源。
- **已核与待核**：用同场不同观众原片检视了台面色相、同时期大屏分区、两处可见 FOH 下部图案和连续台沿。尚未锁实拍相机，不把模型截图当轮廓叠图；未复核背部不可见面、原 VJ 像素、音轨时码或现场喷口数量。

## 打开和操作
默认已有机位和 4K 成片设定不改。需要比较时，从相机下拉选择 `LF · 观众左侧看全大屏`、`LF · 斜看舞台与 FOH` 或 `LF · 中控台及三组纵列`。按空格播放，或拖时间轴从 1 到 250。大纲 `Lightning Finale | Rectangles & Hearts` 可切换新彩带；原彩带集合保留且默认关闭避免叠层。 `LIGHTNING R02 · 收官画面控制` 中的 `Finale=0` 恢复原有屏幕和原沿口灯材质；原彩带可另行手动恢复。

替换经授权画面：主屏材质中的中央全幅、左侧 IMAG、右侧 IMAG 输入，以及 FOH 材质的独立 `FOH IMAG original video slot` 都有明确节点名称。先选媒体、再把相应控制属性拨到 1。中央全幅启用后取代临时画面与主屏两端合成。原屏节点未删。

## 复现（不使用原视频帧）
```sh
# 下载 release 的 Beijing-Tomorrow-Arc-Stage-20261221.blend；基线 SHA-256 见 QA。
# 本目录已附自制蓝/玫粉 VJ jpg；可用 Python 3 + Pillow/NumPy 重造：
python make_lightning_vj_r02.py --out-dir .
blender -b Beijing-Tomorrow-Arc-Stage-20261221.blend --python-exit-code 4 -P build_lightning_stage_r02.py -- --out Beijing-Lightning-R02-Stage.blend --audit Lightning-Stage-R02-QA.json
blender -b Beijing-Lightning-R02-Stage.blend --python-exit-code 4 -P integrate_confetti_dual_scene.py -- --out Beijing-Lightning-Finale-R02.blend --sources Lightning-Finale-Nozzles-Runway.json --start 70 --end 250 --count 4200 --qa Lightning-Finale-R02-Animation-QA.json
blender -b Beijing-Lightning-Finale-R02.blend --python-exit-code 4 -P render_lightning_review.py -- .
```

## 参考（仅链接）
| 资料 | 实际观察 | 未从该资料推断 |
|---|---|---|
| [北京七夕实拍 p19《闪电》](https://www.bilibili.com/video/BV1wd8x6dEGc/?p=19) 约 1:28 / 1:52 / 2:20 | 前段冷蓝；收尾玫粉；正侧高位可见两端 IMAG、中央发光闪电环和舞台上彩带；台沿连续 | 画面投影与相机内参，发射装置精确数量 |
| [北京实拍 p36《闪电》](https://www.bilibili.com/video/BV1geta67Eej/?p=36) 约 4:05 | 低位偏侧同时看到台面与中控，FOH 黑底实况回传与侧面共有图案 | 第三、第四面实拍一致性 |
| [工作室北京现场回顾](https://weibo.com/2/detail/5332369865179960)（实拍图 14） | 粉色柱状彩带从中控最高处出发；延伸线、塔冠与观众关系 | 原媒体时间线 |
