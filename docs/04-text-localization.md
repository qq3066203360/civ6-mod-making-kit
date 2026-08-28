# ④ 文本本地化（最大的坑）

## 1. 两套 Localization 数据库

本地化数据库有**前端 + 游戏内两套**，文本必须在 `<InGameActions>` 和 `<FrontEndActions>` 都加载，否则游戏内显示 `LOC_XXX` 代码。

## 2. 数据库结构（官方 LocalizationDatabase_Schema.sql 实证）

```
LocalizedText 表：PRIMARY KEY (Language, Tag)
  Language: en_US / zh_Hans_CN / zh_Hant_HK ...
BaseGameText 视图：= LocalizedText WHERE Language='en_US'（英文专用）
```

## 3. 文本格式铁律（多次验证后的权威结论）

**最稳写法**——直接 INSERT LocalizedText 表，属性格式：

```xml
<GameData>
  <LocalizedText>
    <Row Language="en_US" Tag="LOC_UNIT_X_NAME" Text="Name"/>
    <Row Language="zh_Hans_CN" Tag="LOC_UNIT_X_NAME" Text="中文名"/>
  </LocalizedText>
</GameData>
```

为什么最稳：

- 直接 INSERT 表：**单行 UNIQUE 冲突只跳过该行、文件级永不报错**
- 双加载（InGame+FrontEnd）也安全

**⚠️ 避免以下写法（都会踩坑）**：

| 写法 | 问题 |
|------|------|
| `<BaseGameText>` / `<EnglishText>` | 是视图（INSTEAD OF INSERT 触发器），一冲突**整个文件 Error parsing** → 游戏内文本全灭 |
| `<Replace>` 元素 | 依赖键已存在；en_US 失败则中文全失效 |
| `<LocalizedText><Row>子元素格式</Row></LocalizedText>` | 属性/子元素混用会 Error parsing（LocalizedText 表下不认 `<Row>` 子元素） |
| 语言代码写 `zh_CN` | 不存在，简体中文 = **`zh_Hans_CN`** |

## 4. 文本键必须与官方查重（血的教训）

`LOC_CITY_NAME_X` 曾撞官方《马其顿与波斯》DLC 的波斯城市名（en_US + zh_Hans_CN 都有）→ 导致整个 mod 文本全部失效。

**做法**：写脚本扫官方 Base + DLC 全部文本键，冲突就改名（`scripts/key_check.py` 已实现）。

## 5. 文明/领袖相关文本键分工

| 键 | 显示位置 | 写法 |
|----|---------|------|
| `Civilizations.Description`（=Players 的 CivilizationDescription） | 加载界面**顶部大标题**（LoadScreen） | **短词**，如 "Japanese Empire"、"Egyptian Empire"。绝不写长文 |
| `LOC_LOADING_INFO_<LeaderType>` | 加载界面文明长背景 | 文明背景的正确去处；lua 用 `Locale.HasTextKey` 判断存在才显示 |
| `CivilizationName` + `CivilizationAbility` 系列 | 选人界面（LeaderPicker） | 文明名与能力描述 |
| `LOC_PEDIA_LEADERS_PAGE_LEADER_<X>_TITLE/_SUBTITLE/_QUOTE/_CHAPTER_*` | 文明百科-领袖页 | 头衔/副标题/金句（与 LeaderQuotes 共用）/速览/详解/传记段落 |
| `LOC_PEDIA_CIVILIZATIONS_PAGE_CIVILIZATION_<X>_CHAPTER_HISTORY_PARA_1..N` | 文明百科-文明页 | 国别史段落 |
| `LOC_GAMESPEED_*` | 速度选择下拉 | 速度 mod 文本（见 docs/07 番外） |

> 百科结构原型：官方 `Base/Assets/Text/en_US/Civilopedia_Leaders_Text.xml` 与 `Civilopedia_Civilizations_Text.xml`（以官方领袖为范例）。

## 6. 文本里的图标 token（[ICON_xxx]）

能力描述里的 `[ICON_xxx]` 必须用**官方真实词表**，写错=界面显示原文（"不是 bug 的 bug"）。

**查词表**：在官方 `Base/Assets/Text/en_US/*.xml` 里 grep 全部 `\[[ICON_...]\]` 去重即可。

已验证的正确写法：

- 产出：`[ICON_Science]` / `[ICON_Production]` / `[ICON_Faith]` / `[ICON_Culture]` / `[ICON_Gold]` / `[ICON_Food]` / `[ICON_Housing]` / `[ICON_Amenities]`
- 伟人：`[ICON_GreatScientist]` / `[ICON_GreatEngineer]` / `[ICON_GreatGeneral]` / `[ICON_GreatMerchant]` / `[ICON_GreatWriter]` / `[ICON_GreatArtist]` / `[ICON_GreatMusician]` / `[ICON_GreatProphet]`（⚠️ 不是 `[ICON_GreatPerson_Scientist]`）
- 加速：`[ICON_TechBoosted]` / `[ICON_CivicBoosted]`（⚠️ 不是 `[ICON_Boost]`）

## 7. 文本加载验证

- 进游戏看：选人界面/游戏内/加载界面三处文本是否正常
- 若显示 LOC 代码 → 99% 是没双加载或格式不对（回到第 3 节）
- 若图标 token 显示原文 → 查词表（第 6 节）
