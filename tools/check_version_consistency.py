# -*- coding: utf-8 -*-
"""发布前校验：版本号是否处处一致（复审 ZJ-13）。

版本号散落在四个地方，过去全靠手工同步，结果出现 README 下载表停在
v5.16.29、安装包与 pubspec 已经走到 5.16.33 的情况——用户点进去是 404：

    pubspec.yaml          version: 5.16.33+141
    windows/setup.iss     #define MyAppVersion "5.16.33"
    assets/CHANGELOG.md   第一个 "## vX.Y.Z" 标题
    README.md             下载表资产名/链接、更新日志首条

用法：
    python tools/check_version_consistency.py

全部一致返回 0；任何一处漂移打印 ✗ 并返回 1。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER = re.compile(r"(\d+\.\d+\.\d+)")


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def main():
    found = []
    errors = []

    # 1. pubspec.yaml —— 版本基准
    m = re.search(r"^version:\s*(\d+\.\d+\.\d+)\+(\d+)\s*$", read("pubspec.yaml"), re.M)
    if not m:
        print("✗ pubspec.yaml 里找不到 version: X.Y.Z+N")
        return 1
    base = m.group(1)
    found.append(("pubspec.yaml", base))
    print(f"  pubspec.yaml            {base}+{m.group(2)}")

    # 2. windows/setup.iss —— 安装包版本
    m = re.search(r'^#define\s+MyAppVersion\s+"([^"]+)"', read("windows/setup.iss"), re.M)
    if not m:
        errors.append("windows/setup.iss 里找不到 #define MyAppVersion")
    else:
        found.append(("windows/setup.iss", m.group(1)))
        print(f"  windows/setup.iss       {m.group(1)}")

    # 3. assets/CHANGELOG.md —— 首个版本标题
    m = re.search(r"^##\s+v?(\d+\.\d+\.\d+)\s*$", read("assets/CHANGELOG.md"), re.M)
    if not m:
        errors.append("assets/CHANGELOG.md 里找不到 ## vX.Y.Z 标题")
    else:
        found.append(("assets/CHANGELOG.md", m.group(1)))
        print(f"  assets/CHANGELOG.md     {m.group(1)}")

    readme = read("README.md")

    # 4. README 下载表：资产文件名与下载链接的 tag
    names = sorted(set(re.findall(r"zhiji-v?(\d+\.\d+\.\d+)(?:\.apk|-windows)", readme)))
    tags = sorted(set(re.findall(r"releases/download/v(\d+\.\d+\.\d+)/", readme)))
    for label, got in (("README 下载表资产名", names), ("README 下载链接 tag", tags)):
        if not got:
            errors.append(f"{label} 里没解析到版本号")
        elif len(got) > 1:
            errors.append(f"{label} 混用了多个版本：{', '.join(got)}")
        else:
            found.append((label, got[0]))
            print(f"  {label:<22}{got[0]}")

    # 5. README 更新日志首条
    tail = readme.split("## 更新日志", 1)
    m = re.search(r"\*\*v(\d+\.\d+\.\d+)\*\*", tail[1]) if len(tail) == 2 else None
    if not m:
        errors.append("README「更新日志」里找不到 **vX.Y.Z** 首条")
    else:
        found.append(("README 更新日志首条", m.group(1)))
        print(f"  README 更新日志首条     {m.group(1)}")

    # 汇总
    drift = [(src, ver) for src, ver in found if ver != base]
    print()
    if drift:
        for src, ver in drift:
            print(f"✗ {src} 写的是 {ver}，pubspec 是 {base}")
        errors.extend(f"{src} 版本漂移" for src, _ in drift)
    if errors:
        print("\n✗ 版本口径不一致，先对齐再发布")
        return 1

    print(f"✓ 六处版本一致：{base}")
    return 0


if __name__ == "__main__":
    sys.exit(main())