# 《闪电》收官彩带 V04

使用 Blender 5.2 打开。不依赖缓存、外链素材或 Python 自动执行；时间轴上的运动由 Geometry Nodes、点属性和实例组成。

- 默认预演：6 个示意喷口，3000 个粒子，约四分之一心形、其余是偏细长的小矩形。两种几何、六色材质可单独替换。喷射每处错开起步，随后循环补足；飞行加入重力、横摆和随机翻滚，最后一格仍有彩带在空中，超出演出片段才关掉。
- 舞台方案：用 `Lightning-Finale-Nozzles.json` 替换示意喷口。工作室 [鸟巢返场照片 #14](https://weibo.com/2/detail/5332369865179960) 可见大中控台上方的一股粉色细长喷射效果；新喷口定位到场景中该台的中心顶部。该照片**不**证明彩带是从同一喷口喷出，也没有提供喷口宽度、精确数量、颜色分布或飞行轨迹。用户要求的小矩形和心形为可编辑演出效果，未冒充实拍测量。可选且明确推定的两侧辅助喷射位于另一份 JSON。
- 只附加到另存的主舞台版本；不必覆盖原工程。已有旧彩带组应在同一新版里隐藏，避免叠得过密。
- QA 含首尾边界、不同帧顶点/位置摘要、颜色与样式数量，场景文件可重开、可直接拨动时间轴。静帧仅用于快速参考。

## 重建

```bash
blender -b --python-exit-code 1 -P lightning_confetti.py -- --preview \
  --out Lightning-Confetti-V04.blend --qa Lightning-Confetti-V04-QA.json
blender -b BASELINE.blend --python-exit-code 1 -P lightning_confetti.py -- \
  --out BASELINE-with-confetti.blend --sources Lightning-Finale-Nozzles.json \
  --start 1 --end 250 --count 3000 --qa Integrated-Confetti-QA.json
```

追加进片段时以实际时间轴的显示范围替换 `--start`、`--end`。独立版本的 `--count`、`--sheet-scale`、`--motion-scale` 可调。

### 主舞台收官剪影

`Lightning-Finale-Nozzles-Runway.json` 是推荐的舞台合版配置：保留大中控台顶部参照喷射点，再在延伸台前方六边形交汇处加入两处**推定**的扩散区。Bilibili [BV1wd8x6dEGc p19](https://www.bilibili.com/video/BV1wd8x6dEGc/?p=19) 约 1:52 的实演画面可看到粉色落纸主要覆盖延伸台和附近观众，无法从镜头确定发射器数量或实测点位。约 2:19 可看主要舞台灯屏在终段持续粉紫。合版短段用 24 fps、70–250 帧做压缩表现，不代表真实段落持续时间。
