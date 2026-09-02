# ③ Modifier 系统（核心中的核心）

## 1. Modifier 五层结构

一个 modifier 由以下组成：

```
┌─ ModifierId（唯一标识，自己命名，建议 实体_功能 前缀）
├─ ModifierType（行为+范围）＝ EffectType（做什么）＋ CollectionType（影响谁）
│    例：MODIFIER_PLAYER_ADJUST_PLOT_YIELD
│        = EFFECT_ADJUST_PLOT_YIELD（调整地块产出）
│        + COLLECTION_PLAYER_PLOT_YIELDS（玩家所有地块）
├─ Owner（所有者）：modifier 依附的对象（通过挂载表确定，非显式定义）
├─ Subject（作用对象）：由 CollectionType 决定
└─ ModifierArguments（参数）：由 EffectType 决定有哪些参数（YieldType/Amount/AbilityType...）
```

所有可用的 ModifierType 在 `DynamicModifiers` 表注册（官方 Modifiers.xml 中 `<Row Type="..." Kind="KIND_MODIFIER"/>`）。**任何效果先查速查表 `references/vanilla-modifiers.md`**（官方 1000+ ModifierType 全清单，grep 关键词）——确认官方有现成类型再写；没有现成 ModifierType 就换实现思路，不要硬编新名字。

## 2. 挂载表（Entity-Modifier Tables）——决定"何时生效"

| 挂载表 | 挂到 | 效果范围 |
|--------|------|----------|
| `TraitModifiers` | Trait | 文明/领袖级（玩家全局） |
| `CivilizationTraits`/`LeaderTraits` | 文明/领袖 | 绑定关系 |
| `DistrictModifiers` | 区域 | 该区域存在时 |
| `BuildingModifiers` | 建筑 | 该建筑存在时 |
| `UnitAbilityModifiers` | 单位能力 | 单位拥有能力时 |
| `GovernorPromotionModifiers` | 总督能力 | 总督点出该能力时 |
| `GameModifiers` | 游戏 | 始终 |

**关键区分（CivFanatics Using Modifiers 权威）**：

- **attach（挂载）**决定 modifier "什么时候被考虑"，**不决定作用对象**
- **apply（作用对象）**由 CollectionType + Requirement 决定
- 例：`BuildingModifiers` 把 modifier 挂到建筑 → 建筑造好后才被考虑；而 modifier 的实际作用对象由 CollectionType 决定

## 3. 经典踩坑："训练单位+XP" 之前是全局的

把 `MODIFIER_CITY_TRAINED_UNITS_ADJUST_XP_BONUS` 挂到 **TraitModifiers（文明 trait）** → 对**所有城市**的训练单位生效 = 全局。

**官方兵营的做法**（Buildings.xml 实证）：

```
BuildingModifiers: BUILDING_BARRACKS → BARRACKS_TRAINED_UNIT_XP_MODIFIER
Modifiers: BARRACKS_TRAINED_UNIT_XP_MODIFIER
           = MODIFIER_SINGLE_CITY_GRANT_ABILITY_FOR_TRAINED_UNITS（只影响"该城市训练的单位"）
参数 AbilityType = ABILITY_BARRACKS_TRAINED_UNIT_XP（一个 Inactive 能力）
→ 能力再经 UnitAbilityModifiers → MODIFIER_CITY_TRAINED_UNITS_ADJUST_XP_BONUS(+25%)
```

**正确做法**：`MODIFIER_SINGLE_CITY_GRANT_ABILITY_FOR_TRAINED_UNITS` 挂到 **DistrictModifiers** → 只有该区域所在城市训练的单位受影响。

**方法论**：

1. 想限定"某个区域/建筑"的效果 → 用 DistrictModifiers/BuildingModifiers 挂载 + SINGLE_CITY 类 modifier
2. 挂到 TraitModifiers 的就是玩家全局——除非 modifier 类型本身是 SINGLE_CITY 且有 SubjectRequirementSet 限定
3. **总督 promotion 只支持城市级（SINGLE_CITY）效果**：玩家全局级 modifier 挂总督 promotion 不生效；全局效果改挂文明 trait，用 requirement 限"点了技能"

## 4. 常用 Modifier 速查（实战验证过）

| 效果 | ModifierType | 参数 |
|------|-------------|------|
| 单位战斗力+X | `MODIFIER_PLAYER_UNITS_ADJUST_COMBAT_STRENGTH` | Amount |
| 远程射程+X | `MODIFIER_PLAYER_UNITS_ADJUST_ATTACK_RANGE` | Amount |
| 单位每回合回血 | `MODIFIER_PLAYER_UNITS_ADJUST_HEAL_PER_TURN` | Amount |
| 训练单位+XP% | `MODIFIER_SINGLE_CITY_GRANT_ABILITY_FOR_TRAINED_UNITS` + Inactive 能力 | AbilityType |
| 城市产出+X | `MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE` | YieldType+Amount |
| 每公民产出+X | `MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_PER_POPULATION` | YieldType+Amount |
| 免费电力 | `MODIFIER_SINGLE_CITY_ADJUST_FREE_POWER` | Amount+SourceType=FREE_POWER_SOURCE_MISC |
| 伟人购买折扣% | `MODIFIER_PLAYER_ADJUST_GREAT_PERSON_PATRONAGE_DISCOUNT_PERCENT` | YieldType+Amount |
| 城市忠诚度 | `MODIFIER_SINGLE_CITY_ADJUST_IDENTITY_PER_TURN` | Amount |
| 宗教传播强度 | `MODIFIER_PLAYER_RELIGION_ADJUST_RELIGIOUS_SPREAD_STRENGTH` | Amount |

