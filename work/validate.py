#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BRG_Success_Pack 静态校验：结构 / ID / 引用 / loc / 违禁词。
不修改任何文件，只读 + 输出 JSON 与文本报告。
"""
import json
import os
import re
import sys
from collections import defaultdict

ROOT = sys.argv[1] if len(sys.argv) > 1 else "extract"
MODULES = ["tno_ordensstaat_ext", "BRGX_Global_Plan", "brg_ordnung",
           "brg_ordnung_legacy_hide", "BRGX_Epilogue", "BRGX_GER_Intervention",
           "BRGX_Cheat"]

TOKEN_RE = re.compile(r'[{}]|"[^"]*"|[^\s{}=]+|=')
KEYWORD_SKIP = {"yes", "no"}


def read_text(path):
    with open(path, "rb") as f:
        raw = f.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    if bom:
        raw = raw[3:]
    return raw.decode("utf-8", errors="replace"), bom, raw


def strip_comments(text):
    out = []
    for line in text.splitlines():
        # remove # comments (brg scripts never use '#' inside quoted loc here)
        i = line.find("#")
        if i >= 0:
            line = line[:i]
        out.append(line)
    return "\n".join(out)


class Node:
    __slots__ = ("name", "value", "children", "line", "file", "module")

    def __init__(self, name, value, line, file, module):
        self.name = name
        self.value = value
        self.children = []
        self.line = line
        self.file = file
        self.module = module

    def get(self, name):
        for c in self.children:
            if c.name == name:
                return c
        return None

    def all(self, name):
        return [c for c in self.children if c.name == name]


def parse_script(text, path, module):
    """Return (root_children, errors)."""
    toks = []
    for m in TOKEN_RE.finditer(text):
        t = m.start()
        line = text.count("\n", 0, t) + 1
        toks.append((m.group(0), line))
    root = Node("<root>", None, 0, path, module)
    stack = [root]
    errors = []
    i = 0
    n = len(toks)
    while i < n:
        tok, line = toks[i]
        if tok == "{":
            errors.append((line, "unexpected '{'"))
            i += 1
            continue
        if tok == "}":
            if len(stack) <= 1:
                errors.append((line, "unbalanced '}'"))
            else:
                stack.pop()
            i += 1
            continue
        if i + 1 < n and toks[i + 1][0] == "=":
            name = tok
            if i + 2 >= n:
                break
            nxt, nline = toks[i + 2]
            if nxt == "{":
                node = Node(name, None, line, path, module)
                stack[-1].children.append(node)
                stack.append(node)
                i += 3
                continue
            # quoted or bare value
            node = Node(name, nxt.strip('"'), line, path, module)
            stack[-1].children.append(node)
            i += 3
            continue
        i += 1
    if len(stack) > 1:
        errors.append((n, "unclosed '{' depth=%d" % (len(stack) - 1)))
    return root.children, errors


def walk(node):
    yield node
    for c in node.children:
        yield from walk(c)


def collect():
    data = {}
    parse_errors = []
    files = []
    for mod in MODULES:
        mod_dir = os.path.join(ROOT, mod)
        for dirpath, _dirnames, filenames in os.walk(mod_dir):
            for fn in sorted(filenames):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, ROOT)
                files.append(rel)
                if fn.endswith(".txt"):
                    text, bom, raw = read_text(full)
                    clean = strip_comments(text)
                    nodes, errs = parse_script(clean, rel, mod)
                    for line, msg in errs:
                        parse_errors.append({"file": rel, "line": line, "msg": msg})
                    data[rel] = nodes
    return data, files, parse_errors


# ---------------------------------------------------------------- id 提取

RE_NS = re.compile(r"add_namespace\s*=\s*([A-Za-z0-9_]+)")


def extract_ids(data):
    ids = defaultdict(list)     # kind -> [(id, file, line, module)]
    ns = defaultdict(set)        # module -> namespaces
    for rel, nodes in data.items():
        mod = rel.split(os.sep)[0]
        with open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
            raw = f.read()
        for m in RE_NS.finditer(raw):
            ns[mod].add(m.group(1))

    for rel, nodes in data.items():
        mod = rel.split(os.sep)[0]
        parts = rel.replace(os.sep, "/").split("/")
        # --- focus
        for n in nodes:
            if n.name == "focus_tree":
                for f in n.all("focus"):
                    fid = f.get("id")
                    if fid:
                        ids["focus"].append((fid.value, rel, fid.line, mod))
        # --- events (country_event / news_event + namespace)
        for n in nodes:
            if n.name in ("country_event", "news_event"):
                eid = n.get("id")
                if eid:
                    ids["event"].append((eid.value, rel, n.line, mod))
        # --- decisions: file is common/decisions/*.txt -> top-level NAME = { ... }
        if "/common/decisions/" in "/" + rel.replace(os.sep, "/") and "categories" not in rel:
            for cat in nodes:
                if cat.name in ("ideas",):
                    continue
                for d in cat.children:
                    ids["decision"].append((d.name, rel, d.line, mod))
        # --- decision categories
        if "/common/decisions/categories/" in "/" + rel.replace(os.sep, "/"):
            for cat in nodes:
                ids["decision_category"].append((cat.name, rel, cat.line, mod))
        # --- ideas
        for n in nodes:
            if n.name == "ideas":
                for grp in n.children:
                    for idea in grp.children:
                        ids["idea"].append((idea.name, rel, idea.line, mod))
        # --- scripted effects / triggers
        if "/common/scripted_effects/" in "/" + rel.replace(os.sep, "/"):
            for n in nodes:
                ids["scripted_effect"].append((n.name, rel, n.line, mod))
        if "/common/scripted_triggers/" in "/" + rel.replace(os.sep, "/"):
            for n in nodes:
                ids["scripted_trigger"].append((n.name, rel, n.line, mod))
        # --- opinion modifiers
        if "/common/opinion_modifiers/" in "/" + rel.replace(os.sep, "/"):
            for n in nodes:
                # 顶层 opinion_modifiers = { ... } 只是容器，展开后才是真正的 id
                if n.name == "opinion_modifiers":
                    for om in n.children:
                        ids["opinion"].append((om.name, rel, om.line, mod))
                else:
                    ids["opinion"].append((n.name, rel, n.line, mod))
    return ids, ns


# ---------------------------------------------------------------- loc

LOC_LINE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*$')


def load_loc():
    loc = {"english": {}, "simp_chinese": {}}
    meta = {"english": {}, "simp_chinese": {}}
    bomcrlf = []
    for lang in ("english", "simp_chinese"):
        base = os.path.join(ROOT, "localisation", lang)
        found = False
        for mod in MODULES:
            d = os.path.join(ROOT, mod, "localisation", lang)
            if not os.path.isdir(d):
                continue
            found = True
            for fn in sorted(os.listdir(d)):
                if not fn.endswith(".yml"):
                    continue
                full = os.path.join(d, fn)
                text, bom, raw = read_text(full)
                crlf = raw.count(b"\r\n")
                hdr_ok = text.lstrip().startswith("l_" + lang + ":")
                bomcrlf.append({
                    "file": os.path.relpath(full, ROOT), "bom": bom,
                    "crlf": crlf, "header_ok": hdr_ok,
                })
                for line in text.splitlines():
                    m = LOC_LINE.match(line)
                    if m:
                        loc[lang][m.group(1)] = m.group(2)
        if not found:
            pass
    return loc, bomcrlf


# ---------------------------------------------------------------- checks

def check_structure():
    out = []
    for mod in MODULES:
        moddir = os.path.join(ROOT, mod)
        dotmod = os.path.join(ROOT, mod + ".mod")
        desc = os.path.join(moddir, "descriptor.mod")
        rec = {"module": mod, "folder": os.path.isdir(moddir),
               "dotmod": os.path.isfile(dotmod), "descriptor": os.path.isfile(desc)}
        # top-level nesting check
        rec["files_at_root"] = sorted(os.listdir(moddir)) if os.path.isdir(moddir) else []
        if os.path.isfile(dotmod):
            txt, _b, _r = read_text(dotmod)
            rec["dotmod_path"] = re.search(r'path\s*=\s*"([^"]*)"', txt)
            rec["dotmod_path"] = rec["dotmod_path"].group(1) if rec["dotmod_path"] else None
            rec["dotmod_supported"] = re.search(r'supported_version\s*=\s*"([^"]*)"', txt).group(1) \
                if re.search(r'supported_version\s*=\s*"([^"]*)"', txt) else None
            rec["dotmod_deps"] = re.findall(r'dependencies\s*=\s*\{([^}]*)\}', txt, re.S)
            rec["dotmod_deps"] = [x.strip().replace("\n", " ").replace("\t", "") for x in rec["dotmod_deps"]]
            rec["dotmod_replace_path"] = "replace_path" in txt
        if os.path.isfile(desc):
            txt, _b, _r = read_text(desc)
            rec["desc_path"] = bool(re.search(r'path\s*=', txt))
            rec["desc_supported"] = re.search(r'supported_version\s*=\s*"([^"]*)"', txt).group(1) \
                if re.search(r'supported_version\s*=\s*"([^"]*)"', txt) else None
            rec["desc_replace_path"] = "replace_path" in txt
        # any replace_path anywhere in mod folder
        rec["replace_path_in_tree"] = []
        for dirpath, _dn, fns in os.walk(moddir):
            for fn in fns:
                if fn.endswith(".txt"):
                    p = os.path.join(dirpath, fn)
                    t, _b, _r = read_text(p)
                    if "replace_path" in t:
                        rec["replace_path_in_tree"].append(os.path.relpath(p, ROOT))
        out.append(rec)
    return out


def check_if_limits(data):
    bad = []
    for rel, nodes in data.items():
        for n in nodes:
            for node in walk(n):
                if node.name in ("if", "else_if", "else"):
                    if node.name == "else":
                        continue
                    if node.get("limit") is None:
                        bad.append({"file": rel, "line": node.line, "node": node.name})
    return bad


def main():
    data, files, parse_errors = collect()
    ids, ns = extract_ids(data)
    loc, locmeta = load_loc()

    report = {"files": files, "parse_errors": parse_errors,
              "counts": {k: len(v) for k, v in ids.items()}}

    # duplicate ids per kind across modules
    dups = {}
    for kind, items in ids.items():
        seen = defaultdict(list)
        for _id, rel, line, mod in items:
            seen[_id].append((rel, line, mod))
        d = {k: v for k, v in seen.items() if len(v) > 1}
        if d:
            dups[kind] = d
    report["duplicate_ids"] = dups

    # id collisions with TNO core prefix check (naive: BRG_ / BRGX_ prefix ownership)
    # --- loc coverage
    def has(key):
        return key in loc["simp_chinese"] or key in loc["english"]

    missing = defaultdict(list)
    for rel, nodes in data.items():
        mod = rel.split(os.sep)[0]
        for n in nodes:
            if n.name in ("country_event", "news_event"):
                eid = n.get("id")
                if not eid:
                    continue
                e = eid.value
                # title / desc
                for field in ("title", "desc"):
                    vals = n.all(field)
                    for v in vals:
                        if v.value and not v.children:
                            if not (has(v.value) or has(e + "." + field[0]) or has(e + "." + field[0] + "esc")):
                                missing[mod].append((rel, v.line, field, v.value))
                for opt in n.all("option"):
                    nm = opt.get("name")
                    if nm and nm.value and not has(nm.value):
                        missing[mod].append((rel, nm.line, "option_name", nm.value))
                    for cet in opt.all("custom_effect_tooltip"):
                        if cet.value and not has(cet.value):
                            missing[mod].append((rel, cet.line, "tooltip", cet.value))
            if n.name == "focus_tree":
                for f in n.all("focus"):
                    fid = f.get("id")
                    if not fid:
                        continue
                    if not has(fid.value):
                        missing[mod].append((rel, fid.line, "focus_name", fid.value))
                    if not has(fid.value + "_desc"):
                        missing[mod].append((rel, fid.line, "focus_desc", fid.value + "_desc"))
    # decisions / categories / ideas / custom_cost_text
    for rel, nodes in data.items():
        mod = rel.split(os.sep)[0]
        rp = "/" + rel.replace(os.sep, "/")
        if "/common/decisions/categories/" in rp:
            for cat in nodes:
                if not has(cat.name):
                    missing[mod].append((rel, cat.line, "category_name", cat.name))
        elif "/common/decisions/" in rp:
            for cat in nodes:
                for d in cat.children:
                    if not has(d.name):
                        missing[mod].append((rel, d.line, "decision_name", d.name))
                    if not has(d.name + "_desc"):
                        missing[mod].append((rel, d.line, "decision_desc", d.name + "_desc"))
                    for cct in d.all("custom_cost_text"):
                        if cct.value and not has(cct.value):
                            missing[mod].append((rel, cct.line, "custom_cost_text", cct.value))
        if "/common/ideas/" in rp:
            for n in nodes:
                if n.name == "ideas":
                    for grp in n.children:
                        for idea in grp.children:
                            if not has(idea.name):
                                missing[mod].append((rel, idea.line, "idea_name", idea.name))
        if "/common/scripted_effects/" in rp:
            for n in nodes:
                for cet in n.all("custom_effect_tooltip"):
                    if cet.value and not has(cet.value):
                        missing[mod].append((rel, cet.line, "tooltip", cet.value))
    report["missing_loc"] = {k: v for k, v in missing.items()}

    report["loc_meta"] = locmeta
    report["loc_key_counts"] = {k: len(v) for k, v in loc.items()}
    # loc keys in EN but not SC and vice versa for our namespaces
    en, sc = set(loc["english"]), set(loc["simp_chinese"])
    report["loc_en_only"] = sorted(en - sc)
    report["loc_sc_only"] = sorted(sc - en)
    report["namespaces"] = {k: sorted(v) for k, v in ns.items()}
    report["if_without_limit"] = check_if_limits(data)
    report["structure"] = check_structure()

    with open("report/raw_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    # console summary
    print("== files:", len(files))
    print("== parse errors:", len(parse_errors))
    for e in parse_errors:
        print("   ", e)
    print("== counts:", json.dumps(report["counts"], ensure_ascii=False))
    print("== duplicate id kinds:", list(dups.keys()))
    for k, v in dups.items():
        for i, occ in v.items():
            print("   DUP", k, i, occ)
    print("== namespaces:", json.dumps(report["namespaces"], ensure_ascii=False))
    print("== loc keys en/sc:", report["loc_key_counts"])
    print("== loc en_only:", len(report["loc_en_only"]), report["loc_en_only"][:20])
    print("== loc sc_only:", len(report["loc_sc_only"]), report["loc_sc_only"][:20])
    tot_missing = sum(len(v) for v in missing.values())
    print("== missing loc total:", tot_missing)
    for m, items in missing.items():
        print("   --", m, len(items))
        seen = set()
        for it in items:
            key = (it[2], it[3])
            if key in seen:
                continue
            seen.add(key)
            print("      %-18s %-40s %s" % (it[2], it[3], it[0] + ":" + str(it[1])))
    print("== if without limit:", len(report["if_without_limit"]))
    for b in report["if_without_limit"][:20]:
        print("   ", b)
    print("== BOM/CRLF/loc header issues:")
    for m in locmeta:
        if not m["bom"] or m["crlf"] or not m["header_ok"]:
            print("   ", m)
    print("== structure:")
    for s in report["structure"]:
        print("   ", json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
