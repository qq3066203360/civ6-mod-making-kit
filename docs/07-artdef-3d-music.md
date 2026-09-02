# ⑦ artdef / 3D 模型 / 音乐复用

## 1. 铁律：artdef 文件名 = dep 注册名 = 官方同名

mod 的 artdef 文件**必须与 `.dep` 中 `ArtDefPath` 注册名一致**，最佳实践是**与官方同名**：

```
ArtDefs/Leaders.artdef
ArtDefs/FallbackLeaders.artdef
ArtDefs/Districts.artdef
ArtDefs/Landmarks.artdef
ArtDefs/Civilizations.artdef
```

机制：

- dep 的 `ArtDefDependencies > ArtDefPath text="Leaders.artdef"` 声明"向官方 Leaders.artdef 注入"
- 游戏 UpdateArt 按此名在 **mod 目录**找同名文件，找到后与官方 artdef **合并**（`m_ReplaceMergedCollectionElements=false` = 追加不覆盖）
- 若文件用了自定义前缀名（如 `X_Leaders.artdef`）→ 游戏找不到 → **立绘回退默认领袖、区域无模型显示平地**，且不报错（**静默失败**，极难排查）

## 2. dep 必须用官方完整结构

简化版 dep（`LibraryDependencies` 为空）会导致区域模型贴图资源加载不全 → 显示平地。

- `SystemDependencies` 各 Consumer 的 `LibraryDependencies`（Leader/TileBase/CityBuildings/Unit/VFX/ColorKey/UITexture 等）声明模型贴图 .blp 包
- **最稳妥：直接用官方 DLC 的 .dep 改 ID**（例如 Byzantium_Gaul.dep，已含全部 17 个库 + 17 个 ArtDefPath），再放同名 artdef 即可

## 3. 区域 3D 模型 = 两级 artdef（缺一不可）

自定义区域要显示地图模型，需要**两个文件同时存在**：

### ① `ArtDefs/Districts.artdef`（m_TemplateName="Districts"，根集合 `District`）= 区域本体

- 逻辑属性（CanAffectBuildings/CanConnectToCanals）+ 子集合：
  - `Landmark` 子集合：**Xref → Landmarks.artdef 的模型条目**（关键链接！m_ElementName=DISTRICT_X + m_ArtDefPath="Landmarks.artdef"）
  - `StrategicView` 子集合：XrefName → StrategicView.artdef（如 CommercialHub）+ State → BuildStates（Completed/Pillaged/UnderConstruction）
  - `Audio` / `AmbPlay` / `AmbStop` 空集合

### ② `ArtDefs/Landmarks.artdef`（根集合 `Districts`）= 3D 模型条目

- m_Name=DISTRICT_X + 文化/时代变体
- 提取来源：**从 `Base/ArtDefs/Landmarks.artdef` 提取**（DLC 的补充条目可能只有特定文化变体如 OTTO → 欧洲文化匹配不到 → 平地；Base 条目含 `DIS_COM_Classical_Base` 等全文化通用变体）
- 提取脚本要点：ElementTree 定位 m_Name=DISTRICT_COMMERCIAL_HUB 的 Element → deepcopy → 改 m_Name + 条目内所有同名 Xref → 生成新文件（含 District 集合 + BuildStates 空集合）

**任何一步缺失 → 区域显示平地（静默失败）。** 也支持复用已有模型：Districts.artdef 的 Landmark Xref 指向 Landmarks.artdef 里已有的官方模型条目。

## 4. 文明主题音乐复用（无需自制音频）

- **音乐事件名 = `Play_Music_<Civilizations.artdef 的 Audio XrefName>`**（注意：是**文明级** Civilizations.artdef，不是 Leaders.artdef！）
- 官方 `Base/ArtDefs/Civilizations.artdef`：每个文明有 `Audio` 子集合，`XrefName=England/France/Germany...`
- 官方 `Base/Platforms/Windows/audio/Music_Bank.xml`：`Play_Music_England` 等事件 + 各文明主题 .wem

**✅ 正确做法**：新增 `ArtDefs/Civilizations.artdef`，给自定义文明加 `Audio` 子集合 `XrefName=England` → 游戏触发 `Play_Music_England` → **复用官方英国主题音乐，无需自制音频**。

```xml
<!-- Civilizations.artdef 结构（参照官方）：
     m_TemplateName="Civilizations"，集合 "Civilization"
     条目 m_Name="CIVILIZATION_X"，子集合 "Audio" →
     Element: ArtDefReferenceValue { m_ElementName="England", m_RootCollectionName="Audio",
                                      m_ArtDefPath="Civilizations.artdef", m_ParamName="XrefName" } -->
```

**❌ 错误做法（实测无效）**：`CivilizationAudioTags MusicOverride=true` + Leaders.artdef `Audio=ENGLAND`——`MusicOverride` 是给**自制 SoundBank** 的 mod 用的（自制 bank 事件名=`Play_Music_<文明类型名全大写>`，配合 MusicOverride=true 才有效），**不能复用官方音乐**。

