#!/usr/bin/env python3
"""把 TNO 的勃艮第旧 GUI scripted_gui 文件改写成 visible = { always = no }。

做法：逐个处理 scripted_gui 下的顶层界面块
- 已有 visible 块 → 整块替换为 visible = { always = no }（保留缩进）
- 没有 visible 块 → 在块首插入

triggers / effects / properties 原样保留，避免 .gui 里的引用失效。
"""
import re
import sys

VISIBLE_RE = re.compile(r"^(\s*)visible\s*=\s*\{\s*$")
BLOCK_RE = re.compile(r"^(\s*)([A-Za-z0-9_]+)\s*=\s*\{\s*$")


def strip_comment(line: str) -> str:
    idx = line.find("#")
    return line if idx < 0 else line[:idx]


def brace_delta(line: str) -> int:
    code = strip_comment(line)
    return code.count("{") - code.count("}")


def process_block(block_lines):
    """返回 (新块行列表, 是否覆盖了已有 visible)。"""
    indent = re.match(r"^(\s*)", block_lines[0]).group(1)
    child_indent = indent + "\t"
    rel = 0
    k = 1
    while k < len(block_lines):
        code = strip_comment(block_lines[k])
        if rel == 0:
            m = VISIBLE_RE.match(code)
            if m:
                d = brace_delta(block_lines[k])
                e = k + 1
                while e < len(block_lines) and d > 0:
                    d += brace_delta(block_lines[e])
                    e += 1
                new = block_lines[:k] + [f"{m.group(1)}visible = {{ always = no }}"] + block_lines[e:]
                return new, True
        rel += brace_delta(block_lines[k])
        k += 1
    return [block_lines[0], f"{child_indent}visible = {{ always = no }}"] + block_lines[1:], False


def transform(text: str):
    lines = text.split("\n")
    out = []
    depth = 0
    in_gui = False
    replaced = 0
    inserted = 0
    blocks = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        code = strip_comment(line)

        if not in_gui and re.match(r"^scripted_gui\s*=\s*\{", code.strip()):
            in_gui = True
            out.append(line)
            depth += brace_delta(line)
            i += 1
            continue

        if in_gui and depth == 1 and BLOCK_RE.match(code):
            block_lines = [line]
            d = brace_delta(line)
            j = i + 1
            while j < len(lines) and d > 0:
                block_lines.append(lines[j])
                d += brace_delta(lines[j])
                j += 1
            new_block, had = process_block(block_lines)
            out.extend(new_block)
            blocks += 1
            if had:
                replaced += 1
            else:
                inserted += 1
            i = j
            continue

        out.append(line)
        depth += brace_delta(line)
        i += 1

    return "\n".join(out), blocks, replaced, inserted


def main():
    for path in sys.argv[1:]:
        with open(path, "r", encoding="utf-8-sig") as f:
            text = f.read()
        new, blocks, rep, ins = transform(text)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(new)
        print(f"{path}: blocks={blocks} visible_replaced={rep} visible_inserted={ins}")


if __name__ == "__main__":
    main()
