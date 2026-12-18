#!/usr/bin/env python3
"""交叉校验：脚本里用到的 id → 是否有定义；脚本引用的 loc 键 → 是否存在。

范围：本子模组的 decisions / ideas / events / scripted_effects / scripted_triggers。
"""
import os
import re
import sys

LOC_KEYS = set()


def read(path):
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def load_loc(root):
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn.endswith(".yml"):
                for line in read(os.path.join(dirpath, fn)).split("\n"):
                    m = re.match(r'^\s([A-Za-z0-9_.\-]+):\d*\s', line)
                    if m:
                        LOC_KEYS.add(m.group(1))


def main():
    root = sys.argv[1]
    load_loc(os.path.join(root, "localisation"))

    problems = []
    text = {}
    for sub in ("common", "events"):
        for dirpath, _, files in os.walk(os.path.join(root, sub)):
            for fn in files:
                if fn.endswith(".txt"):
                    p = os.path.join(dirpath, fn)
                    text[p] = read(p)

    all_text = "\n".join(text.values())

    # 1) 所有 BRG_ord_* / BRGX_* 标识符（决定/精神/效果/触发器/flag/variable）自洽检查
    defined = set()
    for m in re.finditer(r"^\s*([A-Za-z0-9_]+)\s*=\s*\{", all_text, re.M):
        defined.add(m.group(1))

    # 2) 决议必须有 <id> 和 <id>_desc
    dec_block = text.get(os.path.join(root, "common/decisions/brg_ordnung_decisions.txt"), "")
    for m in re.finditer(r"^\t(BRG_ord_decision_[A-Za-z0-9_]+)\s*=\s*\{", dec_block, re.M):
        did = m.group(1)
        for key in (did, did + "_desc"):
            if key not in LOC_KEYS:
                problems.append(f"缺少 loc 键: {key}")

    # 3) 精神
    idea_block = text.get(os.path.join(root, "common/ideas/brg_ordnung_ideas.txt"), "")
    for m in re.finditer(r"^\t\t(BRG_ord_idea_[A-Za-z0-9_]+)\s*=\s*\{", idea_block, re.M):
        iid = m.group(1)
        for key in (iid, iid + "_desc"):
            if key not in LOC_KEYS:
                problems.append(f"缺少 loc 键: {key}")

    # 4) 分类
    for key in ("BRG_ordnung", "BRG_ordnung_desc"):
        if key not in LOC_KEYS:
            problems.append(f"缺少 loc 键: {key}")

    # 5) 事件：id/title/desc/option 的 loc
    ev = text.get(os.path.join(root, "events/brg_ordnung_events.txt"), "")
    for m in re.finditer(r"\bid = (BRG_ordnung\.\d+|BRGX_oc\.\d+)", ev):
        eid = m.group(1)
        if eid + ".t" not in LOC_KEYS:
            problems.append(f"缺少 loc 键: {eid}.t")
        has_plain = eid + ".desc" in LOC_KEYS
        has_branch = any(k.startswith(eid + ".d.") for k in LOC_KEYS)
        if not (has_plain or has_branch):
            problems.append(f"缺少 loc 键: {eid}.desc")
    for m in re.finditer(r"\btext = ([A-Za-z0-9_.]+)", ev):
        if m.group(1) not in LOC_KEYS:
            problems.append(f"缺少 loc 键: {m.group(1)}")
    for m in re.finditer(r"\bname = ([A-Za-z0-9_.]+)", ev):
        if m.group(1) not in LOC_KEYS:
            problems.append(f"缺少 loc 键: {m.group(1)}")

    # 6) custom_cost_text
    for m in re.finditer(r"custom_cost_text\s*=\s*([A-Za-z0-9_.]+)", all_text):
        if m.group(1) not in LOC_KEYS:
            problems.append(f"缺少 loc 键: {m.group(1)}")

    # 7) add_ideas / remove_ideas / has_idea / add_timed_idea -> 必须有定义
    for m in re.finditer(r"\b(?:add_ideas|remove_ideas|has_idea)\s*=\s*([A-Za-z0-9_]+)", all_text):
        if m.group(1) not in defined:
            problems.append(f"引用未定义的精神: {m.group(1)}")
    for m in re.finditer(r"(?<![A-Za-z0-9_])idea\s*=\s*([A-Za-z0-9_]+)", all_text):
        if m.group(1) not in defined:
            problems.append(f"引用未定义的精神: {m.group(1)}")

    # 8) 调用本模组 scripted_effect / trigger 是否定义
    called = set()
    for m in re.finditer(r"\b(BRG_ord_[A-Za-z0-9_]+)\s*=\s*yes", all_text):
        called.add(m.group(1))
    for name in sorted(called):
        if name not in defined:
            problems.append(f"调用了未定义的脚本: {name}")

    # 9) 事件引用是否存在
    ev_ids = set(re.findall(r"\bid = (BRG_ordnung\.\d+|BRGX_oc\.\d+)", ev))
    for m in re.finditer(r"country_event = \{ id = (BRG_ordnung\.\d+|BRGX_oc\.\d+)", all_text):
        if m.group(1) not in ev_ids:
            problems.append(f"引用了不存在的事件: {m.group(1)}")

    for p in sorted(set(problems)):
        print(p)
    print(f"problems={len(set(problems))}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
