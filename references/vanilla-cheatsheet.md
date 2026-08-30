# 原版数据速查表（vanilla cheatsheet）

> 由 `scripts/gen_cheatsheet.py` 从本机游戏文件自动生成。
> 数据范围: Base + 全部 DLC 官方 XML；表结构来自官方 Schema SQL。

## 用法（Token 经济铁律）

写 mod 查任何东西，**按顺序**走下面四条路，绝不盲目遍历原版文件：

1. **先查本表**：表名/列名/主键/官方枚举值，本表已覆盖 90% 的查询。
2. **查 ModifierType/RequirementType**：先在 `vanilla-modifiers.md` 里 grep 关键词（如 `ADJUST_YIELD`、`UNIT_`），确认官方有现成类型再写。
3. **仍不够再精准定位官方文件**（一步 grep，几秒）:
   - 找某张表的数据实例: `grep -rl "<表名>" "<游戏目录>/Base/Assets/Gameplay/Data"`
   - 找某个 Type 在哪定义: `grep -rl "<Type名>" "<游戏目录>/Base/Assets"`（DLC 效果再加 `"<游戏目录>/DLC"`）
4. **找到文件后只读相关行**: `grep -n -A3 "<Type名>" "<文件>"`，**绝不通读整文件**。

**禁止**: 对整个游戏目录递归 grep / 通读几千行的大 XML / 凭记忆猜表名列名（猜错 = Failed Validation）。

## 一、常用表速查（36 张）


### 核心注册

**CivilizationTraits** — 把 Trait 绑到文明

- 主键: `CivilizationType, TraitType`
- 列(2): `CivilizationType` `TraitType`

**LeaderTraits** — 把 Trait 绑到领袖

- 主键: `LeaderType, TraitType`
- 列(2): `LeaderType` `TraitType`

**Tags** — Tag 本身的注册

- 主键: `Tag`
- 列(2): `Tag` `Vocabulary`

**Traits** — Trait 注册（文明/领袖能力的载体）

- 主键: `TraitType`
- 列(4): `Description` `InternalOnly` `Name` `TraitType`

**TypeTags** — 给 Type 打 Tag，供其他表用 Tag 引用一批实体

- 主键: `Type, Tag`
- 列(2): `Tag` `Type`

**Types** — 所有 Type 的注册表，任何实体先在此声明（Kind=KIND_*）

- 主键: `Type`
- 列(3): `Hash` `Kind` `Type`


### Modifier链

**DynamicModifiers** — ModifierType 注册表（Kind=KIND_MODIFIER，效果在这里查）

- 主键: `ModifierType`
- 列(3): `CollectionType` `EffectType` `ModifierType`

**ModifierArguments** — modifier 参数（Name/Value 二元组，如 Amount/YieldType）

- 主键: `ModifierId, Name`
- 列(6): `Extra` `ModifierId` `Name` `SecondExtra` `Type` `Value`

**Modifiers** — modifier 实例定义（ModifierType + RunOnce/Forever）

- 主键: `ModifierId`
- 列(10): `ModifierId` `ModifierType` `NewOnly` `OwnerRequirementSetId` `OwnerStackLimit` `Permanent` `Repeatable` `RunOnce` `SubjectRequirementSetId` `SubjectStackLimit`

**RequirementArguments** — requirement 参数

- 主键: `RequirementId, Name`
- 列(6): `Extra` `Name` `RequirementId` `SecondExtra` `Type` `Value`

**RequirementSetRequirements** — 把 requirement 挂进条件组

- 主键: `RequirementSetId, RequirementId`
- 列(2): `RequirementId` `RequirementSetId`

**RequirementSets** — 条件组（AND/OR）

- 主键: `RequirementSetId`
- 列(2): `RequirementSetId` `RequirementSetType`

**Requirements** — requirement 实例（RequirementType + 反转/持久等参数）

- 主键: `RequirementId`
- 列(9): `Impact` `Inverse` `Likeliness` `Persistent` `ProgressWeight` `RequirementId` `RequirementType` `Reverse` `Triggered`

**TraitModifiers** — 玩家全局效果：Trait + ModifierType + 固定/随机

- 主键: `TraitType, ModifierId`
- 列(2): `ModifierId` `TraitType`


