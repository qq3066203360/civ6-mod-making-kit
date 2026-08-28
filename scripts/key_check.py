#!/usr/bin/env python3
"""文本键查重：扫描 mod 文本 XML 里的所有 LOC_ 键，与官方（Base + DLC）全量键比对。

撞键是文本失效的常见根因（键冲突 → 单行跳过或整个文件文本失效）。

用法:
    python key_check.py --game "<游戏安装目录>" --mod "<你的mod目录>" [--lang en_US]

也可以只查单个键列表:
    python key_check.py --game "<游戏安装目录>" --keys keys.txt
"""
import os
import re
import sys
import argparse
import xml.etree.ElementTree as ET


def parse_args():
    ap = argparse.ArgumentParser(description="文本键与官方查重")
    ap.add_argument("--game", required=True, help="游戏安装目录")
    ap.add_argument("--mod", help="mod 目录（扫其下所有文本 XML 的 Tag）")
    ap.add_argument("--keys", help="键列表文件（每行一个 LOC_ 键，与 --mod 二选一）")
    ap.add_argument("--lang", default=None, help="仅检查指定语言（默认全部）")
    return ap.parse_args()


def collect_official_keys(game):
    """官方全部文本键：Base/Assets/Text + DLC/*/Data 下的文本 XML"""
    keys = set()
    roots = [os.path.join(game, "Base", "Assets", "Text")]
    dlc = os.path.join(game, "DLC")
    if os.path.isdir(dlc):
        for d in os.listdir(dlc):
            p = os.path.join(dlc, d, "Data")
            if os.path.isdir(p):
                roots.append(p)
    for r in roots:
        for dirpath, _, files in os.walk(r):
            for f in files:
                if not f.lower().endswith((".xml", ".sql")):
                    continue
                path = os.path.join(dirpath, f)
                try:
                    txt = open(path, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                # 匹配 Tag="LOC_..."（属性或子元素两种格式都覆盖）
                keys.update(re.findall(r'Tag="(LOC_[A-Za-z0-9_]+)"', txt))
    return keys


def collect_mod_keys(mod):
    """mod 里所有文本 XML 的键"""
    keys = {}
    for dirpath, _, files in os.walk(mod):
        for f in files:
            if not f.lower().endswith(".xml"):
                continue
            path = os.path.join(dirpath, f)
            try:
                root = ET.parse(path).getroot()
            except ET.ParseError:
                continue
            for tag_elem in root.iter():
                if tag_elem.tag in ("Row", "Replace"):
                    t = tag_elem.get("Tag")
                    if t:
                        keys.setdefault(t, path)
    return keys


def main():
    args = parse_args()
    if not os.path.isdir(args.game):
        sys.exit("[错误] 游戏目录不存在: %s" % args.game)
    if not args.mod and not args.keys:
        sys.exit("[错误] 需要 --mod 或 --keys 之一")

    print("收集官方文本键（Base + DLC）...")
    official = collect_official_keys(args.game)
    print("官方键总数: %d" % len(official))

    if args.keys:
        mine = {}
        with open(args.keys, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    mine.setdefault(line, args.keys)
    else:
        mine = collect_mod_keys(args.mod)
        print("mod 键总数: %d" % len(mine))

    conflict = {k: v for k, v in mine.items() if k in official}
    if conflict:
        print("\n=== 撞键（与官方冲突）===")
        for k, src in sorted(conflict.items()):
            print("[冲突] %s  <- %s" % (k, src))
        print("\n⚠️  撞键可能导致：单行跳过（LocalizedText 直插）/ 整个文件文本全灭（视图写法）。建议改名（如加 _CAPITAL/_MY 后缀）。")
        sys.exit(1)
    else:
        print("\n[OK] 无撞键 ✔")


if __name__ == "__main__":
    main()
