# ⑤ LUA 脚本（游戏内逻辑）

## 1. 环境

- 文明6 的 LUA 是 **Lua 5.1**：**不支持 `goto`**
- 脚本通过 modinfo `<AddGameplayScripts>`（InGameActions）注册
- 运行时错误写 `Lua.log`；每回合脚本报错会刷屏

## 2. 实战验证过的 API 铁律

| API | 用途 |
|-----|------|
| `GameEvents.OnGameTurnStarted.Add(fn)` | 每回合开始（回调参数=回合数） |
| `PlayerManager.GetAliveIDs()` | 存活玩家 ID 列表 |
| `PlayerConfigurations[pid]:GetCivilizationTypeName()` / `GetLeaderTypeName()` | **判断文明/领袖（唯一正确方式）** |
| `Players[pid]:GetUnits():Members()` | 玩家单位遍历（返回 **i, unit 双变量**） |
| `Map.GetUnitsAt(plot):Units()` | 地块上单位遍历（单变量） |
| `Map.GetPlotDistance(idx1, idx2)` | 两格距离 |
| `unit:GetAbility():ChangeAbilityCount(name, n)` | 动态增减单位能力 |
| `pPlayer:GetCities()` / `city:GetDistricts()` | 城市/区域遍历 |

## 3. 致命教训（两个"不存在的方法"）

- ❌ `pPlayer:IsMajor()` —— 不存在 → 每回合 runtime error
- ❌ `pPlayer:GetCivilizationType()` —— 不存在 → 每回合 runtime error
- ✅ 判断文明/领袖**一律**用 `PlayerConfigurations`

## 4. 标准骨架（每回合回调）

```lua
function OnTurnStart(iTurn)
    local pids = PlayerManager.GetAliveIDs()
    for _, pid in ipairs(pids) do
        local civ = PlayerConfigurations[pid]:GetCivilizationTypeName()
        if civ == "CIVILIZATION_X" then
            local pPlayer = Players[pid]
            -- 你的逻辑
        end
    end
end
GameEvents.OnGameTurnStarted.Add(OnTurnStart)
```

## 5. 设计原则

> **能用数据 modifier 实现的效果绝不写 LUA（本项目最终结论）**

- 光环/范围加成 → requirement 支持就用数据；不支持则简化设计
- 回血/战斗力/射程/产出 → 全有现成 modifier（见 docs/03）
- LUA 只用于"动态跟随"类（如军团随最新骑兵成长）和复杂事件交互

## 6. 上线前检查

- [ ] 无 `IsMajor` / `GetCivilizationType` / `goto` 残留
- [ ] `Members()` 正确用 `(i, unit)` 双变量
- [ ] 语法检查（可用 luaparser）
- [ ] 新开一局实测（旧存档不重载 mod 数据）
