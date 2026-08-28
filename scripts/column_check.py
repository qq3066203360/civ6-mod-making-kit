#!/usr/bin/env python3
"""校验 mod XML 里每个表的【表名】和【列名】是否都存在于官方 schema。

揪出写错的表/列——这是"能选领袖但进图报错"（Failed Validation）最常见的根因。

用法:
    python column_check.py --game "<游戏安装目录>" --mod "<你的mod目录>"

例:
    python column_check.py --game "D:/Steam/steamapps/common/Sid Meier's Civilization VI" \
                           --mod "D:/Documents/My Games/Sid Meier's Civilization VI/Mods/MyMod"
"""
import os
import re
import sys
import argparse
import xml.etree.ElementTree as ET


def parse_args():
    ap = argparse.ArgumentParser(description="mod 表名/列名校验（对照官方 schema）")
    ap.add_argument("--game", required=True, help="游戏安装目录")
    ap.add_argument("--mod", required=True, help="mod 目录")
    return ap.parse_args()


def load_official_schema(game):
    """解析官方 schema：表名 -> 列名集合"""
    sch_dirs = []
    base = os.path.join(game, "Base", "Assets", "Gameplay", "Data", "Schema")
    if os.path.isdir(base):
        sch_dirs.append(base)
    dlc = os.path.join(game, "DLC")
    if os.path.isdir(dlc):
        for d in os.listdir(dlc):
            p = os.path.join(dlc, d, "Data")
            if os.path.isdir(p):
                for f in os.listdir(p):
                    if f.lower().endswith(".sql"):
                        sch_dirs.append(p)
                        break

    tables = {}
    for sd in sch_dirs:
        for f in os.listdir(sd):
            if not f.lower().endswith(".sql"):
                continue
            txt = open(os.path.join(sd, f), encoding="utf-8", errors="ignore").read()
            # 用 CREATE TABLE 位置切分，取相邻两处之间的内容作为建表体（比跨行正则稳健）
            starts = [m.start() for m in re.finditer(
                r'CREATE TABLE\s+"?([A-Za-z_][A-Za-z0-9_]*)"?', txt, re.I)]
            for i, s in enumerate(starts):
                tname = re.match(r'CREATE TABLE\s+"?([A-Za-z_][A-Za-z0-9_]*)"?',
                                 txt[s:s + 200], re.I).group(1)
                body = txt[s: starts[i + 1] if i + 1 < len(starts) else len(txt)]
                cols = set(re.findall(r'^\s*"([A-Za-z_][A-Za-z0-9_]*)"\s+'
                                      r'(?:TEXT|INTEGER|BOOLEAN|REAL|FLOAT|NUMERIC|LocalizedText)',
                                      body, re.I | re.M))
                tables.setdefault(tname, set()).update(cols)
    return tables


def check_mod(mod, tables):
    problems_col = []   # (文件, 表, 未知列, 可用列)
    problems_tbl = []   # (文件, 未知表)
    for xmlfile in sorted(os.listdir(os.path.join(mod, "Data"))):
        if not xmlfile.endswith(".xml"):
            continue
        path = os.path.join(mod, "Data", xmlfile)
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as e:
            problems_col.append((xmlfile, "<?>", ["XML 解析失败: %s" % e], []))
            continue
        if root.tag == "GameInfo":
            continue          # 前端配置库文件（列名体系与游戏内库不同，如 GameSpeeds 有 SortIndex），跳过
        for tbl in root:
            tname = tbl.tag
            if tname not in tables:
                problems_tbl.append((xmlfile, tname))
                continue
            cols = tables[tname]
            for row in tbl:
                used = set(row.attrib.keys())
                used.update(c.tag for c in row)
                bad = used - cols
                if bad:
                    problems_col.append((xmlfile, tname, sorted(bad), sorted(cols)))
                    break
    return problems_col, problems_tbl


def main():
    args = parse_args()
    if not os.path.isdir(args.game):
        sys.exit("[错误] 游戏目录不存在: %s" % args.game)
    if not os.path.isdir(os.path.join(args.mod, "Data")):
        sys.exit("[错误] mod 目录下没有 Data/ 子目录: %s" % args.mod)

    tables = load_official_schema(args.game)
    print("官方 schema: %d 张表" % len(tables))

    problems_col, problems_tbl = check_mod(args.mod, tables)

    print("\n=== 表名校验 ===")
    if problems_tbl:
        for f, t in problems_tbl:
            print("[FAIL] %s -> 未知表: %s（表名写错会触发 XMLSerializer 级联，文件后续所有表失效）" % (f, t))
    else:
        print("[OK] 所有表名都存在")

    print("\n=== 列名校验 ===")
    if problems_col:
        for f, t, bad, ok in problems_col:
            print("[FAIL] %s -> 表 %s" % (f, t))
            print("       未知列: %s" % ", ".join(bad))
            print("       该表可用列: %s" % ", ".join(ok))
    else:
        print("[OK] 所有表的列名都合法")

    if problems_tbl or problems_col:
        sys.exit(1)
    print("\n全部通过 ✔")


if __name__ == "__main__":
    main()