自制音乐（社区 mod 做法）：Wwise 生成 .bnk + `UpdateAudio` 加载（Banks.ini 注册）。

## 5. 纯 2D 立绘方案（无 3D 领袖模型）

对齐官方"立绘 fallback"机制，完整三件套：

1. **不提供 Leaders.artdef**（modinfo `<Files>` 和 dep 的 `ArtDefPath` 都不声明）→ 3D 场景自动回退 `FallbackLeaders.artdef` 的 `FALLBACK_NEUTRAL_*` 立绘
2. **包名官方标准**：立绘包=`LeaderFallbackImages`、UI 图包=`UI/UI_Leaders`（见 docs/08）
3. **三张表**（纹理进 `UI/UI_Leaders.blp`）：
   - `LoadingInfo`：`ForegroundImage=<LEADER_X_NEUTRAL>`（竖版立绘 1:1 直显）+ `BackgroundImage=<LEADER_X_LOADING>`（**横版 1920x1080 无角色纯场景**）+ `PlayDawnOfManAudio=1`
   - `DiplomacyInfo`：`BackgroundImage=<LEADER_X_NEUTRAL_DIP>`（横版 1920x1080）
   - `Players.PortraitBackground`：缺省用名为 `<LeaderType>_BACKGROUND` 的纹理即可（PlayerSetupLogic.lua 优先读字段，fallback 按纹理名）

> ⚠️ **两表行格式不同，别抄混**（实测）：
> - `LoadingInfo` 主键是 `LeaderType`：`<Row LeaderType="LEADER_X" ForegroundImage="..." BackgroundImage="..." PlayDawnOfManAudio="1"/>`
> - `DiplomacyInfo` 主键是 `Type`（但实际填 LeaderType 的值）：`<Row Type="LEADER_X" BackgroundImage="..."/>`
> - 两表都放游戏数据 XML（`<GameData>` 根包裹），modinfo 加 InGameActions UpdateDatabase 即可生效。
>
> **多领袖 mod**：以上每张表每个领袖各一行/一套（Players、PlayerColors、LoadingInfo、DiplomacyInfo、LeaderQuotes 各 N 套），PlayerItems 文明特色每个领袖一份。

> ⚠️ **载入界面的三个实测铁律**：
> 1. 载入 UI 的 `StretchMode="Auto"` 无 Size = 贴图**原尺寸 1:1 绘制**——背景矮了下面露缝、竖了两端露黑边（1080x1920 在 1920 屏各露 ~420px），必须横版 1920x1080。
> 2. **背景与 NEUTRAL 立绘必须独立源**：背景嵌了角色、立绘又用同一张 → 同屏双角色。背景=无角色纯场景，剪影/立绘单独出。
> 3. 立绘 Portrait 全图 1:1 直显**零裁切**——"领袖下半身消失"几乎都是构建端 trim 切的（哪怕只为去水印裁 300px = 切掉源图底部 19.5%）。构图安全线：**人物全身落在源图上部 ~78% 内**，下次构建 trim 归零。

> 注意：音乐在 `Civilizations.artdef`，删掉 Leaders.artdef 不影响主题音乐。

## 6. 番外：自定义速度（GameSpeeds，最终版机制）

最终版补丁的 `GameSpeeds` 表只剩 **`CostMultiplier` 单乘数**（联机50/快速67/标准100/史诗150/马拉松300）+ `CivicUnlockMaxCost/PerTurnDrop/MinCost` 三参数——`ResearchPercent/UnitCostPercent` 等分类乘数**已不存在**。

- 想"科研慢/单位便宜"必须动基础成本表：`UPDATE Technologies/Civics SET Cost=ROUND(Cost*1.5)`（最终成本=基础成本×CostMultiplier/100，两层叠加）
- 时代切换=日历回合制（`GameSpeed_Turns` 的 MonthIncrement×TurnsPerIncrement，标准500/史诗750回合），与科研解耦 → 只放慢科研、时代会"跑赢"科技
- **自定义速度双库注册**：必须两个不同文件——①游戏内库 `<GameData>`（Types+KIND_GAMESPEED + GameSpeeds 含 CostMultiplier/CivicUnlock + GameSpeed_Turns 8段）走 UpdateDatabase；②前端配置库 `<GameInfo>`（GameSpeeds 仅 GameSpeedType/Name/Description/SortIndex，**无 Types/CostMultiplier 列**，加 Types 会报 "Table is not valid in FrontEndActions"）走 UpdateConfigurationDatabase；开局下拉从**配置库**查（SetupParameters.xml QueryId=GameSpeeds），不注册前端库则速度不显示。文本键 `LOC_GAMESPEED_*` 双端加载
