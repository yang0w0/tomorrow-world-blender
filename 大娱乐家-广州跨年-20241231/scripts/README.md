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
