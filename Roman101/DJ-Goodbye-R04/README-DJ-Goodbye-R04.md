# Roman 101 | DJ and Goodbye, editable costume studies

独立可编辑 Blender 候选：16 号动磁哒磁（DJ）和 18 号菇得拜（Goodbye）。工程不含演唱会舞台和原始参考素材。此分支不会替换其他资产。

## 参考和限制

- 正面施工图：[汪苏泷 Studio 罗曼 101 官方实拍名册](https://www.sina.cn/news/detail/5251697153671887.html)。按实体服装的布面颜色与结构做主体，平姿势时保留服装真实比例方向，不把拍摄时歪身/透视当几何。
- 辅助：[DJ 官方三视设定](https://www.sina.cn/news/detail/5182239316902396.html)、[Goodbye 官方三视设定](https://www.sina.cn/news/detail/5213281677478968.html)。这两张是设计资料而非照片，主要用于判断被挡住的背面和脚部拓扑。设计设定与实拍有差异时保留实拍配色关系；不能确认的地方是可编辑推断。
- [DJ 初印象入口（P17）](https://www.bilibili.com/video/BV1SCixB1EAo/?p=17)、[Goodbye 初印象入口（P19）](https://www.bilibili.com/video/BV1SCixB1EAo/?p=19)。已目检两段公开首帧，完整视频无法访问。首帧实拍补证 DJ 红橙鞋和紫腿、Goodbye 橙鞋和黄色毛绒躯干；DJ 首帧使用与官方名册同一动作，不计成独立证据。
- 采用相同虚拟镜头检查正、斜前、侧、背四面和真实折角，不把这些图冒充与原照对齐叠图。没有精确实测尺寸或实拍相机参数；侧后未通过独立留出实拍验收。

## 验收与编辑

- DJ R04 和 Goodbye R04 两个压缩 .blend 均可独立编辑，文件夹内 QA 报告记录再次打开、四台正交相机、独立网格、封闭面与外链检查和文件 SHA‑256。
- 服装物件与仅渲染毛绒为分组，配饰纹样为独立网格。场景单位仅为复刻比例，不可作为实物制作尺寸。
- 模型在 Blender 5.2.0 生成。可重建：
  `blender -b -t 4 --python-exit-code 9 -P build_roman_duo_final.py -- DJ`
  或把最后一个参数改为 `Goodbye`。脚本会输出 .blend 和四幅中性光审图。
- 这里提供工艺候选，不标正式复刻通过。没有内嵌、公开复制或附加任何私人参考素材。

