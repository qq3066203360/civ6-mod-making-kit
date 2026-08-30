#!/usr/bin/env python3
"""生成文明6 原版数据速查表——写 mod 时先查表、精准检索，替代盲目遍历官方文件。

输出两个文件到 --out 目录（默认 <脚本目录>/../references）:
  vanilla-cheatsheet.md   常用表结构（主键+列）+ 官方枚举值 + 精准检索策略
  vanilla-modifiers.md    官方实际用过的 ModifierType / RequirementType 全清单（按前缀分组）

用法:
  python gen_cheatsheet.py --game "<游戏安装目录>"

例:
  python gen_cheatsheet.py --game "D:/Steam/steamapps/common/Sid Meier's Civilization VI"

数据来源:
  表结构    <- Base/Assets/Gameplay/Data/Schema/*.sql + 各 DLC Data/*.sql
  枚举/清单 <- 扫描 Base 与 DLC 下的官方 XML（排除 Text 本地化目录）
"""
import os
import re
import sys
import argparse

# --------------------------------------------------------------- 常用表清单
# 写 mod 高频使用的表。生成时按官方 schema 过滤：schema 里没有的自动跳过并提示。
# 表名 -> (主题分组, 一句话用途)
COMMON_TABLES = {
    "Types":                      ("核心注册", "所有 Type 的注册表，任何实体先在此声明（Kind=KIND_*）"),
    "TypeTags":                   ("核心注册", "给 Type 打 Tag，供其他表用 Tag 引用一批实体"),
    "Tags":                       ("核心注册", "Tag 本身的注册"),
    "Traits":                     ("核心注册", "Trait 注册（文明/领袖能力的载体）"),
    "CivilizationTraits":         ("核心注册", "把 Trait 绑到文明"),
    "LeaderTraits":               ("核心注册", "把 Trait 绑到领袖"),
    "TraitModifiers":             ("Modifier链", "玩家全局效果：Trait + ModifierType + 固定/随机"),
    "Modifiers":                  ("Modifier链", "modifier 实例定义（ModifierType + RunOnce/Forever）"),
    "ModifierArguments":          ("Modifier链", "modifier 参数（Name/Value 二元组，如 Amount/YieldType）"),
    "DynamicModifiers":           ("Modifier链", "ModifierType 注册表（Kind=KIND_MODIFIER，效果在这里查）"),
    "Requirements":               ("Modifier链", "requirement 实例（RequirementType + 反转/持久等参数）"),
    "RequirementArguments":       ("Modifier链", "requirement 参数"),
    "RequirementSets":            ("Modifier链", "条件组（AND/OR）"),
    "RequirementSetRequirements": ("Modifier链", "把 requirement 挂进条件组"),
    "Civilizations":              ("文明/领袖", "文明主表（名称/描述/颜色/音乐 Xref 等）"),
    "CivilizationLeaders":        ("文明/领袖", "文明↔领袖 关联（一文明多领袖在此加行）"),
    "Leaders":                    ("文明/领袖", "领袖主表（性别/继承 3D 名等）"),
    "Players":                    ("文明/领袖", "前端选择界面配置（Portrait/PortraitBackground/文本键）"),
    "LoadingInfo":                ("文明/领袖", "载入界面（ForegroundImage 立绘 / BackgroundImage 背景）"),
    "DiplomacyInfo":              ("文明/领袖", "外交界面背景（BackgroundImage）"),
    "PlayerColors":               ("文明/领袖", "玩家主色/副色（Usage=Unique）"),
    "Units":                      ("单位", "单位主表（属性/成本/维护/时代等）"),
    "UnitStats":                  ("单位", "战斗数值（Combat/Range/RangedCombat 等）"),
    "UnitUpgrades":               ("单位", "升级链"),
    "Districts":                  ("城市/区域", "区域主表（成本/相邻/可用性）"),
    "DistrictModifiers":          ("城市/区域", "区域级挂载表（配 SINGLE_CITY 类 modifier）"),
    "Buildings":                  ("城市/区域", "建筑主表（所在区域/成本/产出）"),
    "BuildingModifiers":          ("城市/区域", "建筑级挂载表（配 SINGLE_CITY 类 modifier）"),
    "Improvements":               ("城市/区域", "改良设施主表"),
    "Technologies":               ("科技/市政", "科技主表（成本/时代/前置）"),
    "Civics":                     ("科技/市政", "市政主表"),
    "Boosts":                     ("科技/市政", "尤里卡/鼓舞（TechType 或 CivicType + Boost）"),
    "Eras":                       ("科技/市政", "时代"),
    "GameSpeeds":                 ("科技/市政", "游戏速度（最终版只剩 CostMultiplier 等乘数）"),
    "IconDefinitions":            ("图标/颜色", "图标定义（IconSize/Atlas/Index）"),
    "IconTextureAtlases":         ("图标/颜色", "图集声明（每个 IconSize 一行）"),
    "IconAliases":                ("图标/颜色", "图标别名（只能引用已加载图标，勿指 DLC）"),
    "Colors":                     ("图标/颜色", "颜色定义"),
    "Governors":                  ("总督", "总督主表（PortraitImage 填纹理名含 _256）"),
    "GovernorPromotions":         ("总督", "总督晋升（只支持城市级 SINGLE_CITY 效果）"),
    "GovernorPromotionSets":      ("总督", "晋升树分支"),
    "Beliefs":                    ("其他", "信条"),
    "GreatPersonClasses":         ("其他", "伟人类别"),
}

