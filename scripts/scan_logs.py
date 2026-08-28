#!/usr/bin/env python3
"""日志快速诊断：一键扫描三个日志，输出致命/无害结论。

用法:
    python scan_logs.py --logs "<游戏日志目录>"

日志目录通常在: %LOCALAPPDATA%/Firaxis Games/Sid Meier's Civilization VI/Logs
"""
import os
import re
import sys
import argparse


def parse_args():
    ap = argparse.ArgumentParser(description="文明6 mod 日志快速诊断")
    ap.add_argument("--logs", required=True, help="游戏日志目录")
    return ap.parse_args()


def read(path):
    try:
        return open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def main():
    args = parse_args()
    if not os.path.isdir(args.logs):
        sys.exit("[错误] 日志目录不存在: %s" % args.logs)

    db = read(os.path.join(args.logs, "Database.log"))
    mod = read(os.path.join(args.logs, "Modding.log"))
    lua = read(os.path.join(args.logs, "Lua.log"))

    print("=== 1. 致命错误（Gameplay 库 Failed Validation）===")
    fatal = [l for l in db.splitlines() if re.search(r"failed validation", l, re.I)]
    if fatal:
        for l in fatal[:10]:
            print("[致命] " + l.strip())
        print("→ 症状通常是'能选领袖但一点开始就报错'。先找不带文件名的 Invalid Reference，"
              "再对照官方 schema 查表名/列名（scripts/column_check.py）。")
    else:
        print("[OK] 无 Failed Validation")

    print("\n=== 2. 致命参考（不带文件名的 Invalid Reference）===")
    inv = [l for l in db.splitlines()
           if re.search(r"invalid reference on", l, re.I) and "from file" not in l.lower()]
    if inv:
        for l in inv[:10]:
            print("[致命] " + l.strip())
    else:
        print("[OK] 无（带文件名的 XMLSerializer 报错只是跳过单行，无害）")

    print("\n=== 3. 实际启用的 mod ===")
    loaded = re.findall(r"Loading Mod - (.+)", mod)
    if loaded:
        for m in loaded:
            print("  - " + m.strip())
    else:
        print("  (未找到 Loading Mod 记录)")

    print("\n=== 4. Lua 运行时错误 ===")
    errs = [l for l in lua.splitlines() if re.search(r"error|runtime", l, re.I)]
    if errs:
        for l in errs[:15]:
            print("[Lua] " + l.strip())
    else:
        print("[OK] 无")

    print("\n=== 5. 美术/BLP 加载确认（可选检查）===")
    blp_log = os.path.join(args.logs, "ForgeUI_BLPTextureLoader.log")
    artdef_log = os.path.join(args.logs, "ArtDef.log")
    if os.path.isfile(blp_log):
        pkgs = re.findall(r"Loading Package:?\s*(\S+)", read(blp_log))
        print("已加载 BLP 包: %s" % (", ".join(sorted(set(pkgs))) if pkgs else "(无)"))
    if os.path.isfile(artdef_log):
        unres = re.findall(r"Unable to resolve Package ['\"]?([^'\"]+)", read(artdef_log))
        print("无法解析的包（若含你 mod 的包名=包名不是官方标准名，静默失败）: %s"
              % (", ".join(sorted(set(unres))) if unres else "(无)"))


if __name__ == "__main__":
    main()
