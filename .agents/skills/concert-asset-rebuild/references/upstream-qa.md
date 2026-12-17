# 可选：只读几何 QA

上游 EL4CTEO/blender-skills，MIT，固定提交 `164b01d081a3a45920402b527c0dddb4b02a3b14`。[资产 QA](https://github.com/EL4CTEO/blender-skills/blob/164b01d081a3a45920402b527c0dddb4b02a3b14/skills/blender-asset-qa/SKILL.md) 与 [硬表面建模方法](https://github.com/EL4CTEO/blender-skills/blob/164b01d081a3a45920402b527c0dddb4b02a3b14/skills/blender-hardsurface-modeling/SKILL.md) 经审阅。仅固定带入两个只读检查文件和 MIT 许可，不自动拉取、不安装 MCP。采用度并不等于视觉准确。
 
```sh
python scripts/normalize_landmarks.py marks.json
blender -b model.blend --python-exit-code 1 \
  -P vendor/blender-asset-qa/qa_check.py -- \
  --objects '目标物体' '确应接触的相邻件' --profile render --no-uv
```

比例工具输入按视角分组；例如 `{"front":{"origin":[100,200],"extent":[600,380],"points":{"peak":[350,215]},"boxes":{"part-a":[[200,250],[270,293]]}}}`。不直接相除不同机位的原始像素。

网格检查只覆盖传入物体，按资产尺度和单位记录 `--eps` 与 `--tol`；检查 JSON 的 `ok`、`pass`、`errors` 和 `skipped`。故意分开的附件、衣片开口或真实留缝并不天然是缺陷。零面积面、重合点等先确认是问题再修，不能盲焊。来自曲线、节点和模拟的效果仍要渲染检查。输出是否能交付还需查项目未覆盖的缓存、外部程序、驱动等依赖和许可。