# 扫描 XML 时收集的枚举：属性/子元素名 -> (标题, 值前缀)
# 注意: 官方行有两种格式——属性式 <Row Kind="KIND_X"/> 与子元素式 <Row><Kind>KIND_X</Kind></Row>，两种都要抓。
# UNITCOMBAT_* / GREATPERSONCLASS_* 在官方 XML/SQL 数据中不出现（仅存在于游戏内部），无法收录，见 cheatsheet 提示。
ENUM_ATTRS = {
    "Kind":            ("KIND（Type 的种类，Types 表必填）", "KIND_"),
    "YieldType":       ("YIELD（产出类型）", "YIELD_"),
    "EraType":         ("ERA（时代）", "ERA_"),
    "Domain":          ("DOMAIN（移动域：陆地/海洋/空中，Units 表列名是 Domain）", "DOMAIN_"),
    "PseudoYieldType": ("PSEUDOYIELD（AI 价值权重，只用官方已有值）", "PSEUDOYIELD_"),
}

# 收集官方 modifier/requirement 类型清单的属性
MODREQ_ATTRS = {
    "ModifierType":    "MODIFIER_",
    "RequirementType": "REQUIREMENT_",
}


def parse_args():
    ap = argparse.ArgumentParser(description="生成文明6原版数据速查表")
    ap.add_argument("--game", required=True, help="游戏安装目录")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "..", "references"),
                    help="输出目录（默认 <脚本>/../references）")
    return ap.parse_args()


# --------------------------------------------------------------- schema 解析
def load_schema(game):
    """解析官方 schema SQL：返回 {表名: {"cols": [列名...], "pk": [主键列...]}}"""
    sch_dirs = []
    base = os.path.join(game, "Base", "Assets", "Gameplay", "Data", "Schema")
    if os.path.isdir(base):
        sch_dirs.append(base)
    dlc = os.path.join(game, "DLC")
    if os.path.isdir(dlc):
        for d in sorted(os.listdir(dlc)):
            p = os.path.join(dlc, d, "Data")
            if os.path.isdir(p):
                sch_dirs.append(p)

    tables = {}
    for sd in sch_dirs:
        for f in sorted(os.listdir(sd)):
            if not f.lower().endswith(".sql"):
                continue
            txt = open(os.path.join(sd, f), encoding="utf-8", errors="ignore").read()
            starts = [m.start() for m in re.finditer(
                r'CREATE TABLE\s+"?([A-Za-z_][A-Za-z0-9_]*)"?', txt, re.I)]
            for i, s in enumerate(starts):
                tname = re.match(r'CREATE TABLE\s+"?([A-Za-z_][A-Za-z0-9_]*)"?',
                                 txt[s:s + 200], re.I).group(1)
                body = txt[s: starts[i + 1] if i + 1 < len(starts) else len(txt)]
                cols = set(re.findall(
                    r'^\s*"([A-Za-z_][A-Za-z0-9_]*)"\s+'
                    r'(?:TEXT|INTEGER|BOOLEAN|REAL|FLOAT|NUMERIC|LocalizedText)',
                    body, re.I | re.M))
                pk_m = re.search(r'PRIMARY\s+KEY\s*\(([^)]*)\)', body, re.I)
                pks = [c.strip().strip('"') for c in pk_m.group(1).split(",")] if pk_m else []
                ent = tables.setdefault(tname, {"cols": set(), "pk": []})
                ent["cols"].update(cols)
                if pks and not ent["pk"]:
                    ent["pk"] = pks
    return tables


