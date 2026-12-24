# 版本来源

本地兼容名称为 concert-asset-rebuild。早期 v1.3.0 基于[通用上游 v1.2.4](https://github.com/yang0w0/blender-asset-rebuild-skill/tree/7e92a12d31f2d658e8104fb18f42522ee01a0c97/skills/blender-asset-rebuild)，在此副本加入深度层级核验与通用性约束。此版本号仅对应兼容副本。

兼容副本 v1.3.3 的多图施工及独立验收流程同步自[通用上游 v1.2.8](https://github.com/yang0w0/blender-asset-rebuild-skill/tree/cbfdc2c10704939b57e533fe96bd91c18836ef7a/skills/blender-asset-rebuild)，保留本地层级核验要求。

v1.3.19 合并项目版 v1.3.18 与全局版 v1.3.11+post.1。保留全局比例回归、表面与纤维检查、交付校验和三个渲染工作流模块。兼容名称沿用历史名称，任务范围由 SKILL.md 界定。

[独立仓库 v1.3.19](https://github.com/yang0w0/blender-asset-rebuild-skill/tree/73c9ab57df59cf956796bc9c975d0714b103ecfa/skills/blender-asset-rebuild) 与本版本共享技能正文、参考资料和脚本，保留各自的安装名称。项目子模块固定在该提交。

## 本地维护

维护时先解析项目与全局入口的真实目录。若指向同一目录，只更新一次文件与 SKILL.md 中的版本，禁止对两个入口做互相清空或镜像复制。更新后从两个入口核对版本、相对路径和 SHA-256，忽略运行缓存，并执行适用的测试。移动工程前先保留可恢复副本，迁移后检查链接。

若发现两个入口已分离，先比较双方相对上次共同版本的变化，保留单侧新增，逐项合并双侧修改并检查删除意图，不能单凭版本号覆盖。只在授权的本地安装范围内恢复同步。其他机器独立安装时无需依赖原项目目录。