### 文明/领袖

**CivilizationLeaders** — 文明↔领袖 关联（一文明多领袖在此加行）

- 主键: `LeaderType, CivilizationType`
- 列(3): `CapitalName` `CivilizationType` `LeaderType`

**Civilizations** — 文明主表（名称/描述/颜色/音乐 Xref 等）

- 主键: `CivilizationType`
- 列(7): `Adjective` `CivilizationType` `Description` `Ethnicity` `Name` `RandomCityNameDepth` `StartingCivilizationLevelType`

**DiplomacyInfo** — 外交界面背景（BackgroundImage）

- 主键: `Type`
- 列(2): `BackgroundImage` `Type`

**Leaders** — 领袖主表（性别/继承 3D 名等）

- 主键: `LeaderType`
- 列(8): `InheritFrom` `IsBarbarianLeader` `LeaderType` `Name` `OperationList` `SameSexPercentage` `SceneLayers` `Sex`

**LoadingInfo** — 载入界面（ForegroundImage 立绘 / BackgroundImage 背景）

- 主键: `LeaderType`
- 列(8): `BackgroundImage` `DawnOfManEraId` `DawnOfManLeaderId` `EraText` `ForegroundImage` `LeaderText` `LeaderType` `PlayDawnOfManAudio`


### 单位

**UnitUpgrades** — 升级链

- 主键: `Unit`
- 列(2): `Unit` `UpgradeUnit`

**Units** — 单位主表（属性/成本/维护/时代等）

- 主键: `UnitType`
- 列(67): `AdvisorType` `AirSlots` `AllowBarbarians` `AntiAirCombat` `BaseMoves` `BaseSightRange` `Bombard` `BuildCharges` `CanCapture` `CanEarnExperience` `CanRetreatWhenCaptured` `CanTargetAir` `CanTrain` `Combat` `Cost` `CostProgressionModel` `CostProgressionParam1` `Description` `DisasterCharges` `Domain` `EnabledByReligion` `EvangelizeBelief` `ExtractsArtifacts` `Flavor` `FormationClass` `FoundCity` `FoundReligion` `IgnoreMoves` `ImmediatelyName` `InitialLevel` `LaunchInquisition` `LeaderType` `Maintenance` `MakeTradeRoute` `MandatoryObsoleteCivic` `MandatoryObsoleteTech` `MustPurchase` `Name` `NumRandomChoices` `ObsoleteCivic` `ObsoleteTech` `ParkCharges` `PopulationCost` `PrereqCivic` `PrereqDistrict` `PrereqPopulation` `PrereqTech` `PromotionClass` `PseudoYieldType` `PurchaseYield` `Range` `RangedCombat` `ReligionEvictPercent` `ReligiousHealCharges` `ReligiousStrength` `RequiresInquisition` `SpreadCharges` `Spy` `Stackable` `StrategicResource` `TeamVisibility` `TrackReligion` `TraitType` `UnitType` `UseMaxMeleeTrainedStrength` `WMDCapable` `ZoneOfControl`


### 城市/区域

**BuildingModifiers** — 建筑级挂载表（配 SINGLE_CITY 类 modifier）

- 主键: `BuildingType, ModifierId`
- 列(2): `BuildingType` `ModifierId`

**Buildings** — 建筑主表（所在区域/成本/产出）

- 主键: `BuildingType`
- 列(46): `AdjacentCapital` `AdjacentDistrict` `AdjacentImprovement` `AdjacentResource` `AdjacentToMountain` `AdvisorType` `AllowsHolyCity` `BuildingType` `Capital` `CitizenSlots` `CityAdjacentTerrain` `Coast` `Cost` `DefenseModifier` `Description` `EnabledByReligion` `Entertainment` `GovernmentTierRequirement` `GrantFortification` `Housing` `InternalOnly` `IsWonder` `Maintenance` `MaxPlayerInstances` `MaxWorldInstances` `MustBeAdjacentLand` `MustBeLake` `MustNotBeLake` `MustPurchase` `Name` `ObsoleteEra` `OuterDefenseHitPoints` `OuterDefenseStrength` `PrereqCivic` `PrereqDistrict` `PrereqTech` `PurchaseYield` `Quote` `QuoteAudio` `RegionalRange` `RequiresAdjacentRiver` `RequiresPlacement` `RequiresReligion` `RequiresRiver` `TraitType` `UnlocksGovernmentPolicy`