# --------------------------------------------------------------- XML 值扫描
_ATTR_NAMES = "|".join(list(ENUM_ATTRS) + list(MODREQ_ATTRS))
_VAL_PREFIX = r"(?:MODIFIER|REQUIREMENT|KIND|YIELD|ERA|DOMAIN|PSEUDOYIELD)_[A-Za-z0-9_]+"
# 双格式: 属性式 attr="VAL"（组1/2）或 子元素式 <attr>VAL</attr>（组3/4，闭合标签反向引用组3）
XML_ENUM_RE = re.compile(
    r'\b(' + _ATTR_NAMES + r')="(' + _VAL_PREFIX + r')"'
    r'|<(' + _ATTR_NAMES + r')>\s*(' + _VAL_PREFIX + r')\s*</\3>'
)

# DynamicModifiers / Types 表里的注册行：<Row Type="MODIFIER_X" .../> 且带 Kind
REGISTER_RE = re.compile(
    r'<Row\b[^>]*\bType="((?:MODIFIER|REQUIREMENT)_[A-Za-z0-9_]+)"[^>]*\bKind="(KIND_MODIFIER|KIND_REQUIREMENT)"[^>]*/?>'
)


def iter_xml_files(game):
    """Base 与 DLC 下的官方 XML（排除 Text 本地化目录）"""
    roots = [os.path.join(game, "Base", "Assets"), os.path.join(game, "DLC")]
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d.lower() != "text"]  # 不进本地化目录
            for f in filenames:
                if f.lower().endswith(".xml"):
                    yield os.path.join(dirpath, f)


def scan_values(game):
    """扫描官方 XML，返回:
    enums:    {属性名: set(值)}
    modreq:   {属性名: set(值)}
    registers:{"MODIFIER": set, "REQUIREMENT": set}   注册行里的 Type
    """
    enums = {k: set() for k in ENUM_ATTRS}
    modreq = {k: set() for k in MODREQ_ATTRS}
    registers = {"MODIFIER": set(), "REQUIREMENT": set()}
    n = 0
    for path in iter_xml_files(game):
        n += 1
        try:
            txt = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        for a1, v1, a2, v2 in XML_ENUM_RE.findall(txt):
            attr, val = (a1 or a2), (v1 or v2)
            if attr in enums:
                enums[attr].add(val)
            elif attr in modreq:
                modreq[attr].add(val)
        for t, kind in REGISTER_RE.findall(txt):
            key = "MODIFIER" if kind == "KIND_MODIFIER" else "REQUIREMENT"
            registers[key].add(t)
    print("扫描官方 XML: %d 个文件" % n)
    return enums, modreq, registers


# --------------------------------------------------------------- 输出
def group_and_wrap(values, per_line=3):
    """按二级前缀分组（如 MODIFIER_PLAYER_ -> PLAYER），组内排序，紧凑换行"""
    groups = {}
    for v in values:
        parts = v.split("_")
        g = parts[1] if len(parts) > 2 else "(其他)"
        groups.setdefault(g, []).append(v)
    out = []
    total = 0
    for g in sorted(groups):
        vals = sorted(groups[g])
        total += len(vals)
        out.append("\n**%s**（%d 个）\n" % (g, len(vals)))
        for i in range(0, len(vals), per_line):
            out.append("`" + "` `".join(vals[i:i + per_line]) + "`\n")
    return "\n".join(out), total


def fmt_common_tables(tables):
    """常用表速查段落"""
    by_theme = {}
    missing = []
    for tname, (theme, desc) in COMMON_TABLES.items():
        if tname not in tables:
            missing.append(tname)
            continue
        by_theme.setdefault(theme, []).append((tname, desc))
    lines = []
    for theme in by_theme:
        lines.append("\n### %s\n" % theme)
        for tname, desc in sorted(by_theme[theme], key=lambda x: x[0]):
            ent = tables[tname]
            cols = sorted(ent["cols"])
            pk = ", ".join(ent["pk"]) if ent["pk"] else "（无主键声明）"
            lines.append("**%s** — %s\n" % (tname, desc))
            lines.append("- 主键: `%s`" % pk)
            lines.append("- 列(%d): `%s`\n" % (len(cols), "` `".join(cols)))
    if missing:
        lines.append("\n> 注: 以下清单中的表在本机安装的 schema 中未找到，已跳过: %s\n"
                     % ", ".join(missing))
    return "\n".join(lines)


