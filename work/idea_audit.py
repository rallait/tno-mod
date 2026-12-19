#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全包 idea 图标审计：picture 是否存在、引用是否自洽。"""
import os
import re
import sys
import json
from collections import defaultdict, OrderedDict

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
MODULES = ["tno_ordensstaat_ext", "BRGX_Global_Plan", "brg_ordnung",
           "brg_ordnung_legacy_hide", "BRGX_Epilogue", "BRGX_GER_Intervention",
           "BRGX_Cheat"]


def strip_comments(t):
    return "\n".join(l.split("#")[0] for l in t.splitlines())


def block(text, idx):
    depth = 0
    for j in range(idx, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[idx:j + 1]
    return text[idx:]


ideas = []          # (module, file, line, id, picture or None)
for mod in MODULES:
    base = os.path.join(ROOT, mod, "common", "ideas")
    if not os.path.isdir(base):
        continue
    for fn in sorted(os.listdir(base)):
        if not fn.endswith(".txt"):
            continue
        p = os.path.join(base, fn)
        raw = open(p, encoding="utf-8-sig", errors="replace").read()
        txt = strip_comments(raw)
        # 逐个 idea 块：country = { <id> = { ... } }
        for m in re.finditer(r"(?m)^\t\t([A-Za-z0-9_]+)\s*=\s*\{", txt):
            iid = m.group(1)
            blk = block(txt, txt.index("{", m.end() - 1))
            pic = re.search(r"picture\s*=\s*([A-Za-z0-9_]+)", blk)
            line = txt.count("\n", 0, m.start()) + 1
            ideas.append((mod, fn, line, iid, pic.group(1) if pic else None))

# 我们自己的 gfx
own_gfx = set()
for dp, _dn, fns in os.walk(ROOT):
    for fn in fns:
        if fn.endswith(".gfx"):
            t = open(os.path.join(dp, fn), encoding="utf-8-sig", errors="replace").read()
            own_gfx |= set(re.findall(r'name\s*=\s*"([^"]+)"', t))

print("== idea 总数:", len(ideas))
print("== 本包自带 gfx 精灵数:", len(own_gfx))

missing = [x for x in ideas if not x[4]]
print("== 缺 picture 的 idea:", len(missing))
for x in missing:
    print("   ", x[0], x[1], "L%d" % x[2], x[3])

by_mod = defaultdict(list)
for x in ideas:
    by_mod[x[0]].append(x)
print("== 分模块 idea 数:")
for mod in MODULES:
    if by_mod[mod]:
        pics = {x[4] for x in by_mod[mod]}
        print("   %-24s %3d 个 idea / %2d 个不同图标" % (mod, len(by_mod[mod]), len(pics)))

# picture -> 使用者
use = defaultdict(list)
for x in ideas:
    if x[4]:
        use[x[4]].append(x)

print("\n== 图标对照表（picture -> 使用次数 / 模块 / 是否本包自带）")
print("%-34s %4s  %-46s %s" % ("picture", "次数", "使用模块", "来源判定"))
rows = []
for pic in sorted(use):
    mods = sorted({x[0] for x in use[pic]})
    own = pic in own_gfx
    src = "本包自带" if own else "TNO 侧（需 GCW 源码核对）"
    rows.append({"picture": pic, "count": len(use[pic]), "modules": mods, "own": own})
    print("%-34s %4d  %-46s %s" % (pic, len(use[pic]), ",".join(m[:12] for m in mods), src))

print("\n== 汇总: 不同图标 %d 个，其中本包自带 %d 个，待 TNO 核对 %d 个"
      % (len(rows), sum(1 for r in rows if r["own"]), sum(1 for r in rows if not r["own"])))

json.dump({"ideas": len(ideas), "missing": missing,
           "rows": rows, "own_gfx": sorted(own_gfx),
           "by_mod": {k: len(v) for k, v in by_mod.items()}},
          open("report/idea_audit.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
