---
name: civ6-mod-making-kit
description: 文明6 (Civilization VI) mod 制作全流程方法论，附原版数据速查表（省 token）。覆盖自定义文明/领袖/单位/区域/建筑/总督、Modifier 与 Requirement 系统、文本本地化、LUA 脚本、图标颜色、artdef 3D 模型与音乐复用、BLP 美术打包、日志故障诊断。带 10 章深度文档（docs/）、原版速查表（references/）、可复用脚本（scripts/）与从零到一完整清单。当用户要求"做一个文明6 mod / 文明6 mod 不生效 / 文明6 文本显示 LOC 代码 / 文明6 图标空白 / 文明6 进图报错"等场景时使用。
---

# 文明6 Mod 制作方法论（总纲）

> 从零到一、经过真实项目反复验证的文明6 mod 制作方法论。
> 本文件是速查入口；深度细节在各章节文档（docs/）中。

## 模型适配说明

> ⚠️ 本方法论主要在**免费 DeepSeek**、低价 **GLM（glm-5.3-flash）** 与 **HY4** 上测试迭代。
> **GPT / Claude 等模型的工作方式可能与此不符**（对文档的遵循度、工具调用习惯、上下文管理策略不同），使用时请根据所用模型自行调整流程与检索节奏。

## 何时使用

