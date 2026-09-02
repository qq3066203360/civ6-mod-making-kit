# ⑨ 故障诊断

## 1. 日志位置与分工

```
%LOCALAPPDATA%\Firaxis Games\Sid Meier's Civilization VI\Logs\
```

| 日志 | 用途 |
|------|------|
| **Database.log** | ⭐ 从这里开始。SQL/外键错误、`Failed Validation` |
| Modding.log | 哪些 mod 实际加载了、哪些 action 跑了 |
| Lua.log | 运行时脚本错误 |
| ArtDef.log | artdef 定义 / 包解析 |
| ForgeUI_BLPTextureLoader.log | 贴图（BLP）加载/卸载——确认自定义美术是否被加载 |
| UserInterface.log | UI 脚本错误 |
| Startup.log / Engine.log | 硬崩溃（很少有用） |

## 2. 第一步：是不是硬性阻塞？

```bash
grep -i "failed validation\|invalid reference" Database.log
```

- **`Failed Validation`（Gameplay 库）= 致命**：文明6 拒绝开始游戏。典型症状：菜单和选人界面正常，点"开始游戏"报错。
- 其他 Database.log 条目通常**无害**：
  - `NOT NULL constraint failed` / `UNIQUE constraint failed` → 单行跳过，文件照常加载
  - `no such table: LocalizedText`（Configuration 库）→ 正常噪音

**规则**：`Invalid Reference on <表>.<列>` **不带文件名** → 致命；带文件名的 XMLSerializer 报错 → 不致命。

## 3. 哪些 mod 真的启用了？

```bash
grep "Loading Mod - " Modding.log
```

这是事实真相。它包含**直接从创意工坊目录加载的 mod**——只查 Mods 目录会漏掉它们，把你带沟里。

## 4. XMLSerializer 级联陷阱（最隐蔽的坑）

当 Gameplay XML 出现 `no such table: <表名>`，序列化器**中止该文件后续所有表**。位于坏表**之前**的表已经插入成功、现在悬空引用 → 连锁报错：

```
[Gameplay] ERROR: no such table: Building_GreatWorkSlots     <- 真正 bug（表名拼错）
[Gameplay] ERROR: Invalid Reference on TraitModifiers.ModifierId - "X" does not exist in Modifiers
[Gameplay]: Failed Validation.
```

**预防**：上线前对每一张表的表名、列名对照官方 schema 校验（`scripts/column_check.py`）。

## 5. IconAliases 外键失败

`<IconAliases>` 的 OtherName 指向**尚未加载**的图标 → `FOREIGN KEY constraint failed`。

- 所有 `ICON_GOVERNOR_*` 在 DLC/迭起兴衰 定义，DLC 永远在 mod 之后加载 → mod 里 alias DLC 图标必挂
- **解决**：DLC 专属图标自建（详见 docs/06）

## 6. 症状 → 原因速查

| 症状 | 看哪里 |
|------|--------|
| 图标空白方块 | .blp 缺失 / `m_PackageName` 错 / `IconTextureAtlases` 缺尺寸 |
| 文本显示 LOC_ 代码 | 文本没**双加载**（InGame+FrontEnd）或格式不对 |
| 立绘回退默认/不显示 | BLP 包名≠官方名（`LeaderFallbackImages`/`UI/UI_Leaders`）→ 包静默不加载；或缺 `LEADER_X_NEUTRAL`；或 FallbackLeaders.artdef 的 `m_BLPPackage` 错 |
| 总督头像空白 | `Governors.PortraitImage` 填了 ICON_ 名而不是**纹理名** |
| 区域显示平地 | 缺 Districts.artdef 或 Landmarks.artdef（两级缺一不可）；或 artdef 文件名与 dep 注册名不一致 |
| mod 完全不出现 | .modinfo XML 格式错 / 文件没列进 `<Files>` |
| 立绘/背景全空白 | `ForgeUI_BLPTextureLoader.log` 没有你的包 → 包名不对 |
| 能选领袖、进图报错 | `Database.log` 搜 `Failed Validation` → 表/列名写错（级联陷阱） |
| 音乐没有 | 音乐在 Civilizations.artdef 的 Audio XrefName，检查 `Play_Music_<XrefName>` |

## 7. 找脏数据

如果坏值不在任何启用 mod 里，搜**游戏本体**：

```bash
grep -rn "<坏值>" --include=*.xml <游戏安装目录>
```

同时比对同目录文件时间戳——比周围文件新很多的文件可能被某些 mod 安装脚本原地改过。

## 8. 修复被改坏的游戏本体文件

1. **最小 SQL mod**（不碰游戏文件、可逆、Steam 校验无感）：
   ```sql
   UPDATE SomeTable SET Col='GOOD_VALUE' WHERE Col='BAD_VALUE';
   ```
   modinfo 只需 InGameActions 的 UpdateDatabase。
2. **Steam → 游戏属性 → 本地文件 → 验证完整性**：真正的根治（慢，~10GB 扫描）。
3. 直接改游戏 XML：最后手段，先备份。

> ⚠️ 注意：本体 Gameplay 库在**启动时**构建校验，mod 的 SQL 只在**开局时**执行——所以本体文件损坏时游戏仍能启动（mod SQL 修的是游戏内库）。这是"热修 mod"的边界。

## 9. XMLSerializer 三连坑（2026-09 实战补录）

1. **错误顺序暴露**：XMLSerializer 一次只报**第一个**错误，修完重启才暴露下一个。连环错（重复表块 → 编造列名 → 空串外键）会像剥洋葱一层层出现——别以为修完一个就完了。
2. **UNIQUE constraint failed 同样致命**：重复的 `<表>` 块（主键重复插入）、自定义 ID 撞官方已有 ID（如自造 `REQUIRES_PLOT_IS_COAST`，官方是 `REQUIREMENT_PLOT_IS_COAST`），都会**中止该文件后续所有表**的加载（ Governors 在文件末尾 → 整个消失）。改完 XML 必查 `grep -c "<表名>"` 每表=1；自定义 ID 先 grep 官方查重，语义一致直接**复用官方**。
3. **空字符串属性必删**：`PrereqDistrict=""` 这类空串 ≠ NULL，外键列会去匹配不存在的 `''` 行 → Failed Validation。官方从不写 `=""`，省略即 NULL。
4. **grep 日志别只过滤 mod 名**：ERROR 行可能不含 mod 名（只有上下文行带文件名）——要 ERROR 行 + 上下文行**成对看**，漏看一条就是"修完还不生效"。
5. **决定性验证顺序**：改完先静态查（表块数 → 列名 → 官方 ID 冲突 → 文件内重复行），再考虑用 DebugGameplay.sqlite 副本模拟加载一次抓全（注意 Make_Hash 触发器、布尔字面量转换、外键延后检查），最后才让用户开游戏。
