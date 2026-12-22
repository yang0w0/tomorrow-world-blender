# 罗曼 101 · 六只精修候选
Blender 5.2 LTS。尚未通过最终实拍验收。姿态、轮廓及材质仍需审阅。前两只预览关闭长绒以检查体块。
|角色|工程|模型预览|
|---|---|---|
|咘蓝朵|[Brando-R13b](Brando-R13b.blend)|[PNG](Brando-R13b.png)|
|没柿哒|[Okk-R03b](Okk-R03b.blend)|[PNG](Okk-R03b.png)|
|蓝波兔|[RabbitTwo-R03c](RabbitTwo-R03c.blend)|[PNG](RabbitTwo-R03c.png)|
|动磁哒磁|[DJ-R06c](DJ-R06c.blend)|[PNG](DJ-R06c.png)|
|菇得拜|[Goodbye-R06c](Goodbye-R06c.blend)|[PNG](Goodbye-R06c.png)|
|福来|[Welcome-R03c](Welcome-R03c.blend)|[PNG](Welcome-R03c.png)|

## 重建
使用空工作目录，将同仓库提交 f0b35114e892407a161cb5c40d6e541170b89bf9 签出至子目录 base。复制 base/Roman101 下 Brando-R12 和 Okk-R02 两个目录中的同名工程到工作目录。将两个脚本也复制至工作目录，依次运行以下命令。脚本会在当前目录生成新工程及预览。
~~~
blender -b --factory-startup --disable-autoexec -P second.py
blender -b --factory-startup --disable-autoexec -P fourc.py
~~~
QA.json 记录工程复开检查。SHA256SUMS 列出其余文件的 SHA-256。