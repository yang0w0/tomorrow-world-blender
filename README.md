# 演唱会舞台复刻

| 项目 | 工程入口 | 其他版本 |
| --- | --- | --- |
| [明日世界 · 鸟巢](明日世界/) | [主分支原工程](明日世界/outputs/Tomorrow-Arc-Smooth.blend) | [舞台 09 与独立模型下载](明日世界/releases/) · [舞台 R03 评审](明日世界/review/stage-r03/) |
| [大娱乐家 · 广州跨年](大娱乐家-广州跨年-20241231/) | [舞台总装 V10](大娱乐家-广州跨年-20241231/stage/) · [过山车 V09](大娱乐家-广州跨年-20241231/coaster/) | [独立轨道 V17](大娱乐家-广州跨年-20241231/coaster/releases/v17/) |
| [配套资料](配套资料/) | [机甲 R43 评审](配套资料/机甲评审/giant-mech-r43/) | [项目复刻 Skill](.agents/skills/concert-asset-rebuild/) · [通用 Skill](配套资料/blender-asset-rebuild-skill) |

## 同步

首次下载可运行以下命令，已有仓库可在仓库根目录执行最后两行。

```sh
git clone --recurse-submodules https://github.com/yang0w0/tomorrow-world-blender.git
cd tomorrow-world-blender
git pull --ff-only
git submodule update --init --recursive
```

GitHub Releases 中的模型按[下载清单](明日世界/releases/)另取。工作素材、备份与本地制作目录留在本机。评审文件和独立轨道均单独存放，未替换总装。

## 罗曼 101 · 正式独立模型

| 角色 | 用户确认正式版 | 工程与配套文件 |
| --- | --- | --- |
| 咘蓝朵（Brando） | R13 · 2026-12-22 | [下载与说明](https://github.com/yang0w0/tomorrow-world-blender/tree/db003c09c71cf667fec3072f44ca46e406dcd5cc/Roman101/Brando-R13-UserFit) |
| 动磁哒磁（DJ） | R08 · 2026-12-22 | [下载与说明](https://github.com/yang0w0/tomorrow-world-blender/tree/2042d4eba13a36fd4ed00318466bbcdd7a274db5/Roman101/DJ-R08-HeadBodyFit) |
| 福来（Welcome） | R03 · 2026-12-22 | [下载与说明](Roman101/Welcome-R03-EggBody/) |
| 菇得拜（Goodbye） | R06b · 2026-12-22 | [下载与说明](Roman101/Goodbye-R06b-SoftHandSeams/) |
| 没柿哒（Okk） | R04b · 2026-12-22 | [下载与说明](Roman101/Okk-R04b-LongPile/) |

用户确认的正式版本保留历史工程，不等同实拍测绘验收。


## 《闪电》终场 · 22只玩偶总装

- [R03b 完整可编辑 Blender 工程及配套文件](https://github.com/yang0w0/tomorrow-world-blender/releases/tag/beijing-lightning-finale-r03b-20261222)（独立 Release，不替换正式主舞台源工程）。
- [复现脚本、角色来源与 QA](https://github.com/yang0w0/tomorrow-world-blender/tree/deliveries/beijing-lightning-lineup-r03b/明日世界/lightning-finale-r03b)。
- 22 只角色为可编辑单排布局；大屏和中控为自制预览画面/独立输入，原现场媒体与授权音轨待替换。
