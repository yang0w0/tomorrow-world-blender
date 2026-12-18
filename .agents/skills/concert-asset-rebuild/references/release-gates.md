# 逐关验收：所有适用项通过才可交付

开始前冻结验收范围、参考与角度、局部误差预算和性能目标；以版本或校验值标识待验工程。每关只有「通过」「失败」「未验」「不适用」；后两种不是通过。只有预先明确不在范围的条件项可以标「不适用」，并给出范围证据和理由；不能因为困难、缺图、测不了或数据不好看就免验。

现有模型精修不继承旧版通过状态。验收对象是改动区及受影响的邻件、接口与整体比例，并用对照证明保护区未变。几何、颜色与多角度叠图不能因范围小而免验；只有事先明确无关的条件项才能标不适用，并附理由。

| 顺序 | 关卡 | 必留证据 |
| --- | --- | --- |
| 1 | 范围与基准 | 源图、同款/姿态与来源清单；或尺寸/设计约束。冻结必验项和旧版。 |
| 2 | 大形粗模与比例 | 无重材质的多面图，主体/分件比例和对齐地标；照片驱动须审阅[多图施工记录](multiview-modeling.md)及各轮多机位回查，只有成品叠图不能代替施工记录。粗模没过不加细节。 |
| 3 | 局部轮廓与连接处 | 涉及层级时按[深度关系](depth-relations.md)核承载面、法向、退距、接触和前后顺序，关键关系未知则未验。逐组件测轮廓、留空、位置和接合；内外边界分开，逐件保存；照片验收先标[边线归属与遮挡](occlusion-ownership.md)，确认被挡的边段从该机位排除，其他机位可见时照常核对；疑似鼓包的连续曲面保存[无遮挡截面与高光复核](surface-fairness.md)，不用大区域抵消小错误。 |
| 4 | 材质与灯光（条件项） | 中性照明的材质核对；有现场灯光要求再核现场效果。 |
| 5 | 动画与特效（条件项） | 关键时刻和代表姿态回放，视情况核穿插与动态开关。 |
| 6 | 同视角几何 | 锁机位、尺度和姿态后对照设计基准；照片复刻需逐张输出原图描线、同机位截图和实际叠图。颜色或材质分区各自描掩膜，内部交界另外叠核。每个可辨的真实异色区域按[分色逐区验收](secondary-color-review.md)在多个可见机位独立核位置、尺寸、比例、形状、轮廓、颜色和材质，不用主体轮廓抵消。遮挡段退出目标轮廓评分，单件真实轮廓与组合遮挡分别验。 |
| 7 | 严格多视角与留出（条件项） | 所有必要方向逐项通过，来源独立，可信反例已处理，独立留出图没有变差；执行[证据仲裁](multiview-arbitration.md)。 |
| 8 | 视口性能（条件项） | 约定配置下实测绕转、平移、缩放，不用静态渲染冒充交互实测。 |
| 9 | 复开与打包 | 复开同一个候选文件，查依赖、可编辑性、导出与校验值；通过后发布，并回查实际下载。 |

**执行是 AND，不是投票或总分。** 可以准备下一步资料，但未完成前一关，不解锁会掩盖其问题的下一步加工。任何一关、任一必须核验角度或子项失败或缺测，保留上一已交版本，把当前版记为候选；修完重跑失败关和所有受影响的下游关。未复验的不沿用旧版的通过状态。样稿可标注「未验收预览」，不可标成最终成品，不得发布到正式发行渠道。

**明显视角冲突。** 保留同一模型的仅改相机对照，再冻结相机验目标；布局方向、组内轴线和占地用俯视或剖面独立复核，不能只靠投影对齐。

**机位与身份前置关卡。** 目标和遮挡件的 ID、远近层次、拟合与留出地标误差、画幅及机位锁定状态必须先通过。未过不得把诊断叠图当验收或作为移动、填空依据。

