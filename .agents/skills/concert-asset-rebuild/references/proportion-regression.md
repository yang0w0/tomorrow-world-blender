# 全局比例与局部回归

适用于单体、组合资产、角色、道具、建筑和场景的新建或精修。以下流程不预设固定物体类别、颜色、大小、形状或比例数值。

## 施工前：冻结目标，而不是凭手感改

1. 复开实际基线，核版本及 SHA；读用户指定原图片和 PDF 的相关原始页。建立主体、主要分件、遮挡件与接口清单。主基准是可靠正视图或用户批准的设计尺度；不同机位先校准，侧、背、斜视补深度并交叉验证。不可见边不参与该图的测量。
2. 逐条冻结检查：整体宽/高、深/高及重心/关键地标的相对位置；各主要部件自身宽/高、深/高；跨件相对尺寸、相对总体的分数、关键位置同高线与连接处宽厚。单一不可分体可只记录整体比例，但需给出范围证据。不要把主体各自纵横比与它们彼此的相对体量混为一谈。按项目可见证据决定哪些维度能测。
3. 给每项写明分子、分母、坐标或锁定机位、地标/边线归属、来源和预先确定的目标区间与依据。不同角度的投影像素不能直接比；真实尺寸只比真实尺寸，同机位投影只比同机位投影。单张未校准实拍只能给趋势，不能把照片投影数值与三维网格包围盒直接作定量验收。无可靠数据的子项记未知，继续补证或以明示可编辑候选交付。不要为了放行放宽容差或删除冻结项。
4. 精修必须在改前测量基线的同一组指标。把用户要求调整的区域和需保护的区域分开。若保护区本来不匹配，记录差异与影响；未经授权不改保护区，但也不得标合格。目标值不从旧模型、临时代理、经验默认或最终结果反推。

## 施工与验收两次复核

- 在裸模上先比整体再比局部；用已锁定主视角和其它可靠机位量测。每做一次局部变形、移动接口或更新材质包络，回算所有可能受影响的比值及整体轮廓；再查跨件连接、颜色、细节和纤维。处理后的主要比例尚未达标，停止追加细节。
- 最终保存并复开实际模型，重新量测完整清单和渲染正/侧/背等适用机位。不要复制裸模或旧版本的测量结果。判定为 AND：整体、局部、跨件和其他关卡各自通过；一项改善不能抵消另一项偏差。
- 保留真正的前后证据（裸模、最终截图、数值、叠图）；把实际差值放在记录里。保护区哈希一致、接口有交叠、没有穿插或图看起来更好不等于全部比例达标。
- 若形状由遮挡误判或机位偏差造成，先校准和修正边线归属，不能靠调整几何来补偿。证据不足时标「未验」，真实用户设计要求单独记为 explicit-design；不用于声称现场实测准确。

## 交付记录（与九关清单一起检查）

清单顶层增加 `proportion_review`。必填：
- `workflow`: build 或 revision；精修填与候选不同的 `baseline_id`。
- `candidate`: 与九关清单候选 ID 一致。
- `scope`: assembled 或 single-element；附 `scope_evidence`。assembled 必须覆盖 overall、part、relative 三类；single-element 至少 overall。
- `frozen_plan_evidence`: 开工前评审过的比例计划。 `required` 按冻结编号填 `kind`、`basis`（分子/分母、轴/同机位和容差依据）、`source`、`reference_method`（locked-view、measured-dimensions 或 explicit-design），以及数值的 `min`/`max`。
- `measurements` 按相同编号填 `status`、精修基线 `before`/`before_evidence`、素模 `blockout`/`blockout_evidence`、最终复开实测 `final`/`final_evidence`。每个阶段的值使用同一度量定义，前后证据能独立追溯。未过/未验如实填写；程序不会将缺证据的测量算作通过。

示意（数值仅为虚构单体的示例，不是通用目标）：

```json
{
  "workflow": "revision",
  "baseline_id": "baseline-sha",
  "candidate": "candidate-sha",
  "scope": "single-element",
  "scope_evidence": "part-inventory",
  "frozen_plan_evidence": "pre-edit-review",
  "required": {
    "extent": {"kind": "overall", "basis": "width/height; same axes; specified design tolerance", "source": "dimension-sheet", "reference_method": "measured-dimensions", "min": 0.8, "max": 0.9}
  },
  "measurements": {
    "extent": {"status": "pass", "before": 1.1, "before_evidence": "baseline-measurement", "blockout": 0.86, "blockout_evidence": "coarse-measurement", "final": 0.86, "final_evidence": "reopened-model-measurement"}
  }
}
```

运行 `python scripts/review_release.py manifest.json`。无计划、缺全局或跨件、基线/最终证据缺失、实测超限、旧版绑定或复用粗模证据均阻断第 2 关。检查器验证清单与数值，不自动识别照片或保证填写是真实测量，因此必须人工查看引用证据。用户照片及含其像素的标注仍仅私下保留；公开交付只包含获准公开的自制模型和不含参考像素的记录。