**DistrictModifiers** — 区域级挂载表（配 SINGLE_CITY 类 modifier）

- 主键: `DistrictType, ModifierId`
- 列(2): `DistrictType` `ModifierId`

**Districts** — 区域主表（成本/相邻/可用性）

- 主键: `DistrictType`
- 列(40): `AdjacentToLand` `AdvisorType` `AirSlots` `AllowsHolyCity` `Appeal` `Aqueduct` `CanAttack` `CaptureRemovesBuildings` `CaptureRemovesCityDefenses` `CaptureRemovesDistrict` `CitizenSlots` `CityCenter` `CityStrengthModifier` `Coast` `Cost` `CostProgressionModel` `CostProgressionParam1` `Description` `DistrictType` `Entertainment` `FreeEmbark` `HitPoints` `Housing` `InternalOnly` `Maintenance` `MaxPerPlayer` `MilitaryDomain` `Name` `NoAdjacentCity` `OnePerCity` `PlunderAmount` `PlunderType` `PrereqCivic` `PrereqTech` `RequiresPlacement` `RequiresPopulation` `TradeEmbark` `TraitType` `TravelTime` `ZOC`

**Improvements** — 改良设施主表

- 主键: `ImprovementType`
- 列(49): `AdjacentSeaResource` `AdjacentToLand` `AirSlots` `Appeal` `BarbarianCamp` `BuildInLine` `BuildOnFrontier` `Buildable` `CanBuildOutsideTerritory` `Capturable` `Coast` `DefenseModifier` `Description` `DispersalGold` `Domain` `EnforceTerrain` `Goody` `GoodyNotify` `GoodyRange` `GrantFortification` `Housing` `Icon` `ImprovementOnRemove` `ImprovementType` `MinimumAppeal` `MovementChange` `Name` `NoAdjacentSpecialtyDistrict` `OnePerCity` `OnlyOpenBorders` `PlunderAmount` `PlunderType` `PrereqCivic` `PrereqTech` `ReligiousUnitHealRate` `Removable` `RemoveOnEntry` `RequiresAdjacentBonusOrLuxury` `RequiresAdjacentLuxury` `RequiresRiver` `SameAdjacentValid` `TilesPerGoody` `TilesRequired` `TraitType` `ValidAdjacentTerrainAmount` `WeaponSlots` `Workable` `YieldFromAppeal` `YieldFromAppealPercent`


### 科技/市政

**Boosts** — 尤里卡/鼓舞（TechType 或 CivicType + Boost）

- 主键: `BoostID`
- 列(21): `Boost` `BoostClass` `BoostID` `BoostingCivicType` `BoostingTechType` `BuildingType` `CivicType` `DistrictType` `GovernmentSlotType` `GovernmentTierType` `ImprovementType` `NumItems` `RequirementSetId` `RequiresResource` `ResourceType` `TechnologyType` `TriggerDescription` `TriggerId` `TriggerLongDescription` `Unit1Type` `Unit2Type`

**Civics** — 市政主表

- 主键: `CivicType`
- 列(11): `AdvisorType` `BarbarianFree` `CivicType` `Cost` `Description` `EmbarkAll` `EmbarkUnitType` `EraType` `Name` `Repeatable` `UITreeRow`

**Eras** — 时代

- 主键: `EraType`
- 列(13): `ChronologyIndex` `Description` `EmbarkedUnitStrength` `EraCivicBackgroundTexture` `EraCivicBackgroundTextureOffsetX` `EraTechBackgroundTexture` `EraTechBackgroundTextureOffsetX` `EraType` `GreatPersonBaseCost` `Name` `TechTreeLayoutMethod` `WarmongerLevelDescription` `WarmongerPoints`

**GameSpeeds** — 游戏速度（最终版只剩 CostMultiplier 等乘数）

- 主键: `GameSpeedType`
- 列(7): `CivicUnlockMaxCost` `CivicUnlockMinCost` `CivicUnlockPerTurnDrop` `CostMultiplier` `Description` `GameSpeedType` `Name`

