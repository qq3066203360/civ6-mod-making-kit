# ② 数据库与 Type/Trait 绑定

## 1. 核心心法

> **文明6 里一切实体（文明/领袖/单位/区域/建筑/改良/Trait/能力…）都是 "Type"，必须先注册再使用。**

Kind 必须是游戏已有值：`KIND_UNIT` / `KIND_DISTRICT` / `KIND_BUILDING` / `KIND_TRAIT` / `KIND_ABILITY` / `KIND_CIVILIZATION` / `KIND_LEADER` / `KIND_GOVERNOR` / `KIND_GOVERNOR_PROMOTION` / `KIND_GAMESPEED` 等。

## 2. 创建自定义单位/区域的完整链路

以特色单位为例：

```sql
-- ① Types 表注册类型
INSERT INTO Types VALUES ('UNIT_X', 'KIND_UNIT');

-- ② 定义 Trait（特色实体必须有专属 Trait）
INSERT INTO Types VALUES ('TRAIT_CIVILIZATION_UNIT_X', 'KIND_TRAIT');
INSERT INTO Traits VALUES ('TRAIT_CIVILIZATION_UNIT_X', 'LOC_..._NAME', 'LOC_..._DESCRIPTION');

-- ③ Trait 绑定到文明
INSERT INTO CivilizationTraits VALUES ('CIVILIZATION_X', 'TRAIT_CIVILIZATION_UNIT_X');

-- ④ Units 表引用 TraitType
INSERT INTO Units (UnitType, ..., TraitType) VALUES ('UNIT_X', ..., 'TRAIT_CIVILIZATION_UNIT_X');
```

**踩坑验证**：

- 新单位/区域**必须**挂 `TraitType`（否则报外键错误/不生效）；Trait 的 Description 可以不写（Name 必须有）。
- 自定义单位的 `PseudoYieldType` / `AiType` 必须用**游戏已有值**（如 `PSEUDOYIELD_UNIT_COMBAT`）；`UNIT_CIVILIAN` / `UNITAI_HEALER` 等不存在，写错静默/报错。
- `CitizenNames` 用 Female 布尔列（0/1），没有 CitizenType 列。

## 3. Trait 的两种用法

1. **作为实体标记**：单位/区域/建筑的唯一性标识（挂在实体表上）。
2. **作为能力载体**：通过 `TraitModifiers` 表挂 Modifier。

```sql
INSERT INTO TraitModifiers VALUES ('TRAIT_X', 'MODIFIER_X');
```

**重要**：TraitModifiers 里的 modifier 作用于"拥有该 trait 的玩家"（文明级）或"该领袖"（领袖级）。这是"全局效果"的来源——**如果不想全局，要用挂载表限定对象**（见 docs/03）。

## 4. 常见实体创建要点

| 实体 | 关键表 | 注意 |
|------|--------|------|
| 文明 | Types + Civilizations + CivilizationTraits + CivilizationLeaders | `CivilizationLeaders.CapitalName` 文本键必须查重 |
| 多领袖文明（1 文明 N 领袖） | 上述之外：Players / PlayerColors / LoadingInfo / DiplomacyInfo / LeaderQuotes **各 N 套**；PlayerItems 文明特色每个领袖一份 | `CivilizationLeaders` 一文明 N 行；结构参考官方双领袖 DLC（印度/希腊） |
| 领袖 | Types + Leaders + LeaderTraits | 出现于选择界面还需 Players 表（见 docs/01 与 04） |
| 特色单位 | Types + Units + CivilizationTraits | 必挂 TraitType |
| 特色区域 | Types + Districts + CivilizationTraits | 3D 模型需两级 artdef（见 docs/07） |
| 特色建筑 | Types + Buildings + CivilizationTraits | 常配合 BuildingModifiers |
| 能力 | Types(KIND_ABILITY) + UnitAbilities | 分 Active/Inactive；Inactive 能力供 modifier 授予 |
| 专属总督 | Types(KIND_GOVERNOR/PROMOTION) + Governors + GovernorPromotionSets + GovernorPromotions + GovernorPromotionPrereqs + GovernorPromotionModifiers | 通过 CivilizationTraits 挂 `TRAIT_GOVERNOR_X` 实现文明专属 |

## 5. 判断一个 Kind 是否存在

**先查速查表** `references/vanilla-cheatsheet.md` 的 KIND 枚举节（94 个官方值，预生成）；速查表缺失时再精准 grep 官方：

```
grep -rho 'Kind="KIND_[A-Za-z0-9_]*"' "<游戏目录>/Base/Assets/Gameplay/Data" | sort -u
```

先确认 Kind 存在，再写 INSERT，避免外键失败。绝不凭记忆猜 Kind 名。
