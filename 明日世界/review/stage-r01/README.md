# Tomorrow Arc · 全场 R01 评审

基于此前交付的 `Tomorrow-Arc-Revive-10.blend`，先落实中控台现场布局，再修改鸟巢外壳圆肩和静态视口显示。本分支是非正式评审和可复现脚本，不替换 main。参考原图未发布。

- 小中控台在大台靠舞台的一端，大台主底座对齐内场后侧护栏基准，局部清理与两台重叠的设备及人员；固定位置通过模型布局核对，不代表全部细节匹配现场。
- 鸟巢连续肩部：同时调整外缘主结构、次钢网、屋面钢条、边缘线与膜片，不新增面、不改内侧开口和场内构件；为照片和工程资料支持的视觉近似。
- 轻量预览的代理仅用于视口，正式渲染仍走原模型。实机帧时间未测。
- 待验：双碟天线与侧平台同机位外轮廓，Windows 视角实测，以及独立的机甲 R43 验收后再并入舞台。

工程在聊天中独立交付。使用 Blender 5.2 对持有的 Revive-10 原件另存重建：

```sh
blender -b Tomorrow-Arc-Revive-10.blend --python-exit-code 1 --python foh_layout_r03b.py -- FOH-R03b.blend
blender -b FOH-R03b.blend --python-exit-code 1 --python venue_viewport.py -- Tomorrow-Arc-Stage-R01-Review.blend
```

脚本附校验和保护条件，不应直接套到其他基线，也不要覆盖原件。