**Technologies** — 科技主表（成本/时代/前置）

- 主键: `TechnologyType`
- 列(12): `AdvisorType` `BarbarianFree` `Cost` `Critical` `Description` `EmbarkAll` `EmbarkUnitType` `EraType` `Name` `Repeatable` `TechnologyType` `UITreeRow`


### 总督

**GovernorPromotionSets** — 晋升树分支

- 主键: `GovernorType, GovernorPromotion`
- 列(2): `GovernorPromotion` `GovernorType`

**GovernorPromotions** — 总督晋升（只支持城市级 SINGLE_CITY 效果）

- 主键: `GovernorPromotionType`
- 列(6): `BaseAbility` `Column` `Description` `GovernorPromotionType` `Level` `Name`

**Governors** — 总督主表（PortraitImage 填纹理名含 _256）

- 主键: `GovernorType`
- 列(12): `AssignCityState` `Description` `GovernorType` `IdentityPressure` `Image` `Name` `PortraitImage` `PortraitImageSelected` `ShortTitle` `Title` `TraitType` `TransitionStrength`


### 其他

**Beliefs** — 信条

- 主键: `BeliefType`
- 列(4): `BeliefClassType` `BeliefType` `Description` `Name`

**GreatPersonClasses** — 伟人类别

- 主键: `GreatPersonClassType`
- 列(10): `ActionIcon` `AvailableInTimeline` `DistrictType` `GenerateDuplicateIndividuals` `GreatPersonClassType` `IconString` `MaxPlayerInstances` `Name` `PseudoYieldType` `UnitType`


> 注: 以下清单中的表在本机安装的 schema 中未找到，已跳过: Players, PlayerColors, UnitStats, IconDefinitions, IconTextureAtlases, IconAliases, Colors


## 二、全部表索引（共 420 张）

常用表之外的表名如下（结构用第 4 条策略现场查）:

`Adjacency_YieldChanges` `Adjacent_AppealYieldChanges` `AgendaPreferredLeaders` `AgendaTags` `AgendaTraits` `Agendas` `AiBuildSpecializations` `AiEvents`
`AiFavoredItems` `AiListTypes` `AiLists` `AiOperationDefs` `AiOperationLimits` `AiOperationLists` `AiOperationTeams` `AiOperationTypes`
`AiScoutUses` `AiTeams` `AllianceEffects` `Alliances` `AllowedMoves` `AllowedOperations` `AppealHousingChanges` `BarbarianAttackForces`
`BarbarianTribeForces` `BarbarianTribeNames` `BarbarianTribe_ExtraUnits` `BarbarianTribe_MapConditionSets` `BarbarianTribe_MapConditions` `BarbarianTribe_UnitConditions` `BarbarianTribes` `BehaviorTreeNodes`
`BehaviorTrees` `BeliefClasses` `BeliefModifiers` `BonusMinorStartingUnits` `BoostHandlers` `BoostNames` `BuildingConditions` `BuildingPrereqs`
`BuildingReplaces` `Building_BuildChargeProductions` `Building_CitizenYieldChanges` `Building_GreatPersonPoints` `Building_GreatWorks` `Building_RequiredFeatures` `Building_ResourceCosts` `Building_TourismBombs_XP2`
`Building_ValidFeatures` `Building_ValidTerrains` `Building_YieldChanges` `Building_YieldChangesBonusWithPower` `Building_YieldDistrictCopies` `Building_YieldsPerEra` `Buildings_XP2` `Calendars`
`CityEvents` `CityNames` `CivicModifiers` `CivicPrereqs` `CivicQuotes` `CivicRandomCosts` `Civics_XP2` `CivilizationAudioTags`
`CivilizationCitizenNames` `CivilizationInfo` `CivilizationLevels` `CivilopediaPageChapterHeaders` `CivilopediaPageChapterParagraphs` `CivilopediaPageExcludes` `CivilopediaPageGroupExcludes` `CivilopediaPageGroupQueries`
`CivilopediaPageGroups` `CivilopediaPageLayoutChapters` `CivilopediaPageLayouts` `CivilopediaPageQueries` `CivilopediaPageSearchTermQueries` `CivilopediaPageSearchTerms` `CivilopediaPages` `CivilopediaSectionExcludes`
`CivilopediaSections` `CivilopediaTranslateCharacters` `CoastalLowlands` `CommemorationModifiers` `CommemorationTypes` `ComplimentModifiers` `CongressAiChanges` `Continents`
`CorporationNames` `DataTypes` `DealItems` `Defeats` `DeforestationEffects` `DeforestationLevels` `Difficulties` `DiplomaticActions`
`DiplomaticActions_XP1` `DiplomaticActions_XP2` `DiplomaticStartStates` `DiplomaticStateActions` `DiplomaticStateTransitions` `DiplomaticStates` `DiplomaticTriggeredTransitions` `DiplomaticTriggers`
`DiplomaticTriggers_RequiredStates` `DiplomaticVisibilitySources` `DiplomaticVisibilitySources_XP1` `Discussions` `DistrictReplaces` `District_Adjacencies` `District_BuildChargeProductions` `District_CitizenGreatPersonPoints`
`District_CitizenYieldChanges` `District_GreatPersonPoints` `District_RequiredFeatures` `District_TradeRouteYields` `District_ValidTerrains` `Districts_XP2` `DuplicateCivilizations` `DuplicateLeaders`
`Emergencies_XP2` `EmergencyAlliances` `EmergencyBuffs` `EmergencyGoalTexts` `EmergencyRewards` `EmergencyScoreSources` `EmergencyTexts` `Eras_XP1`
`Eras_XP2` `EventPopupData` `ExcludedAdjacencies` `ExcludedDistricts` `ExcludedGreatPersonClasses` `ExclusiveAgendas` `FavoredReligions` `Feature_AdjacentFeatures`
`Feature_AdjacentTerrains` `Feature_AdjacentYields` `Feature_Floodplains` `Feature_NotAdjacentTerrains` `Feature_NotNearFeatures` `Feature_Removes` `Feature_UnitMovements` `Feature_ValidTerrains`
`Feature_YieldChanges` `Features` `Features_XP2` `Flavors` `GameCapabilities` `GameCapabilityDependencies` `GameEffectArguments` `GameEffects`
`GameModifiers` `GameSpeed_Durations` `GameSpeed_Scalings` `GameSpeed_Turns` `GlobalParameters` `GoodyHutSubTypes` `GoodyHutSubTypes_XP2` `GoodyHuts`
`Gossips` `GovernmentBonusNames` `GovernmentModifiers` `GovernmentSlots` `GovernmentTiers` `Government_SlotCounts` `Governments` `Governments_XP2`
`GovernorModifiers` `GovernorPromotionConditions` `GovernorPromotionModifiers` `GovernorPromotionPrereqs` `GovernorReplaces` `GovernorsCannotAssign` `Governors_XP2` `GreatPersonIndividualActionModifiers`
`GreatPersonIndividualBirthModifiers` `GreatPersonIndividualIconModifiers` `GreatPersonIndividuals` `GreatWorkModifiers` `GreatWorkObjectTypes` `GreatWorkSlotTypes` `GreatWork_ValidSubTypes` `GreatWork_YieldChanges`
`GreatWorks` `GreatWorks_ImprovementType` `GreatWorks_MODE` `Happinesses` `Happinesses_XP1` `HeroClassProgressions` `HeroClassUnitCommands` `HeroClasses`
`HistoricRankings` `HistoricalAgendas` `ImprovementModifiers` `Improvement_Adjacencies` `Improvement_BonusYieldChanges` `Improvement_InvalidAdjacentFeatures` `Improvement_Tourism` `Improvement_ValidAdjacentResources`
`Improvement_ValidAdjacentTerrains` `Improvement_ValidBuildUnits` `Improvement_ValidFeatures` `Improvement_ValidResources` `Improvement_ValidTerrains` `Improvement_YieldChanges` `Improvement_YieldsOutsideTerritories` `Improvements_MODE`
`Improvements_XP2` `InterfaceModes` `Kinds` `LeaderInfo` `LeaderQuotes` `Leaders_XP2` `LoyaltyLevels` `MajorStartingUnits`
`MapRainfalls` `MapResourceDistributions` `MapSeaLevels` `MapStartPositions` `MapTemperatures` `MapWorldAges` `Map_GreatPersonClasses` `Maps`
`Maps_XP2` `MinorCivBonuses` `ModifierStrings` `MomentDataTypes` `MomentIllustrationTypes` `MomentIllustrations` `Moments` `Months`
`MutuallyExclusiveBuildings` `MutuallyExclusiveDistricts` `NamedDesertCivilizations` `NamedDeserts` `NamedLakeCivilizations` `NamedLakes` `NamedMountainCivilizations` `NamedMountains`
`NamedOceanCivilizations` `NamedOceans` `NamedRiverCivilizations` `NamedRivers` `NamedSeaCivilizations` `NamedSeas` `NamedVolcanoCivilizations` `NamedVolcanoes`
`NavigationProperties` `NodeDataDefinitions` `NodeDefinitions` `Notifications` `ObsoletePolicies` `OpTeamRequirements` `PlotEvalConditions` `Policies`
`Policies_XP1` `PolicyModifiers` `Policy_GovernmentExclusives_XP2` `PrevailingWinds` `ProjectCompletionModifiers` `ProjectPrereqs` `Project_BuildingCosts` `Project_GreatPersonPoints`
`Project_ResourceCosts` `Project_YieldConversions` `Projects` `Projects_MODE` `Projects_XP1` `Projects_XP2` `ProposalBlockers` `ProposalTypes`
`PseudoYields` `Quests` `RandomAgendaCivicTags` `RandomAgendaEraTags` `RandomAgendas` `RandomAgendasForCivic` `RandomAgendasInEra` `RandomAgendas_XP2`
`RandomEvent_DamagedUnits` `RandomEvent_Damages` `RandomEvent_Features` `RandomEvent_Frequencies` `RandomEvent_Improvement_Placements` `RandomEvent_Notifications` `RandomEvent_PillagedBuildings` `RandomEvent_PillagedDistricts`
`RandomEvent_PillagedImprovements` `RandomEvent_Presentation` `RandomEvent_Terrains` `RandomEvent_Yields` `RandomEvents` `RealismSettings` `Religions` `RequirementStrings`
`ResolutionEffects` `Resolutions` `ResourceCorporations` `ResourceIndustries` `Resource_Conditions` `Resource_Consumption` `Resource_Distribution` `Resource_Harvests`
`Resource_SeaLuxuries` `Resource_SeaStrategics` `Resource_TradeRouteYields` `Resource_ValidFeatures` `Resource_ValidTerrains` `Resource_YieldChanges` `Resources` `Route_ResourceCosts`
`Route_ValidBuildUnits` `Routes` `Routes_XP2` `SavingTypes` `ScenarioSpecificCommand` `ScoringCategories` `ScoringLineItems` `Seasons`
`SecretSocieties` `SettlementPreferences` `ShapeDefinitions` `StartBiasFeatures` `StartBiasResources` `StartBiasRivers` `StartBiasTerrains` `StartEras`
`StartEras_XP2` `StartingBoostedCivics` `StartingBoostedTechnologies` `StartingBuildings` `StartingCivics` `StartingGovernments` `Strategies` `StrategyConditions`
`Strategy_Priorities` `Strategy_YieldPriorities` `TargetTypes` `Technologies_XP2` `TechnologyModifiers` `TechnologyPrereqs` `TechnologyQuotes` `TechnologyRandomCosts`
`TerrainClass_Terrains` `TerrainClasses` `Terrain_YieldChanges` `Terrains` `TreeData` `TriggeredBehaviorTrees` `TurnPhases` `TurnSegments`
`TurnTimers` `TypeProperties` `UnitAbilities` `UnitAbilityModifiers` `UnitAiInfos` `UnitAiTypes` `UnitCaptures` `UnitCommands`
`UnitFormationClasses` `UnitNames` `UnitOperations` `UnitOperations_XP2` `UnitPromotionClasses` `UnitPromotionModifiers` `UnitPromotionPrereqs` `UnitPromotions`
`UnitReplaces` `UnitRetreats_XP1` `Unit_BuildingPrereqs` `Unit_RebellionTags` `Unit_RockbandResults_XP2` `Units_MODE` `Units_Presentation` `Units_XP2`
`Victories` `Visibilities` `Visibilities_XP2` `Vocabularies` `VotingBlockers` `WMDs` `Wars` `Yields`