用户要制作或修改《文明6》(Sid Meier's Civilization VI) 的 mod，包括：

- 自定义文明 / 领袖 / 特色单位 / 特色区域 / 特色建筑 / 总督
- 数值调整（速度、科技成本、单位属性、产出加成）
- 文本本地化（中英等多语言）
- 美术（领袖立绘、文明/单位图标、总督头像、外交背景）打包进 BLP
- LUA 脚本逻辑
- 排查 mod 报错（文本显示 LOC 代码、图标空白、能选领袖但进图报错、区域平地等）

## 核心心法（三句话）

1. **一切实体都是 Type**：文明/领袖/单位/区域/建筑/Trait/能力/总督……都必须先在 `Types` 表注册（Kind 用游戏已有值），再在其他表引用。先注册、再使用。
2. **挂载表决定"何时生效"，Collection 决定"影响谁"，Requirement 决定"什么条件下"**：三者互相独立，想清楚再写。
3. **四套独立数据库**：游戏数据（UpdateDatabase）、文本（UpdateText）、图标（UpdateIcons）、颜色（UpdateColors）各走各的 Action，绝不混放；文本必须前端+游戏内**双加载**。

## 铁律速查（细节见 docs/）

### 数据与结构
1. 文本双加载：同一个 UpdateText 动作同时放在 `<InGameActions>` 和 `<FrontEndActions>`（两套 Localization 数据库，只加载一端 → 游戏内显示 LOC 代码）。
2. 文本最稳写法：`<GameData><LocalizedText><Row Language="en_US" Tag=".." Text=".."/></LocalizedText></GameData>`。**避免** `<BaseGameText>`/`<EnglishText>`（视图触发器，一冲突整个文件文本全灭）和 `<Replace>`（依赖键已存在）。文本键必须先与官方查重。
3. Colors/PlayerColors 走 `UpdateColors`，Icon 各表走 `UpdateIcons`，都进独立数据库，**绝不能**放进 gameplay XML（UpdateDatabase）。
4. 新单位/区域必须挂 `TraitType` 且 `Traits` 表注册；自定义单位的 `PseudoYieldType`/`AiType` 只能用游戏已有值。
5. 挂载表决定生效范围：`TraitModifiers`=玩家全局；限定区域/建筑用 `DistrictModifiers`/`BuildingModifiers` + SINGLE_CITY 类 modifier（参照官方兵营链路）。
6. 总督 promotion 只支持城市级（SINGLE_CITY）效果；玩家全局级 modifier 挂总督 promotion 不生效。

### LUA
7. 判断文明/领袖一律用 `PlayerConfigurations[pid]:GetCivilizationTypeName()` / `GetLeaderTypeName()`——**pPlayer 没有 IsMajor()/GetCivilizationType() 等方法**，用了每回合 runtime error。
8. 每回合事件：`GameEvents.OnGameTurnStarted.Add(fn)`（参数=回合数）；玩家遍历：`PlayerManager.GetAliveIDs()`；玩家单位：`Players[pid]:GetUnits():Members()` 返回 `(i, unit)` 双变量。
9. Lua 5.1 不支持 `goto`。
10. 能用数据 modifier 实现的效果绝不写 LUA；LUA 只留给"动态跟随"类需求。

### artdef / 3D / 音乐
11. mod 的 artdef **文件名必须与 .dep 的 `ArtDefPath` 注册名一致**，最佳实践=与官方同名（`ArtDefs/Leaders.artdef` 等）。自定义前缀名=静默失败（立绘回退默认、区域平地、不报错）。
12. .dep 用官方完整结构：直接抄官方 DLC（如 Byzantium_Gaul）的 .dep 改 ID，保留全部 SystemDependencies/ArtDefDependencies/LibraryDependencies。简化版 dep → 贴图资源加载不全。
13. 区域 3D 模型 = **两级 artdef**：`Districts.artdef`（本体 + Landmark Xref）+ `Landmarks.artdef`（模型条目）。缺任何一个 → 平地。
14. 音乐复用 = 在 `ArtDefs/Civilizations.artdef` 给文明加 `Audio` 子集合 `XrefName=England` 等官方文明名（游戏触发 `Play_Music_<XrefName>`，复用官方 bank，无需自制音频）。

### BLP 美术管线
15. BLP 打包纯命令行可行：Civ6 SDK（AppID=**404350**）自带 `AssetModTools\Cooker\Civ6AssetCooker_FinalRelease.exe`，无需 ModBuddy GUI。
16. 类名两套（写反必失败）：`.xlp` 的 `m_ClassName`=`UITexture`（UI图标）/`LeaderFallback`（立绘）；`.tex` 的 `m_ClassName`=`UserInterface`（UI图标）/`Leader_Fallback`（立绘）。
17. **BLP 包名必须用官方标准名**：领袖立绘=`LeaderFallbackImages`、选人/加载/外交 UI 图=`UI/UI_Leaders`、图标=`UI/Icons`。自定义包名=静默不加载（"Unable to resolve Package"），所有界面空白。
18. 图标必须多尺寸 + Atlas：`IconTextureAtlases` 每个 IconSize 一行 + `IconDefinitions` 用 Atlas/Index 收口。缺哪个尺寸哪个界面空白。
19. 纯 2D 立绘方案：**不提供 Leaders.artdef**（modinfo Files 和 dep 的 ArtDefPath 都不声明）→ 3D 场景自动回退立绘；配 LoadingInfo / DiplomacyInfo / PortraitBackground 三件套。
20. 手写 DDS：`dwPitchOrLinearSize`=width×4（每行字节数），不是整图字节数，写错图像撕裂；Cooker 接受未压缩 `PF_R8G8B8A8_UNORM`。

### 文本与界面
21. `Civilizations.Description` 是加载界面**顶部大标题**，官方格式是短词（如 "Japanese Empire"），绝不写长文；文明长背景写 `LOC_LOADING_INFO_<LeaderType>`。
22. `Players.Portrait="LEADER_X_NEUTRAL"` 会自动找同名 `LEADER_X_NEUTRAL_DIP`，无需配置。**尺寸规格（游戏实测）**：立绘 NEUTRAL=竖版原图 **1:1 直显**（官方基准 700x1016，构建端绝不 trim 底部——切了就"半身/缺脚"）；载入/外交背景=**横版 1920x1080**。背景矮了在下面露缝、竖了在两端露黑边——UI 的 `StretchMode="Auto"` 是原尺寸绘制不缩放（铁律 38）。
23. `Governors.PortraitImage` 填**纹理名**（全局按名查 BLP），不是 `ICON_` 名。
24. 文本里的 `[ICON_XXX]` token 必须用**官方真实词表**（在官方 `Base/Assets/Text/en_US/*.xml` 里 grep 查全），写错=界面显示原文。
25. 领袖头像源图必须**预裁成圆形**（UI 不做遮罩）；文明图标反而是方形。
26. IconAliases 的 OtherName 只能引用**已加载**的图标——DLC 图标（如 `ICON_GOVERNOR_*` 在迭起兴衰）mod 加载时还没注册，会外键失败，需自建图标。

### 诊断
27. 进图报错（能选领袖、一点开始就失败）→ `Database.log` 搜 `Failed Validation`；**不带文件名的** `Invalid Reference on <表>.<列>` 才致命（带文件名的 XMLSerializer 报错只是跳过该行）。
28. **XMLSerializer 级联陷阱**：一个文件里表名写错 → `no such table` → 该文件**后续所有表**都不插入 → 前面已插入的表引用悬空 → Failed Validation。写错表名比写错值致命得多。
29. 排查前先 `grep "Loading Mod -" Modding.log` 确认实际启用了哪些 mod（创意工坊 mod 也算）。
30. 测试必须**新开一局**：旧存档不重载 mod 数据。

### 实战补遗（多领袖 / 高阶场景）
31. **Lua 档位映射：排序方向必须匹配遍历方向**。降序表 `{85,75,60,...}` + `ipairs` 正向遍历 = 第一个满足条件的永远是最高阈值 → 档位完全颠倒。正确写法：升序表+反向遍历，或降序表+正向遍历返回 `#T-i`。任何"按数值映射档位"的代码先想清楚方向。
32. **数值假设永远以官方 XML 为准**：写代码前先 grep 官方 `Units.xml` 查真实 Combat（如骑兵系 Horseman=36 / Knight=50 / Cavalry=62 / ModernArmor=95）——凭印象/旧资料写的数值几乎全错。
33. **LoadingInfo 与 DiplomacyInfo 表结构不同**：`LoadingInfo` 主键是 `LeaderType`（`<Row LeaderType="LEADER_X" .../>`）；`DiplomacyInfo` 主键是 `Type` 但实际填 LeaderType（`<Row Type="LEADER_X" BackgroundImage="..."/>`）。两表都放游戏数据 XML（`<GameData>` 根）走 UpdateDatabase 即可，无需前端动作。
34. **多领袖 mod（一文明 N 领袖）**：`CivilizationLeaders` 一文明 N 行；Players / PlayerColors / LoadingInfo / DiplomacyInfo / LeaderQuotes 各 N 套；文明特色条目（PlayerItems 等）**每个领袖都要列一份**。结构参考官方双领袖 DLC（印度/希腊）。
35. **多领袖 BLP 纹理顺序**：Cooker 按**纹理尺寸**分组打包（大尺寸在前）；`UILeaders.xlp` 的 entry 顺序必须与之同步——顺序错位可能读到错误纹理（表现为立绘错乱/金发默认领袖）。
36. **图标圆/方按 UI 槽位定（游戏实测）**：文明徽章、兵种图标、领袖头像、**建筑图标**=**圆形**（四角 alpha=0）；**总督肖像=抠图无背景（非圆形！）**——官方默认就是透明抠图人物；总督晋升徽章=方形（暂定待实测）。源图就算画的是圆形图案，只要外层是不透明方块，UI 圆槽一套就露方角——生成时要求 "circular medallion contained within the circle"，裁到圆盘外接框。
37. **总督形象没图 = 两个 bug 叠加**：①`Governors.Image="GOVERNOR_X"` 会让 UI 去找 **`ICON_GOVERNOR_X`** 及 `_FILL`/`_SLOT`/`_PROMOTION` 三个变体，缺一个就空白（四个可指向同一 Atlas 同一 Index 省图）；②`PortraitImage` 必须写**完整纹理名含 `_256` 后缀**，引擎不会自动补。

### 实战补遗二（美术实测与诊断，38-49）
38. **`StretchMode="Auto"` 无 Size = 贴图原尺寸 1:1 绘制，不缩放铺满**：竖版背景（如 1080x1920）在 1920 屏两端各露 ~420px 黑边；矮版背景下面露缝。背景类图必须按目标屏幕比例出图。
39. **载入背景与 NEUTRAL 立绘必须独立源**：背景图嵌了角色、立绘又用同一张 → 载入界面同屏两个角色。背景=**无角色纯场景**横版，剪影/立绘单独出。
40. **"领袖图下半身消失"先查构建裁切**：载入 Portrait 全图 1:1 直显零裁切，问题几乎都出在构建端 trim（哪怕只为去水印裁的 300px，就切掉源图底部 19.5%）。构图安全线：**人物全身落在源图上部 ~78% 内**；下次构建 trim 归零。
41. **XMLSerializer 错误顺序暴露**：一次只报第一个错误，修完重启才暴露下一个——连环错要靠模拟加载一次抓全。`UNIQUE constraint failed`（重复表块/撞官方已有 ID）与写错表名**同样中止该文件后续所有表**。
42. **改完 XML 三查**：①每表块数=1（`grep -c "<表名>"`）②自定义 ID 先 grep 官方查重（语义一致就复用官方，别重复定义）③不留 `=""` 空串属性——官方从不写空串，空串≠NULL 会撞外键。
43. **总督肖像=rembg 抠图无背景** + alpha 拉实（<10 置 0 清噪点、≥128 拉 255 防衣袍透底），**不加圆形遮罩**（切发丝）。AI 生图的 `background:"transparent"` 是假透明（棋盘格印在 RGB 里、alpha 全 255），抠完必须检查透明像素数量。
44. **立绘融入 UI 两招**：暗角融合（边缘渐变到 UI 底色，只动 RGB 不动 alpha）；总督 256 图标用**头肩特写裁切+锐化**，别拿全身图直接缩——人脸占比 20% 出来就是马赛克。
45. **水印默认只检测不裁切**（平坦背景/海面会误判成水印），检出才处理且位置感知，禁固定 trim_bottom。批量推广任何视觉改动前，先做像素级模拟预览再全量应用。
46. **Lua 无 RemoveModifier**：动态档位用"步进式幂等"——STEP 累加档 + `OwnerStackLimit/SubjectStackLimit=1` + `GetProperty` 记已达档，只增不减，不做档位切换。
47. **`REQUIREMENT_PLAYER_IS_AI` 语义="非人类"**：蛮族和城邦也满足——只给大文明 AI 上增益必须组合 requirement set（加 `REQUIREMENT_PLAYER_IS_BARBARIAN` + Inverse=true）排除蛮族。
48. **BLP 顺序验证用纹理名字符串法**（像素指纹法对图标无区分度）；3+ 领袖时 Cooker 会重排 BLP 条目，用**两遍 Cooker** 收敛 XLP 与 BLP 物理顺序一致（输出 ALL ALIGNED）。
49. **判据方法论**：当检查结果"两个候选值几乎相等"时，别靠浮点噪声定胜负，要换判据本身；别在已被证明的检查上再叠启发式——只会制造假警报。

## Token 经济（先读表，再动手）

写 mod 最烧 token 的行为是反复遍历原版文件。**任何查询严格按下面顺序走**：

1. **先查速查表**（references/，由官方文件预生成，几十 KB 按需 grep）:
   - `vanilla-cheatsheet.md`：常用表的主键+全部列名、KIND/YIELD/ERA/DOMAIN/PSEUDOYIELD 官方枚举值——表名/列名/枚举值查询 90% 到此终结。
   - `vanilla-modifiers.md`：官方 1000+ ModifierType / 300+ RequirementType 全清单（按前缀分组）——实现效果前先 grep 关键词，确认官方有现成类型。
2. **速查表没有，再一步定位官方文件**（精准 grep，不是全库搜）:
   - 找某表的数据实例: `grep -rl "<表名>" "<游戏目录>/Base/Assets/Gameplay/Data"`
   - 找某 Type 定义/使用处: `grep -rl "<Type名>" "<游戏目录>/Base/Assets"`（DLC 内容再加 DLC 目录）
3. **找到文件只读相关行**: `grep -n -A5 "<Type名>" "<文件>"`——绝不通读整文件、绝不递归整个游戏目录。
4. **绝不凭记忆猜**表名/列名/枚举值——猜错就是 Failed Validation，速查表与官方 schema 是唯一事实来源。

> 官方 XML 有两种行格式：属性式 `<Row Type="X" .../>` 与子元素式 `<Row><Type>X</Type></Row>`，引擎都认；速查表脚本两种都已覆盖。

## 标准工作流（从零做一个文明 mod）

> 完整打勾清单见 `docs/10-full-checklist.md`。

1. **前置**：确认规则集（风云变幻 = `Expansion2`，需 Gathering Storm DLC）；按上面"Token 经济"先查速查表，官方最小 DLC（Byzantium_Gaul）只当结构模板**精准 grep**，不通读。
2. **目录与 modinfo**：`Mods/<ModName>/` + 同名 `.modinfo`；`<Files>` 列出全部文件；文本双加载。
3. **游戏数据**（UpdateDatabase）：Types 先注册 → Traits → CivilizationTraits/LeaderTraits → 实体表 → TraitModifiers。
4. **文本**（UpdateText，双加载）：LocalizedText + Row 属性格式，键查重。
5. **图标/颜色**（UpdateIcons / UpdateColors 独立库）。
6. **前端 Players 配置**（FrontEndActions）：不注册 Players 表领袖不会出现在选择界面。
7. **ArtDef 三件套**（UpdateArt + .dep）：立绘/模型/音乐。
8. **能力实现**：modifier 优先，LUA 最后。
9. **验证**：脚本校验（scripts/）+ 三个日志（Modding/Database/Lua）+ 新开一局实测。

## 文档导航

| 章节 | 内容 |
|------|------|
| [docs/01-mod-structure.md](docs/01-mod-structure.md) | mod 结构、modinfo 节点、Action 类型、加载流程 |
| [docs/02-database-and-types.md](docs/02-database-and-types.md) | Type 体系、Trait 绑定、创建实体链路 |
| [docs/03-modifier-system.md](docs/03-modifier-system.md) | Modifier 五层结构、挂载表、Requirement 分类、常用 modifier 速查 |
| [docs/04-text-localization.md](docs/04-text-localization.md) | 两套本地化库、文本格式铁律、键查重 |
| [docs/05-lua-scripting.md](docs/05-lua-scripting.md) | LUA API 铁律、常见错误、设计原则 |
| [docs/06-icons-colors.md](docs/06-icons-colors.md) | 图标多尺寸+Atlas、IconAliases 边界、颜色 |
| [docs/07-artdef-3d-music.md](docs/07-artdef-3d-music.md) | .dep、artdef 命名、区域两级模型、音乐复用 |
| [docs/08-blp-art-pipeline.md](docs/08-blp-art-pipeline.md) | 命令行 BLP 打包全流程、类名两套、官方包名 |
| [docs/09-debugging.md](docs/09-debugging.md) | 日志定位、Failed Validation、级联陷阱、症状→原因速查 |
| [docs/10-full-checklist.md](docs/10-full-checklist.md) | 从零到一完整打勾清单 |

## 脚本工具（scripts/）

- `column_check.py`：解析官方 schema（420+ 表），校验 mod 每张表的列名/表名，揪出写错的列。
- `key_check.py`：文本键与官方全量键查重，防撞键。
- `scan_logs.py`：一键扫描三个日志，输出致命/无害结论。
- `gen_cheatsheet.py`：从本机游戏文件重新生成 references/ 两份速查表（游戏大版本更新后建议重跑）。

## 速查表（references/，写 mod 的第一查询点）

- `vanilla-cheatsheet.md`：常用表主键+列名速查、官方枚举值、精准检索策略（Token 经济四步）。
- `vanilla-modifiers.md`：官方 ModifierType（1003）/ RequirementType（300）全清单，按前缀分组，供 grep。
- 生成命令：`python scripts/gen_cheatsheet.py --game "<游戏目录>"`。

## 权威资源（详见 references/resources.md）

- Sukritact Modding Wiki（Modifier/Effect/Requirement 权威）
- Hemmelfort 中文教程（TraitType/文本/LUA）
- CivFanatics《Using Modifiers》系列
- **速查表是第一参考**：references/ 两份速查表预生成自官方文件；官方文件按"Token 经济"四步精准检索，不遍历。

## 铁律背后的方法论

- **先查速查表，再查官方，最后查社区**：references/ 速查表 → 官方文件精准 grep → 社区教程。
- **理解三件事**：挂载=何时生效、Collection=影响谁、Requirement=什么条件。
- **文本/图标/颜色/数据分库**：各走各的 Action，别混放。
- **LUA 是最后手段**：优先数据实现。
- **每改必查日志**：Modding.log / Database.log / Lua.log。
- **静默失败是常态**：artdef 命名错、BLP 包名错、文件名不匹配，都不报错——改完必进游戏实测。
