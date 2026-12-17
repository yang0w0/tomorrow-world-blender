---
name: concert-asset-rebuild
description: Research, build, compare and publish editable Blender concert replicas and standalone assets. Use for photo or video reference libraries, plush mascots and fur grooming, hard-surface stage props, stage and stadium construction, animated lighting or ribbons, and smooth viewport navigation without reducing final render quality.
---

# 明日世界 Blender 复刻与验收

1. **锁定版本与参考。** 重新打开用户指定或最新已验证的 .blend，只在副本中做事。按 [资料与比对](references/reference-library.md) 建素材索引，用户指定的照片先用。没有足够视角的细节不要猜成已确认；不能把图像比例说成实测尺寸。
2. **按工作类型建模。** 先卡大形、位置和留空，再拆可编辑部件。棉绒玩偶读 [绒毛与织物](references/plush-groom.md)；主舞台、灯光、彩带、中控和鸟巢读 [舞台搭建](references/stage-build.md)；巨型机甲按 [部件比例](references/review.md) 与 [硬表面 QA](references/upstream-qa.md)。工程、图注和发行版统一写「巨型机甲」。三个玩偶与巨型机甲各自保留独立工程；舞台版是另一个文件。
3. **先验形、再上材质、最后合场。** 用同一机位、焦距、光线、取景和分辨率出前后图；先查轮廓、相对位置、真实缝隙与遮挡，再查绒毛、做旧、光色和阴影。正面＋斜侧是最低交叉检查；用户指定角度单独对照。归一化部件比例可用 `scripts/normalize_landmarks.py`。
4. **视角流畅与最终画质分别验。** 按 [视口与渲染验收](references/viewport-performance.md) 测旋转、平移和缩放，不用面数替代帧时。毛层、喷彩带、光束、观众细节用分层和代理保证编辑；独立用既定 F12 相机、4K 和质量设置验最终渲染，不能为了流畅删掉渲染内容。云端软件渲染不冒充用户 Windows 的交互成绩。
5. **复开并发布。** 用 `blender -b FILE.blend --python-exit-code 1 -P scripts/audit_blend.py -- --standalone` 检查独立模型；舞台去掉 `--standalone`，另外验证相机、动画和依赖。确认公开范围后，按用户授权发同一仓库的新 Release；不覆盖旧版、不把私人附件或抽帧打包/嵌入。核对公开资产大小与 SHA-256，再报告改动、保留项及待验证点。
