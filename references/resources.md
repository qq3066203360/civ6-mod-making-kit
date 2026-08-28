# 权威资源清单

> 以下资源是这份方法论的知识来源与后续深入学习入口。请优先支持原作者。

## 官方（第一参考！）

| 资源 | 位置 | 用途 |
|------|------|------|
| 官方游戏文件 | `Base/Assets/Gameplay/Data/*.xml` | 所有表的权威用法（先 grep 现成实现） |
| 官方 Schema | `Base/Assets/Gameplay/Data/Schema/*.sql` | 表结构/列名权威 |
| 官方文本 | `Base/Assets/Text/en_US/*.xml` | 文本键、`[ICON_xxx]` 词表查全 |
| 官方 artdef | `Base/ArtDefs/*.artdef` | 立绘/模型/音乐条目提取源 |
| 官方最小 DLC 模板 | `DLC/Byzantium_Gaul/` | 文明+领袖+区域+单位完整示例 |
| Civ6 SDK（Development Tools） | Steam AppID 404350 | `AssetModTools\Cooker\Civ6AssetCooker_FinalRelease.exe` 命令行打包 |

## 社区

| 资源 | 地址 | 用途 |
|------|------|------|
| **Sukritact Modding Wiki** | https://sukritact.github.io/civilization-modding-wiki/ | Modifier/Effect/Requirement 权威 |
| **Hemmelfort 中文教程** | https://hemmelfort.github.io/civ6/ | TraitType/文本/LUA 中文权威 |
| Civ6ModdingNotes（LUA 手册） | https://github.com/Hemmelfort/Civ6ModdingNotes | LUA API 手册 |
| **CivFanatics Using Modifiers** | https://forums.civfanatics.com/threads/using-modifiers-chapter-1-creating-and-attaching-modifiers.605835/ | Modifier 挂载体系 |
| CivFanatics Modding Tutorials & Reference | https://forums.civfanatics.com/forums/modding-tutorials-reference.289/ | 教程集合 |
| bilibili modinfo 详解 | https://www.bilibili.com/read/cv6792157/ | modinfo 结构中文入门 |
| Steam 创意工坊 | 文明6 创意工坊（AppID 289070） | 大量真实 mod 可作参考模板 |

## 方法论建议

1. **先查官方文件，再查社区**：任何效果先在官方 XML 里 grep 现成实现，社区资料用于理解原理
2. **参考优先级**：官方 DLC > 完整社区 mod > 纯数据 mod
3. **借鉴社区 mod 时注意**：尊重原作者，仅供学习参考，发布前做差异化