## 三、官方枚举值

### KIND（Type 的种类，Types 表必填）

共 94 个官方值:

`KIND_ABILITY` `KIND_BARBARIAN_TRIBE` `KIND_BARBARIAN_TRIBE_TYPE` `KIND_BELIEF` `KIND_BUILDING` `KIND_CAPABILITY` `KIND_CIVIC` `KIND_CIVILIZATION` `KIND_COASTAL_LOWLAND` `KIND_COLLECTION` `KIND_CONTINENT` `KIND_DEAL_ITEM` `KIND_DEFEAT` `KIND_DIFFICULTY` `KIND_DIPLOMACY_ALLIANCE` `KIND_DIPLOMACY_EMERGENCY` `KIND_DIPLOMATIC_ACTION` `KIND_DIPLOMATIC_STATE` `KIND_DISCUSSION` `KIND_DISTRICT` `KIND_EFFECT` `KIND_ERA` `KIND_FEATURE` `KIND_FORMATION_CLASS` `KIND_GAMEMODE` `KIND_GAMESPEED` `KIND_GAMESPEED_SCALING` `KIND_GOODY_HUT` `KIND_GOSSIP` `KIND_GOVERNMENT` `KIND_GOVERNOR` `KIND_GOVERNOR_PROMOTION` `KIND_GREATWORK` `KIND_GREAT_PERSON_CLASS` `KIND_GREAT_PERSON_INDIVIDUAL` `KIND_HAPPINESS` `KIND_HEROCLASS` `KIND_IMPROVEMENT` `KIND_LEADER` `KIND_LOYALTY_LEVEL` `KIND_MAPSIZE` `KIND_MINORCIVBONUS` `KIND_MODIFIER` `KIND_MOMENT` `KIND_MOMENT_DATA` `KIND_MOMENT_ILLUSTRATION` `KIND_MOMENT_OUTCOME` `KIND_NAMED_DESERT` `KIND_NAMED_LAKE` `KIND_NAMED_MOUNTAIN` `KIND_NAMED_OCEAN` `KIND_NAMED_RIVER` `KIND_NAMED_SEA` `KIND_NAMED_VOLCANO` `KIND_NOTIFICATION` `KIND_POLICY` `KIND_PROJECT` `KIND_PROMOTION` `KIND_PROMOTION_CLASS` `KIND_PROPOSAL_BLOCKER` `KIND_PROPOSAL_TYPE` `KIND_PSEUDOYIELD` `KIND_QUEST` `KIND_RANDOM_EVENT` `KIND_REALISM_SETTING` `KIND_RELIGION` `KIND_REQUIREMENT` `KIND_REQUIREMENTSET` `KIND_RESOLUTION` `KIND_RESOURCE` `KIND_ROCKBAND_RESULT` `KIND_ROUTE` `KIND_SCORING_CATEGORY` `KIND_SCORING_LINE_ITEM` `KIND_SECRETSOCIETY` `KIND_SLOT` `KIND_TECH` `KIND_TERRAIN` `KIND_TERRAIN_CLASS` `KIND_TRAIT` `KIND_TRIBE_MAP_CONDITION_SET` `KIND_TURNMODE` `KIND_TURNPHASE` `KIND_TURNSEGMENT` `KIND_TURNTIMER` `KIND_UNIT` `KIND_UNITCOMMAND` `KIND_UNITOPERATION` `KIND_VICTORY` `KIND_VICTORY_STRATEGY` `KIND_VOTING_BLOCKER` `KIND_WAR` `KIND_WMD` `KIND_YIELD`

