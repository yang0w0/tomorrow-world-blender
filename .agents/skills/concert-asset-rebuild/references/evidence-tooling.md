# 多视角验收与工具选择
仅在需要复刻或严格验收时使用。建模、绒面和大型场景使用同一证据规则；不按物体类别另造流程。

## 从证据到建模
1. 清点图像：来源组（拍摄者、视频或同一次图集）、角度、姿态、环境光、可见面、遮挡。标清从哪个方向看谁的左／右。对同组不同机位保留不同角度 ID，但不能把同组重复拍摄当独立来源。至少两方向，并留下独立来源中没参与拟合的参考，能查多少个关键件就留多少。
2. 用未改地标匹配各相机；保存焦距、机位、裁切、归一化尺度与重投影残差。把实测、图内推定、看不见三类分开。在照片与原场景不完全同姿态时只比确认同姿态的区域。要求精度高时使用每个角度自己的同名比例与可见轮廓；高机位误差只做定性，不能由单图推断背面。
3. 每个关键件同时验四项：**形状**（截面／轮廓／真实留缝）、**比例**（部件宽高和邻件比值）、**位置**（中心相对邻件／轴线）、**材质**（本色类别与相接过渡）。不同图的照片像素不要互除；JPG 的 RGB 不能当本色。分件图可证明暗部是几何还是色纹：从不同角度查遮挡关系和厚度，素模/截面复查深度，中性光复看材质。把数值、趋势和未知分开填，预先定可接受误差，不够精确则记录差值或标未核。
4. 复验时冻结尺度、相机和构图；版前版后用同一中性光重拍，再与留出的独立参考复核。项目仍可优先交有足够证据的改动，但不能把待核说成完成。不要私图随公开项目分发。
5. 保留可编辑源和可用基线。高低几何细节分级，重复物件优先实例化；不要为少量局部增加全场细分。视角流畅度用同一机器、场景状态、分辨率和热身条件跑多次绕转／移动／缩放，报 P50/P95 帧时间和可见资源量；离屏或 CPU 的测试不能冒称用户机器的交互帧率。

## 经过核对的上游怎么用
| 项目 | 用途 | 如何采用 |
|---|---|---|
| [EL4CTEO Blender Skills（MIT）](https://github.com/EL4CTEO/blender-skills) | Blender 工作流 | 保留现有许可与上游版本记录；吸收分件建模、局部斜边／法线、高低模、材质与只读 QA，用本机 Blender 版本先验；参见 [upstream-qa.md](upstream-qa.md)。不强制拆成多个 Skill，也不让只读检查自动修网格。 |
| [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | 控制 Blender 的通道，不是建模或验收标准 | 仍优先用现有 Blender CLI / bpy。不开第三方服务、不执行联网代码、不上传参考图当默认流程。 |
| [COLMAP 官方教程](https://colmap.github.io/tutorial.html) · [SfM 论文](https://openaccess.thecvf.com/content_cvpr_2016/papers/Schonberger_Structure-From-Motion_Revisited_CVPR_2016_paper.pdf) | 静态且重叠的多视图：从特征匹配估计相机／稀疏点，再视数据条件走密集重建 | 可把相机重投影用于辅助拟合。混拍、彩灯、雾、反光或姿态不同先分组，重建未知尺度不报毫米。按当前约束优先手动拟合，条件足够再跑 COLMAP。 |
| [VGGT](https://github.com/facebookresearch/vggt) · [论文](https://openaccess.thecvf.com/content/CVPR2025/papers/Wang_VGGT_Visual_Geometry_Grounded_Transformer_CVPR_2025_paper.pdf) | 预测相机、深度或轨迹作为初值 | 必须回投和独立图复核，不能把推断当测量；核对具体权重、用途和许可证，不能用代码的许可证代替模型条件。 |
| [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) | 从单图生成几何与材质草模 | 只在没初形且算力、授权和隐私条件允许时小范围试用；生成的遮挡区、背面、接缝不是证据。把有参考的部分重新投影验证，并保留可编辑组件。 |
| [Blender 实例文档](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/instances.html) | 重复物件的场景性能 | 区分实例与实体，按需要才实现实例；视口代理和成品渲染验收分别进行。 |

仓库星数和平台安装次数分开记；两者只用来筛选，不用来证明模型正确。外部脚本或模型不是此 Skill 的硬依赖；启用前核对来源、版本、许可证、最小权限、本地小样与退出方式。

## 可运行的验收记录
`python scripts/review_multiview.py record.json` 只查记录缺项，不看照片、不代替人判断。为每个部件记录多个行，`source` 是来源组而不是文件名。高置信角度填 `clear`，不清楚填 `occluded`；检查按 `pass` / `fail` / `unknown` 填。可另记估计比例、地标证据和不确定性。最小样例：
```json
{"parts":{"outer-seam":[
 {"source":"camera-team-a","angle":"front","stage":"fit","visibility":"clear","checks":{"shape":"pass","proportion":"pass","position":"pass","material":"pass"}},
 {"source":"camera-team-b","angle":"left-quarter","stage":"holdout","visibility":"clear","checks":{"shape":"pass","proportion":"pass","position":"pass","material":"pass"}}
]}}
```
退出码 1 说明证据覆盖不足或某项失败；交付前区分这两种情况。同个来源既用于拟合又用于留出，不能算独立留出。工具不声称图像完全相同；未要求精确复刻的项目不必套这份记录。
