---
name: concert-asset-rebuild
description: Rebuild and validate editable Blender replicas of the Tomorrow World concert visual assets. Use when asked to correct the stage, costume or giant stage mech prop from reference photos or video, adjust component proportions, or publish a verified revision to the same GitHub repository.
---

# 明日世界 Blender 资产精修

工程、图注与新发行版统一写「巨型机甲」。实拍照片中可确证的印字和编号属于道具表面，不当作项目名称。

1. **锁定基线。** 找到用户选中的版本或同一资产最新已发布的 `.blend`，先重新打开验证。只在副本中动单个部件；舞台、独立模型和旧发行版不要相互覆盖。
2. **按角度取证。** 正面定轮廓和零件间距，侧／斜侧看厚度、投影重叠与真实留空，背面看接合，白底或中性光看配色。晚场变体不套进基础版。基于图片估算的只叫图像比例。未证实的暗面、内部和遮挡要明确留空或标记。
3. **先比局部比例，再做整体验证。** 用 [比例记录与迭代清单](references/review.md)；需要逐件记量，可用 `scripts/normalize_landmarks.py`。把母件拆成可编辑子件，独立打光和取景，量同一张图中的相邻部件，再把子件接回总装。不要用一个全局缩放补偿多个局部比例。原本透空的地方不要加黑片假装阴影；单独看前、斜和背面有没有穿插。
4. **材质后置。** 先确认几何，再单测粗糙度、边缘磨损、布绒和遮挡。运动视口与最终渲染分开；毛层、彩带和高成本特效默认可关闭导航，但最终渲染可见。不要以无 GPU 的静态计数冒充实测帧率。
5. **复开、比图、再交付。** 对比同一灯光、机位、焦距、取景与分辨率；至少给一个部件特写和一个整体验证。用 `blender -b ASSET.blend --python-exit-code 1 -P scripts/audit_blend.py -- --standalone` 检查独立模型，舞台资源不用 `--standalone`（分别检查依赖和性能）。对硬表面或独立软附件另执行[上游 QA 和剪影检查](references/upstream-qa.md)。汇报哪些部件变了、哪些不变及仍不确定之处。
6. **版本化发布。** 用户授权发布项目修订时，把编辑版和校验文件放新 Release；私有附件和抽帧不进发行包，也不嵌入工程。对照公开链接能下载且摘要匹配后才说上传成功。每次按用户反馈修订模型时同步更新 Skill 的检查项或比例记录；只改有新证据、且确实影响后续工作的条目。不需要等待定时任务再开始。
