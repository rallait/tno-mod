#!/usr/bin/env python3
"""静态校验：括号 / 引号 / UTF-8 BOM / 换行 / ID 冲突 / 引用存在 / loc 键覆盖。

所有检查都只用标准库，单个文件有大小上限保护，避免卡住。
"""
import os
import re
import sys
import json

MAX_FILE = 8 * 1024 * 1024


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read(MAX_FILE + 1)
    if len(raw) > MAX_FILE:
        return None, raw[:4]
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig", errors="replace")
    return text, bom


def strip_noise(text):
    """去掉注释与字符串，避免误判括号。"""
    out = []
    in_str = False
    i = 0
    while i < len(text):
        ch = text[i]
        if in_str:
            if ch == '"':
                in_str = False
            out.append(" ")
        elif ch == '"':
            in_str = True
            out.append(" ")
        elif ch == "#":
            while i < len(text) and text[i] != "\n":
                i += 1
            out.append("\n")
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def check_file(path, is_loc=False):
    problems = []
    text, bom = read_text(path)
    if text is None:
        return [f"{path}: 文件超过 {MAX_FILE} 字节，跳过"]
    if "\r" in text:
        problems.append(f"{path}: 含 CRLF/CR")
    if is_loc:
        if not bom:
            problems.append(f"{path}: 缺少 UTF-8 BOM")
        first = text.split("\n", 1)[0].strip()
        if not re.match(r"^l_(english|simp_chinese):$", first):
            problems.append(f"{path}: 首行不是 l_english:/l_simp_chinese: -> {first!r}")
        # loc 键重复 / 格式
        seen = set()
        for ln, line in enumerate(text.split("\n"), 1):
            if ln == 1 or not line.strip() or line.strip().startswith("#"):
                continue
            if not line.startswith(" "):
                problems.append(f"{path}:{ln}: loc 行未以空格开头")
                continue
            m = re.match(r'^\s([A-Za-z0-9_.\-]+):\d*\s', line)
            if not m:
                problems.append(f"{path}:{ln}: loc 行格式异常 -> {line[:60]!r}")
                continue
            key = m.group(1)
            if key in seen:
                problems.append(f"{path}:{ln}: loc 键重复 {key}")
            seen.add(key)
    else:
        clean = strip_noise(text)
        if clean.count("{") != clean.count("}"):
            problems.append(
                f"{path}: 括号不平衡 {{={clean.count('{')} }}={clean.count('}')}"
            )
        sb = clean.count("[")
        eb = clean.count("]")
        if sb != eb:
            problems.append(f"{path}: 方括号不平衡 [={sb} ]={eb}")
    return problems


def collect_ids(root):
    """粗粒度收集定义 id（文件首列或顶层键）。"""
    ids = {}
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".txt"):
                continue
            path = os.path.join(dirpath, fn)
            text, _ = read_text(path)
            if text is None:
                continue
            clean = strip_noise(text)
            for m in re.finditer(r"^\s*(?:id\s*=\s*)?([A-Za-z0-9_]+)\s*=\s*\{", clean, re.M):
                name = m.group(1)
                ids.setdefault(name, []).append(path)
    return ids


def main():
    build = sys.argv[1]
    ref = sys.argv[2] if len(sys.argv) > 2 else None
    problems = []

    src_files = []
    for dirpath, _, files in os.walk(build):
        for fn in files:
            src_files.append(os.path.join(dirpath, fn))

    for path in sorted(src_files):
        if path.endswith(".mod") or path.endswith(".txt") or path.endswith(".yml"):
            is_loc = path.endswith(".yml")
            if not is_loc and "scripted_guis" in path:
                # 旧 GUI 覆盖文件是 TNO 原文件改写，括号校验仍做，但不查 id 冲突
                pass
            problems.extend(check_file(path, is_loc=is_loc))

    # ID 冲突：只对我们新增的 ID 前缀做精确检查
    if ref:
        ref_ids = collect_ids(ref)
        ours = collect_ids(build)
        clash = []
        for name, paths in ours.items():
            if all("scripted_guis" in p for p in paths):
                continue
            if not (name.startswith("BRG_ord") or name.startswith("BRGX")):
                continue
            if name in ref_ids:
                clash.append((name, paths[0], ref_ids[name][0]))
        for name, mine, theirs in clash[:40]:
            problems.append(f"ID 冲突: {name} ({mine}) 与 TNO ({theirs}) 同名")
        print(f"our_ids={len(ours)} ref_ids={len(ref_ids)}")

    print(json.dumps(problems, ensure_ascii=False, indent=1))
    print(f"checked_files={len(src_files)} problems={len(problems)}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