def build_cheatsheet(tables, enums):
    """vanilla-cheatsheet.md 主体"""
    all_tables = set(tables)
    common = set(COMMON_TABLES) & all_tables
    others = sorted(all_tables - common)
    other_lines = []
    for i in range(0, len(others), 8):
        other_lines.append("`" + "` `".join(others[i:i + 8]) + "`")

    enum_sections = []
    for attr, (title, prefix) in ENUM_ATTRS.items():
        vals = sorted(v for v in enums.get(attr, set()) if v.startswith(prefix))
        if not vals:
            continue
        enum_sections.append("### %s\n\n共 %d 个官方值:\n\n`%s`\n"
                             % (title, len(vals), "` `".join(vals)))

    return """# 原版数据速查表（vanilla cheatsheet）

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

## 一、常用表速查（{n_common} 张）

{common_tables}

## 二、全部表索引（共 {n_all} 张）

常用表之外的表名如下（结构用第 4 条策略现场查）:

{other_lines}

## 三、官方枚举值

{enum_sections}

## 四、无法收录的枚举（别在数据文件里找）

- `UNITCOMBAT_*`（单位兵种分类）、`GREATPERSONCLASS_*`（伟人类别）：官方 XML/SQL 数据文件中**均不出现**（仅存在于游戏内部代码），无法自动收录。需要时查社区权威（Sukritact wiki）或官方单位数据的实际用法。
- Units 表的移动域列名是 **`Domain`**（值如 `DOMAIN_LAND`），不是 DomainType。

---
*生成时间见 git log；游戏版本变动后可用 gen_cheatsheet.py 重新生成。*
""".format(n_common=len(common), n_all=len(all_tables),
           common_tables=fmt_common_tables(tables),
           other_lines="\n".join(other_lines),
           enum_sections="\n".join(enum_sections))


def build_modifiers(modreq, registers):
    """vanilla-modifiers.md 主体"""
    used_mod = modreq["ModifierType"]
    reg_mod = registers["MODIFIER"]
    all_mod = used_mod | reg_mod

    used_req = modreq["RequirementType"]
    reg_req = registers["REQUIREMENT"]
    all_req = used_req | reg_req

    mod_body, n_mod = group_and_wrap(all_mod)
    req_body, n_req = group_and_wrap(all_req)

    return """# 官方 ModifierType / RequirementType 清单

> 由 `scripts/gen_cheatsheet.py` 扫描官方 XML 生成：含**注册表声明**（DynamicModifiers/Types）与**实际使用**两类来源的并集。
> 写效果前先在这里 grep 关键词（如 `ADJUST_YIELD`、`GRANT_`、`UNIT_`），确认官方有现成类型——**没有现成 ModifierType 就意味着要换实现思路，不是硬编一个新名字**。

## 使用方法

1. 想实现某效果 → 猜 2-3 个关键词在这里 `grep`（例: 想加科技产出 → `grep "SCIENCE" vanilla-modifiers.md`）。
2. 找到候选 ModifierType → 回 `docs/03-modifier-system.md` 看挂载表怎么选。
3. 需要看参数（ModifierArguments 的 Name/Value）→ 用 cheatsheet 第 3 条策略定位官方使用范例：
   `grep -rn -A6 "<ModifierType>" "<游戏目录>/Base/Assets/Gameplay/Data" | head -40`
4. Requirement 同理：先在这里找类型，再查官方怎么传参。

## 一、ModifierType（{n_mod} 个）

{mod_body}

## 二、RequirementType（{n_req} 个）

{req_body}

---
*清单是"有哪些官方类型"的权威索引；参数细节必须回官方 XML 实例确认。*
""".format(n_mod=n_mod, mod_body=mod_body, n_req=n_req, req_body=req_body)


def main():
    args = parse_args()
    if not os.path.isdir(args.game):
        sys.exit("[错误] 游戏目录不存在: %s" % args.game)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    print("解析官方 schema...")
    tables = load_schema(args.game)
    print("官方 schema: %d 张表" % len(tables))

    print("扫描官方 XML（收集枚举与 Modifier/Requirement 清单）...")
    enums, modreq, registers = scan_values(game=args.game)

    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    p1 = os.path.join(out_dir, "vanilla-cheatsheet.md")
    p2 = os.path.join(out_dir, "vanilla-modifiers.md")
    with open(p1, "w", encoding="utf-8") as f:
        f.write(build_cheatsheet(tables, enums))
    with open(p2, "w", encoding="utf-8") as f:
        f.write(build_modifiers(modreq, registers))

    print("已生成: %s (%.0f KB)" % (p1, os.path.getsize(p1) / 1024))
    print("已生成: %s (%.0f KB)" % (p2, os.path.getsize(p2) / 1024))


if __name__ == "__main__":
    main()
