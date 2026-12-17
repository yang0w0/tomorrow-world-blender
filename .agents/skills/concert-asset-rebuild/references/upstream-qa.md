# 已审阅的 Blender 硬表面及资产检查

上游：EL4CTEO/blender-skills，MIT，固定提交 164b01d081a3a45920402b527c0dddb4b02a3b14。
- [硬表面建模 Skill](https://github.com/EL4CTEO/blender-skills/blob/164b01d081a3a45920402b527c0dddb4b02a3b14/skills/blender-hardsurface-modeling/SKILL.md)
- [资产 QA Skill](https://github.com/EL4CTEO/blender-skills/blob/164b01d081a3a45920402b527c0dddb4b02a3b14/skills/blender-asset-qa/SKILL.md)
- [上游项目和发行记录](https://github.com/EL4CTEO/blender-skills)；[Skills.sh 上的采用记录](https://www.skills.sh/el4cteo/blender-skills)。

审阅时仓库 6,586 星、592 forks，硬表面 Skill 约 2,700 次安装。这些是采用度，不是还原精度的证据。本文档把上游经验用于项目场景；仅固定引入 QA 的两个依赖文件并附 MIT 许可。已在本项目 Blender 5.2 实际运行，不自动更新、不安装第三方 MCP、也不调用上游 5.3 新增编辑操作。

## 实操顺序

1. **基准轮廓先行。** 保持旧版与改版相机、视距和灯光不变。实体尺寸确知时锁定一个长度，否则只用同图比例，不硬换算物理尺寸。将部件在正、侧、斜照中的剪影、负空间和邻接先对齐，局部近景再去看转折与明暗。若一个部件整体剪影偏了，不允许只加细节蒙混通过。
2. **做真实边缘与空隙。** 在可见硬壳的确切折边上局部倒角，宽度由薄片厚度、窄缝和屏幕大小约束，不能全件套固定百分比。正视看局部宽高，斜视看灯从什么边缘掠过，真实开口检查是否可透，不能仅加黑片。关闭无关的高精度替身、布绒和工具对象。
3. **逐组查漏洞，不默认自动修复。** 选目标件并包含确实应与它接触的邻件。牙片、舱门、腿根故意分离时，记录 detached 的预期，并用实际静帧检查；发现零面积面、重合点或同向叠面时重开几何确认，不盲焊，不填故意留下的缝。先按局部小组排查，再检总装。
4. **重开终版再验。** 下游 Blender 的进程退出 0 不等于审查合格；读取 JSON 的 `ok`、`pass`、`errors` 和 `skipped`，并记录检查范围。成像/轮廓仍须用真正渲染判断。严禁用 QA 当作照片相似性的单一分数。

## 只读调用

在 Skill 目录运行下列命令，替换两个示例名为项目里的准确物体名；`--profile render` 适用于视觉演出道具，不拿打印壳体标准强制检验。

```sh
blender -b model.blend --python-exit-code 1 \
  -P vendor/blender-asset-qa/qa_check.py -- \
  --objects '目标外壳' '相邻外壳' --profile render --no-uv
```

此 CLI 不接受保存参数。先用小部件跑，明确检查容差的 Blender 单位；遮挡、接触和松脱仍需结合实拍与中性光图检。不要把局部诊断当成整个模型已过 QA。

5.2 样例验证：R14 舱门外壳和紧邻黑边组，以该组真实尺度设 `--eps .0006 --tol .028`，检查无错误或跳过；用默认距离会出现一个孤立黑边告警，说明需要先明确小组边界和容差。R11 六片布牙的检查确实指出多处重复点、零长边和退化面；不能把其报告误读为“整模合格”。
