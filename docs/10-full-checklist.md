# ⑩ 从零到一完整清单（自定义文明 mod）

> 照此清单开发新文明 mod 可避免绝大部分弯路。每一步都标注了常见坑。

## Step 0 前置检查

- [ ] 确认目标规则集（风云变幻 = Expansion2，需要《风云变幻》DLC）
- [ ] 确认游戏版本机制（最终版：GameSpeeds 只有 CostMultiplier 单乘数，见 docs/07 番外）
- [ ] 找官方最小 DLC 作模板（如 `DLC/Byzantium_Gaul/`：文明+领袖+区域+单位完整示例）

## Step 1 目录与 modinfo

- [ ] `Mods/<ModName>/` + 同名 `.modinfo`
- [ ] modinfo `<Files>` 列出**全部**文件（遗漏=不加载；README/modinfo 本身不用列）
- [ ] `<ActionCriteria>`：`<GameCoreInUse>Expansion2</GameCoreInUse>`（不要加 LeaderPlayable）
- [ ] **文本双加载**：`<UpdateText>` 同时放 `<FrontEndActions>` + `<InGameActions>`
- [ ] UpdateArt（.dep）同样双加载

## Step 2 游戏数据（Data/*.xml，UpdateDatabase 加载）

- [ ] `Types` 表：注册文明/领袖/特色单位/区域/能力/总督等全部 Type（**先注册再使用**）
- [ ] 新单位/区域**必须**挂 `TraitType` + Traits 表注册（否则外键失败）
- [ ] 自定义单位 `PseudoYieldType`/`AiType` 必须用**游戏已有值**
- [ ] `CivilizationTraits`/`LeaderTraits` 绑定 trait → `TraitModifiers` 挂 modifier
- [ ] 文明专属单位解锁：`UnitReplaces`/`CivilizationTraits` 或初始解锁用 `UnitAiInfos`+`MajorStartingUnits`
- [ ] 首都：`CivilizationLeaders.CapitalName`（⚠️ 城市名文本键必须与官方查重）

## Step 3 文本（Text/*.xml，UpdateText 双加载）

- [ ] **格式铁律**：`<GameData><LocalizedText><Row Language="en_US" Tag=".." Text=".."/></LocalizedText></GameData>` 属性格式
- [ ] ⚠️ 避免 `<BaseGameText>`/`<EnglishText>`（视图，一冲突整个文件文本全灭）
- [ ] ⚠️ 避免 `<Replace>`（依赖键已存在，en_US 失败则中文全失效）
- [ ] 语言代码：简体中文 = `zh_Hans_CN`
- [ ] 文本键与官方查重（`scripts/key_check.py`）
- [ ] 能力描述里的 `[ICON_xxx]` 用官方词表（docs/04 第 6 节）

## Step 4 图标/颜色（独立数据库！）

- [ ] **图标**：Data/Icons.xml 走 `UpdateIcons`（IconManager 库）
- [ ] **颜色**：Data/Colors.xml 走 `UpdateColors`（ColorManager 库）或直接引用 `COLOR_STANDARD_*`
- [ ] ⚠️ 以上两表**绝不能**放进 gameplay XML（UpdateDatabase）→ 报"表不存在"
- [ ] DLC 专属图标自建（IconAliases 不能引用未加载的 DLC 图标）

## Step 5 前端玩家配置（领袖出现在选择界面的关键！）

- [ ] Data/Config.xml（`<GameInfo>`）注册 `Players` 表：`Domain="Players:Expansion2_Players"` + 文明/领袖/能力名/图标键
- [ ] `PlayerItems` 表：特色区域/单位在选人界面的展示条目
- [ ] modinfo `<FrontEndActions>`：UpdateDatabase（Config）+ UpdateIcons + UpdateText
- [ ] ⚠️ 只注册游戏数据领袖**不会**出现在选择界面——必须 Players 表

## Step 6 ArtDef 三件套（立绘/模型/音乐，UpdateArt + .dep）

- [ ] **dep**：直接用官方 DLC 的 .dep 改 ID（完整库声明，不简化）
- [ ] **artdef 文件名 = dep 注册名 = 官方同名**（Leaders.artdef/Landmarks.artdef/Districts.artdef/Civilizations.artdef/FallbackLeaders.artdef）
- [ ] **立绘复用**：`Leaders.artdef` 复制官方领袖条目改名；`FallbackLeaders.artdef` 复制 fallback 条目
- [ ] **区域模型（两级 artdef，缺一不可！）**：
  - `Districts.artdef`：District 集合条目（本体 + Landmark Xref → Landmarks.artdef 的 DISTRICT_X + StrategicView + BuildStates）——从 Base 提取
  - `Landmarks.artdef`：Districts 集合模型条目（文化/时代变体，从 Base 提取含 `_Base` 通用变体）
- [ ] **音乐**：`Civilizations.artdef` 给文明加 Audio 子集合 `XrefName=England` → 复用官方音乐
- [ ] ⚠️ 任何一步缺失都**静默失败**（立绘回退 / 平地 / 无音乐），不报错——改完必进游戏实测

## Step 7 能力实现（modifier 优先）

- [ ] 效果先查速查表再写：`references/vanilla-modifiers.md` grep 关键词（官方 1000+ ModifierType 清单）；缺了再按 Token 经济四步精准定位官方文件
- [ ] **挂载表决定生效范围**：TraitModifiers=全局；DistrictModifiers/BuildingModifiers=SINGLE_CITY 限定区域/建筑
- [ ] **总督能力只支持城市级（SINGLE_CITY）**：玩家全局级 modifier 挂总督 promotion 不生效
- [ ] Requirement 分类齐全（CITY/PLAYER/UNIT/PLOT...），`SubjectRequirementSetId` 限作用对象
- [ ] LUA 只用于"动态跟随"（`ChangeAbilityCount`）；其他全数据实现

## Step 8 验证与测试

- [ ] XML 格式解析（全部 .xml/.artdef/.dep/.modinfo）
- [ ] Schema 校验：表名/列名对照官方（`scripts/column_check.py`）
- [ ] Type/Modifier/Requirement 存在性：对照官方 Types/Modifiers/Requirements
- [ ] 引用完整性：Modifier↔Arguments、ReqSet↔Req↔Args、挂载表↔Modifier 双向
- [ ] 文本键：中英齐全 + 与官方无冲突（`scripts/key_check.py`）
- [ ] LUA 语法（luaparser）+ 无 IsMajor/GetCivilizationType/goto 残留
- [ ] 游戏内实测（**新开一局**）：选择界面→立绘→进图→建造→音乐→能力面板
- [ ] 若进图报错：`Database.log` 搜 Failed Validation（docs/09）

## 方法论总结

1. **先查速查表，再查官方，最后查社区**：references/ 速查表覆盖表结构/枚举/Modifier 清单；官方文件只做精准 grep，不通读
2. **理解"挂载=何时生效、Collection=影响谁、Requirement=条件"**：三者独立，想清楚再写
3. **文本/图标/颜色/数据分库**：各走各的 Action，别混放
4. **LUA 是最后手段**：优先数据实现；LUA 只用 PlayerConfigurations 判断玩家、用官方验证过的 API
5. **每改必查日志**：Modding.log（Error parsing）/ Database.log（SQL 错误）/ Lua.log（runtime error）
6. **测试要新开一局**：旧存档不重载 mod 数据
