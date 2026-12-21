# 重装与验证

在广州跨年目录运行以下命令，使用 Blender 5.2。输出写入忽略提交的 build 目录。两个装配脚本默认读取已提交的分件。

```sh
blender -b --factory-startup --python-exit-code 1 --python scripts/rig.py
blender -b stage/广州跨年-过山车09.blend --python-exit-code 1 --python scripts/assemble.py
blender -b build/罗曼过山车09.blend --python-exit-code 1 --python scripts/verify09.py --python scripts/audit09.py
blender -b build/广州跨年-过山车09.blend --python-exit-code 1 --python scripts/verify09.py --python scripts/verify.py
```

参数化建模可单独运行 blender -b --factory-startup --python-exit-code 1 --python scripts/coaster08.py。此入口使用 V08 轨道和 panels09.py 侧板，写入 build/parts。核对后再把需要的分件替换到 coaster/parts。使用 screen08.py 和 screen48_08.py 前先生成 build 目录。

复现图像测量需要自行提供同一张 800 × 570 参考图到 build/近景.png，并将 review 中两个 F6 渲染复制到 build。用安装了 NumPy 与 OpenCV 的 Python 依次运行 measure09.py 和 compare09.py。坐标与阈值针对这张照片。

## 主舞台 V10

在广州跨年项目目录中，可直接对提交的总装执行以下检查。最后一项会重新生成 [垂直对位图](../stage/垂直对位.svg)。

```sh
blender -b stage/广州跨年-主舞台10.blend --python-exit-code 1 -P scripts/check_live10.py -P scripts/verify_edge.py -P scripts/check_spiral.py
```

检查内容包括 11 块升降台、55 个场景节点、轨道与屏体的间距、轮架位置和升降回程。台面宽深按四面屏外框估算，轨道与台边的距离为模型值。

如需回放建模过程，请在单独的工作副本中从 V09 开始，每步用 Blender 打开上一步的输出再运行下一脚本。中间工程和试渲染保留在本地。

1. 双面吊牌和升降使用 `romance.py` → `romance_ring.py` → `suspended.py`。
2. 地台、四面屏和垂直对位使用 `deck.py` → `envelope.py` → `align_track.py`。
3. 螺旋与外回弯使用 `wrap_revision.py`。随后 `main_stage10.py` 会写入 V10 主文件路径，此时尚未完成台面和环轨调整。
4. 运行 `live_stage10.py` 后打开 `stage/Lighting/台面与灯光.blend`，用 `edge10.py` 生成 `stage/Edge/广州跨年-环轨靠边对照.blend`。该步骤的输出对应此次发布的主舞台。