**照片交付关卡。** 在冻结范围时列出必验的「机位 × 区域」编号。保持原始画幅，先用不参与精修的稳定地标配准并记录残差；近似共面的图案可用分布在外框的四个非共线点作平面变换，不能把同一个变换套给有深度的其他部件。输出可见实拍描线、同机位同尺度的模型图、实际叠图、遮挡标注和局部差异判定。每个区域单独给结果，不能用总平均掩盖错位。确认遮挡的边段不得硬描或计入分母；全遮挡的机位×局部只写入排除清单与理由，不列入该机位必验编号。若有可见部分，记录遮挡掩膜与可见边段的独立结论，可见项达标即可通过。保留其他机位的可见证据。发送验收预览时，随图一并标明结果和剩余差异。

用 `python scripts/review_release.py manifest.json` 做交付记录检查。清单中 `candidate` 为此次候选版本或摘要，`scope` 明确声明 `appearance_in_scope`、`animated_in_scope`、`strict_photo_match`、`interactive_in_scope` 以及 `photo_reference_in_scope`，共五个布尔值。涉及几何层级且有定量依据时，按[层级记录格式](depth-relations.md)填入 depth_ids 和 depth_checks。只有定性证据时逐对记录已知与未知，不能将未测退距判作通过。九关 ID 见下方，每条记录需有 `status` 和非空 `evidence`（记录、图或测试报告编号）；条件项范围外必须 `"status":"not-applicable"` 并附 `reason` 和范围证据。

```
reference_and_scope
mvp_and_proportions
component_and_junction_geometry
material_and_lighting
animation_and_effects
matched_view_geometry
independent_multiview
viewport_performance
reopen_and_package
```

使用照片作几何依据时，设 `photo_reference_in_scope: true`。匹对前冻结 `required_photo_checks`（机位 × 可见区域编号）和 `required_photo_scopes`（同一编号映射到 `cross-depth` 或 `plane-only`）。严格三维复刻只接受 `cross-depth`；单平面只能验有证据的那一面，不能验立体外形、前后间距或异面遮挡。不可见段不纳入该图的几何叠验，其他独立图中可见的仍要列出，已知可见且不匹配不能改标为不可见。

每条 `matched_view_geometry.photo_checks` 记录：
- `candidate`、`status: "pass"`；跨深度使用 `method: "camera"` + `camera_status: "locked"`，局部平面使用 `method: "plane"` + `camera_status: "plane-locked"`，并附 `plane_id`。
- `target_id`、`occluder_ids`（无挡件可为空数组）、`identity_evidence`、`occlusion_evidence`。先独立确认实体和遮挡归属，不以外包框或颜色替代。
- `anchors` 至少 4 个稳定拟合点，`holdout_anchors` 至少 2 个完全未参与拟合的点；两组不重复。`anchor_parts` 把两组地标编号映射到非目标实体。`frame_geometry` 记录画幅、裁切、焦距、姿态和朝向；`anchor_geometry` 记录分布和深度证据。数量只是底线，满不了跨深度的几何约束不能锁整机位。
- `threshold_px` 是拟合前规定的正像素误差上限，`threshold_basis` 记录依据；`errors_px` 按同一画幅记录每个拟合与留出点的残差，任何一点超限均不通过。
- 保留 `calibration`、`reference_outline`、`matched_render`、`overlay`、`visibility`、`finding` 的独立可追溯证据；模型截图与叠图不能共用同一引用。脚本检查记录完整性，不代替人工核对机位真实性或图像。

### 经授权的可编辑候选

默认运行只判断正式验收。证据不足且用户明确允许预览时，可另运行 `python scripts/review_release.py manifest.json --editable-handoff`。先验证文件可以重新打开，在清单中加入 `editable_handoff`：`status: "editable-estimate"`、同版 `candidate`、`authorization`、`artifact`、`assumptions`、`uncertainty`、`edit_control`。收件人应能在文件中找到单件或成组控制，改动可撤销。该模式保留原验收状态和阻塞项，不能把候选发为已验成品，也不自动授权公开发布。

严格复刻时，`independent_multiview` 还要填写 `record`（清单同目录内证据 JSON 的相对路径）；脚本实际执行严格多视角记录校验，不能手写「通过」跳过。退出 1 表示至少一关阻断，退出 2 表示记录不合法。脚本检查人工审查记录，不自己判断叠图长得像不像；人工需打开清单引用的证据。不把未经授权的实拍资料随项目发布。
