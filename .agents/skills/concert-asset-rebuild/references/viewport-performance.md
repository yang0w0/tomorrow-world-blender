# 移动视角和最终出图分别验收

1. 保存优化前工程和副本；还原同一 Blender 版本、系统、GPU/驱动、显示分辨率、视点/目标、着色模式、覆盖层和场景帧。分别测常用 Solid 与需要的材质预览，不能把两种结果直接对比。舞台至少覆盖正面、绕到侧面靠近主屏、缩近机甲或玩偶，以及返回全景。
2. 先减少重复计算：座椅/观众/桁架用实例，远景用代理；只在编辑时隐藏重毛、彩带、体积灯、大量荧光棒与装饰件。逐项复核 `hide_viewport` / `hide_render` 区别，避免误把必需渲染的对象从视图层完全排除。视口和渲染分别限制细分与毛发密度；参见 [Blender 的 Simplify 设置](https://docs.blender.org/manual/en/5.0/render/cycles/render_settings/simplify.html)。
3. 用交互测试脚本跑同样的旋转/平移/缩放序列，预热后每动作至少采 30 帧，记录中位、P95、最慢和 >50 ms 次数；建议以 33 ms P95 为 30 FPS 的初始目标，按用户硬件与场景调整。不能达标就标出掉帧是在哪个视角，不要只给平均值。GUI 可在用户常用 Windows GPU 上测；只有输出带三类帧时的 `VIEWPORT_RESULT` 才算跑通，脚本退出前还原视图，不保存工程。运行前保存手头工程，下面命令是启动单独的 Blender 实例，脚本测试结束会退出：
   ```sh
   blender FILE.blend --python-exit-code 1 -P scripts/viewport_probe.py -- --mode gui
   ```
   云端无桌面时可用 `blender -b FILE.blend --python-exit-code 1 -P scripts/viewport_probe.py -- --mode offscreen` 跑固定轨迹的离屏重绘抽样。它只能对照同环境开销，不是用户交互帧率；如只做了后台网格清单，就写「只做复杂度检查」。
4. 拆项测试，依次切换毛发、观众、体积和特效，比较帧时变化。回到同相机、同帧、同引擎和质量设置出 F12 对照，确认最终 4K 渲染保留更新的纤维、发光效果、彩带、阴影和机位。未经实际渲染不能声称画质无退步。报告硬件、测量模式、各轨迹 P50/P95、最差点与仍待本机验证的事项。
