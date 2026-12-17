# Blender 视口与最终画质：两个独立验收项

1. 保留基线工程。比较时锁定 Blender 版本、系统、GPU/驱动、窗口尺寸、视点/目标、着色、覆盖层和场景帧。单体取全景与细节，场景选常用导航路径。如需 Solid 与材质预览，各自做 A/B，不跨模式比速度。
2. 优先处理重复开销：重复单元用实例，远景用代理；重几何、密毛、体积、粒子和动态特效可独立切换。按需求设置视口与渲染细分、毛密度及特效条件（[Blender 官方毛发说明](https://docs.blender.org/manual/en/5.0/modeling/geometry_nodes/hair/generation/generate_hair_curves.html)）。区分视口和渲染的可见性，不把正式渲染对象误剔出视图层。
3. 每个动作预热后记录至少 30 帧的中位、P95、最慢与 >50 ms 次数，根据实际硬件、用途与旧版设门槛。可从 33 ms P95 的 30 FPS 级目标开始讨论，但不是通用合格线。先测同一条轨迹，再分开开关性能瓶颈。使用独立 Blender 进程，下面命令结束会退出、不保存；只有输出 `VIEWPORT_RESULT` 才算跑通：
   ```sh
   blender FILE.blend --python-exit-code 1 -P scripts/viewport_probe.py -- --mode gui
   ```
   离屏对照：`blender -b FILE.blend --python-exit-code 1 -P scripts/viewport_probe.py -- --mode offscreen`。离屏使用保存的视口焦距与固定透视门幅，可测正交相机或无相机工程；只对照同环境重绘开销，不代表用户硬件的交互帧率。没有帧时就明确只核了复杂度。
4. 用约定相机、帧、分辨率、引擎和质量设置渲染关键画面复查，验证必要的材质、阴影和动态效果没有被编辑模式优化删掉。报告试验环境、指标、掉帧位置和仍待本机确认的项目。
