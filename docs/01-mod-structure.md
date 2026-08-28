# ① Mod 结构与加载流程

## 1. 整体结构

文明6 的 mod = 一个文件夹 + `*.modinfo` 清单文件。游戏通过 modinfo 知道要加载哪些文件、以什么顺序、在什么条件下加载。

```
MyMod/
├── MyMod.modinfo        ← 清单（必填）
├── Data/*.xml|*.sql     ← 游戏数据（文明/单位/区域/modifier/文本等）
├── Text/*.xml           ← 文本
├── Lua/*.lua            ← 脚本
├── ArtDefs/*.artdef     ← 美术定义（模型/立绘/动画）
├── *.dep                ← artdef 依赖清单
└── Platforms/*/BLPs/    ← 贴图（BLP 打包产物）
```

**约定**：modinfo 文件名与文件夹名建议一致（不一致也可以）。

## 2. modinfo 节点结构

| 节点 | 作用 |
|------|------|
| `<Properties>` | mod 名称/描述/作者/版本（Name 可用 LOC_ 键多语言） |
| `<Files>` | **所有**资源文件的注册清单（不能遗漏任何文件；README/modinfo 本身不用列） |
| `<ActionCriteria>` | 加载条件判定（`GameCoreInUse`=规则集 / `LeaderPlayable`=领袖启用 / `ModInUse`=依赖其它 mod） |
| `<FrontEndActions>` | 前端数据库加载（mod 界面/文明选择界面用） |
| `<InGameActions>` | 游戏内数据库加载 |
| `<Dependencies>` / `<References>` | mod 依赖声明 |

```xml
<?xml version="1.0" encoding="utf-8"?>
<Mod id="GUID" version="1.0.0">
  <Properties>
    <Name>LOC_MOD_NAME</Name>
    <Description>LOC_MOD_DESC</Description>
    <Authors>你的名字</Authors>
  </Properties>
  <Files>
    <File>Data/Gameplay.xml</File>
    <File>Data/Config.xml</File>
    <File>Data/Icons.xml</File>
    <File>Text/Text.xml</File>
    <File>Lua/Script.lua</File>
    <File>ArtDefs/Civilizations.artdef</File>
    <File>Susa.dep</File>
    <File>Platforms/Windows/BLPs/UI/Icons.blp</File>
    ...
  </Files>
  <ActionCriteria>
    <GameCoreInUse>Expansion2</GameCoreInUse>
  </ActionCriteria>
  <FrontEndActions>
    <UpdateDatabase id="FE_Config"><File>Data/Config.xml</File></UpdateDatabase>
    <UpdateIcons id="FE_Icons"><File>Data/Icons.xml</File></UpdateIcons>
    <UpdateText id="FE_Text"><File>Text/Text.xml</File></UpdateText>
    <UpdateArt id="FE_Art"><File>Susa.dep</File></UpdateArt>
  </FrontEndActions>
  <InGameActions>
    <UpdateDatabase id="IG_Gameplay"><File>Data/Gameplay.xml</File></UpdateDatabase>
    <UpdateIcons id="IG_Icons"><File>Data/Icons.xml</File></UpdateIcons>
    <UpdateText id="IG_Text"><File>Text/Text.xml</File></UpdateText>
    <AddGameplayScripts id="IG_Lua"><File>Lua/Script.lua</File></AddGameplayScripts>
    <UpdateArt id="IG_Art"><File>Susa.dep</File></UpdateArt>
  </InGameActions>
</Mod>
```

**关键认知（真实项目验证）**：

1. **前端和游戏内是两套独立的数据库**——文本/图标/颜色等必须两边都加载。只挂一端 → 游戏内显示 `LOC_XXX` 代码。
2. InGameActions 的动作用 `<Criteria>` 子元素（社区标准）或 `criteria="..."` 属性（官方 DLC）均可；FrontEndActions 不带 criteria。
3. 同一个 UpdateText/UpdateIcons/UpdateArt 动作可以同时出现在 FrontEnd 和 InGame（id 可以不同）。
4. `<ActionCriteria>` 用 `<GameCoreInUse>Expansion2</GameCoreInUse>` 锁定风云变幻规则集；**不要加 LeaderPlayable**——那是模式启用判断。

## 3. 官方 Action 类型

| Action | 写入的数据库 | 内容 |
|--------|-------------|------|
| UpdateDatabase | Gameplay 数据库 | 游戏数据表（Types/Civilizations/Units/Districts/Modifiers…） |
| UpdateText | Localization 数据库 | 文本（LocalizedText 表） |
| UpdateIcons | IconManager 数据库 | 图标（IconDefinitions/IconTextureAtlases/IconAliases） |
| UpdateColors | ColorManager 数据库 | 颜色（Colors/PlayerColors） |
| UpdateArt | Art 系统 | .dep → artdef |
| AddGameplayScripts | 游戏内脚本 | LUA |
| UpdateAudio | 音频系统 | .wem/.bnk/.ini |

**铁律**：Colors/PlayerColors 和 IconDefinitions **不能**放进 gameplay XML（各自在独立数据库），否则报"表不存在"。详见 docs/06。

## 4. 路径约定（不同机器请替换）

| 含义 | 常见位置 |
|------|----------|
| 游戏安装目录 | 例：`<Steam库>\steamapps\common\Sid Meier's Civilization VI` |
| Mods 目录 | 用户文档下：`<我的文档>\Sid Meier's Civilization VI\Mods` |
| 游戏日志目录 | `%LOCALAPPDATA%\Firaxis Games\Sid Meier's Civilization VI\Logs` |
| 创意工坊 mod 目录 | `<Steam库>\steamapps\workshop\content\289070`（289070 = 文明6 AppID） |
| Civ6 SDK | `<Steam库>\steamapps\common\Sid Meier's Civilization VI SDK`（AppID 404350） |

> ⚠️ 含撇号/空格的路径（如 `Sid Meier's`）在 shell 里容易引号出错，长命令建议从 Python 脚本驱动而非内联 bash。

## 5. 加载顺序与规则集

- 官方数据（Base + DLC）先加载，**DLC 永远在自定义 mod 之后**加载到前端库——这决定了 IconAliases 不能引用 DLC 图标（见 docs/06）。
- 规则集：原版（无 Domain）/ 迭起兴衰（`Expansion1`）/ 风云变幻（`Expansion2`）。做自定义文明建议锁 `Expansion2` 并要求 Gathering Storm。
