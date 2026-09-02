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

### 档位映射：排序方向必须匹配遍历方向（致命 bug 实例）

```lua
-- ❌ 错误（真实案例）：降序表 + ipairs 正向遍历 + 返回"已过档数"
local T = {85, 75, 60, 55, 45, 40, 30}   -- 降序阈值
for i, threshold in ipairs(T) do
    if combat >= threshold then
        return i - 1   -- i=1（最高阈值 85）→ 档位 0！
    end
end
-- 结果完全颠倒：现代装甲(95) 第一个就匹配 85 → 档位0(+0)；
-- 远古骑兵(36) 一路落到 30 → 档位6(+55)
```

正确写法二选一（目标：战斗力越高级位越高）：

```lua
-- ✅ 方案A：升序表 + 反向遍历
local T = {30, 40, 45, 55, 60, 75, 85}
for i = #T, 1, -1 do
    if combat >= T[i] then return i - 1 end   -- 95→6，36→0
end

-- ✅ 方案B：降序表 + 正向遍历（返回"未过档数"）
local T = {85, 75, 60, 55, 45, 40, 30}
for i, threshold in ipairs(T) do
    if combat >= threshold then return #T - i end   -- 95→6，36→0
end
```

任何"按数值映射档位/等级"的系统，动手前先想清楚**排序方向 × 遍历方向 × 返回索引**三者的匹配关系，并用最高/最低两个边界值各验一遍。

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

## 7. 步进式幂等档位（Lua 无 RemoveModifier）

Lua 没有 RemoveModifier API，AttachModifierByID 只会永久累加——**做不了"档位切换"**。动态成长类能力（如"每 2 座建筑全城 +1"）用**步进式幂等**：

1. 每档一个 STEP modifier（Amount 只含本级增量：+1/+2/+3…，不是累积总量）
2. `OwnerStackLimit` / `SubjectStackLimit=1` 防同档重复挂载
3. Lua 用 `GetProperty` 记录已达档位，只增不减；达到新档才挂下一档

效果：重进游戏、重跑脚本、旧存档加载，结果都幂等——不翻倍、不丢档。