> 更全的清单：Sukritact Modding Wiki 的 Modifier 库（见 references/resources.md）。

## 5. Requirement 系统（条件判定）

### 结构

```
RequirementSets（需求集合）← RequirementSetRequirements（集合↔需求关联）← Requirements（需求）← RequirementArguments（参数）
```

- `RequirementSetType`：`REQUIREMENTSET_TEST_ALL`（全满足）/ `REQUIREMENTSET_TEST_ANY`（任一满足）
- 挂在 modifier 上：`OwnerRequirementSetId`（判定 Owner）/ `SubjectRequirementSetId`（判定 Subject）
- `Inverse=true` 可反转（如"未建造某建筑时生效"）
- ⚠️ **`REQUIREMENT_PLAYER_IS_AI` 语义是"非人类"**——蛮族和城邦也满足。只给大文明 AI 上增益必须组合 requirement set：`REQUIREMENT_PLAYER_IS_AI` + `REQUIREMENT_PLAYER_IS_BARBARIAN`（Inverse=true），否则蛮族会比大文明更享受你的"AI 加成"。

### Requirement 分类（Sukritact Wiki 200+ 种）

| 类别 | 代表 | 参数 |
|------|------|------|
| CITY | REQUIREMENT_CITY_HAS_BUILDING / HAS_DISTRICT / HAS_X_POPULATION / FOLLOWS_RELIGION / IS_POWERED | BuildingType/DistrictType/Amount |
| PLAYER | HAS_TECHNOLOGY / HAS_CIVIC / IS_SUZERAIN / HAS_GOLDEN_AGE | TechnologyType/CivicType |
| PLOT | TERRAIN_TYPE_MATCHES / FEATURE_TYPE_MATCHES / ADJACENT_TO_RIVER / IS_HILLS | TerrainType/FeatureType |
| UNIT | TYPE_MATCHES / DOMAIN_MATCHES / TAG_MATCHES / HAS_PROMOTION / IN_OWNER_TERRITORY | UnitType/Domain/Tag |
| COMBAT | COMBAT_TYPE_MATCHES / ATTACKER_IS_PLAYER / RESULTS_UNIT_DIED | - |
| GAME | ERA_IS / ERA_ATLEAST / TURN_ATLEAST / VICTORY_ENABLED | EraType/Amount |
| COLLECTION | COLLECTION_ALL_MET / ANY_MET / COUNT_ATLEAST | - |
| 通用 | ALWAYS_MET / NEVER_MET / RANDOM_VALUE_LESS_THAN | - |

### 实战验证过的例子

- `REQUIREMENT_CITY_HAS_DISTRICT` + `DistrictType` → 城市有某区域

### 精确授予单位 ability（只给指定单位，不污染整个 class）

❌ 勿把 ability 挂到 `TypeTags` 的 `CLASS_X` 上——会污染**所有**同 class 单位。

✅ 正确做法：`MODIFIER_PLAYER_UNITS_GRANT_ABILITY` + `SubjectRequirementSetId`（RequirementSet → `REQUIREMENT_UNIT_TYPE_MATCHES`，参数 UnitType 限定具体单位类型）：

```xml
<Row Type="REQSET_ONLY_UNIT_X" RequirementSetType="REQUIREMENTSET_TEST_ALL"/>
<Row RequirementSetId="REQSET_ONLY_UNIT_X" RequirementId="REQ_UNIT_TYPE_X"/>
<Row Type="REQ_UNIT_TYPE_X" RequirementType="REQUIREMENT_UNIT_TYPE_MATCHES" Inverse="false"/>
<Row RequirementId="REQ_UNIT_TYPE_X" Name="UnitType" Value="UNIT_X"/>
<Row ModifierId="MY_GRANT" ModifierType="MODIFIER_PLAYER_UNITS_GRANT_ABILITY"
     SubjectRequirementSetId="REQSET_ONLY_UNIT_X"/>
```

> `REQUIREMENT_UNIT_TYPE_MATCHES` 的存在性可在 `references/vanilla-modifiers.md` 里 grep 验证。
- `REQUIREMENT_UNIT_TAG_MATCHES` + `Tag=CLASS_RELIGIOUS_ALL` → 宗教单位
- `REQUIREMENT_PLAYER_HAS_TECHNOLOGY` + `TechnologyType` → 已解锁科技

## 6. 设计原则

> **能用数据 modifier 实现的效果绝不写 LUA。**

- 光环/范围加成 → requirement 支持就用数据；不支持就简化设计
- 回血/战斗力/射程/产出 → 全有现成 modifier
- LUA 只用于"动态跟随"类（如军团随最新骑兵成长 `ChangeAbilityCount`）和复杂事件交互