### YIELD（产出类型）

共 6 个官方值:

`YIELD_CULTURE` `YIELD_FAITH` `YIELD_FOOD` `YIELD_GOLD` `YIELD_PRODUCTION` `YIELD_SCIENCE`

### ERA（时代）

共 12 个官方值:

`ERA_ANCIENT` `ERA_ATOMIC` `ERA_CLASSICAL` `ERA_EARLY` `ERA_FUTURE` `ERA_INDUSTRIAL` `ERA_INFORMATION` `ERA_LATE` `ERA_MEDIEVAL` `ERA_MIDDLE` `ERA_MODERN` `ERA_RENAISSANCE`

### DOMAIN（移动域：陆地/海洋/空中，Units 表列名是 Domain）

共 3 个官方值:

`DOMAIN_AIR` `DOMAIN_LAND` `DOMAIN_SEA`

### PSEUDOYIELD（AI 价值权重，只用官方已有值）

共 54 个官方值:

`PSEUDOYIELD_CITY_BASE` `PSEUDOYIELD_CITY_DEFENDING_UNITS` `PSEUDOYIELD_CITY_DEFENSES` `PSEUDOYIELD_CITY_ORIGINAL_CAPITAL` `PSEUDOYIELD_CITY_POPULATION` `PSEUDOYIELD_CIVIC` `PSEUDOYIELD_CLEAR_BANDIT_CAMPS` `PSEUDOYIELD_DIPLOMATIC_BONUS` `PSEUDOYIELD_DIPLOMATIC_FAVOR` `PSEUDOYIELD_DIPLOMATIC_GRIEVANCE` `PSEUDOYIELD_DIPLOMATIC_VICTORY_POINT` `PSEUDOYIELD_DISTRICT` `PSEUDOYIELD_ENVIRONMENT` `PSEUDOYIELD_GOLDENAGE_POINT` `PSEUDOYIELD_GOVERNOR` `PSEUDOYIELD_GPP_ADMIRAL` `PSEUDOYIELD_GPP_ARTIST` `PSEUDOYIELD_GPP_ENGINEER` `PSEUDOYIELD_GPP_GENERAL` `PSEUDOYIELD_GPP_MERCHANT` `PSEUDOYIELD_GPP_MUSICIAN` `PSEUDOYIELD_GPP_PROPHET` `PSEUDOYIELD_GPP_SCIENTIST` `PSEUDOYIELD_GPP_WRITER` `PSEUDOYIELD_GREATWORK_ARTIFACT` `PSEUDOYIELD_GREATWORK_LANDSCAPE` `PSEUDOYIELD_GREATWORK_MUSIC` `PSEUDOYIELD_GREATWORK_PORTRAIT` `PSEUDOYIELD_GREATWORK_PRODUCT` `PSEUDOYIELD_GREATWORK_RELIC` `PSEUDOYIELD_GREATWORK_RELIGIOUS` `PSEUDOYIELD_GREATWORK_SCULPTURE` `PSEUDOYIELD_GREATWORK_WRITING` `PSEUDOYIELD_HAPPINESS` `PSEUDOYIELD_IMPROVEMENT` `PSEUDOYIELD_INFLUENCE` `PSEUDOYIELD_NUCLEAR_WEAPON` `PSEUDOYIELD_RELIGIOUS_CONVERT_EMPIRE` `PSEUDOYIELD_RESOURCE_LUXURY` `PSEUDOYIELD_SPACE_RACE` `PSEUDOYIELD_STANDING_ARMY_NUMBER` `PSEUDOYIELD_STANDING_ARMY_VALUE` `PSEUDOYIELD_TECHNOLOGY` `PSEUDOYIELD_TOURISM` `PSEUDOYIELD_UNIT_AIR_COMBAT` `PSEUDOYIELD_UNIT_ARCHAEOLOGIST` `PSEUDOYIELD_UNIT_COMBAT` `PSEUDOYIELD_UNIT_EXPLORER` `PSEUDOYIELD_UNIT_NAVAL_COMBAT` `PSEUDOYIELD_UNIT_RELIGIOUS` `PSEUDOYIELD_UNIT_SETTLER` `PSEUDOYIELD_UNIT_SPY` `PSEUDOYIELD_UNIT_TRADE` `PSEUDOYIELD_WONDER`


## 四、无法收录的枚举（别在数据文件里找）

- `UNITCOMBAT_*`（单位兵种分类）、`GREATPERSONCLASS_*`（伟人类别）：官方 XML/SQL 数据文件中**均不出现**（仅存在于游戏内部代码），无法自动收录。需要时查社区权威（Sukritact wiki）或官方单位数据的实际用法。
- Units 表的移动域列名是 **`Domain`**（值如 `DOMAIN_LAND`），不是 DomainType。

---
*生成时间见 git log；游戏版本变动后可用 gen_cheatsheet.py 重新生成。*
