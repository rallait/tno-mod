#!/usr/bin/env python3
# Static validation for BRGX_GER_Intervention against the extracted TNO tree.
import os, re, sys, glob

MOD = "/workspace/tno-mod-a8iy5r4y/BRGX_GER_Intervention"
TNO = "/workspace/tno-mod-a8iy5r4y/research/tno"
errors, warns = [], []

def read(p):
    with open(p, encoding="utf-8-sig") as f:
        return f.read()

def strip_comments(s):
    out, i, n, instr = [], 0, len(s), False
    while i < n:
        c = s[i]
        if instr:
            out.append(c)
            if c == '"' and (i == 0 or s[i-1] != "\\"):
                instr = False
            i += 1
            continue
        if c == '"':
            instr = True; out.append(c); i += 1; continue
        if c == "#":
            while i < n and s[i] != "\n":
                i += 1
            continue
        out.append(c); i += 1
    return "".join(out)

files = []
for root, _, fs in os.walk(MOD):
    for f in fs:
        if f.endswith(".txt") or f.endswith(".mod"):
            files.append(os.path.join(root, f))

# 1. brace balance + stray tokens
for p in files:
    s = strip_comments(read(p))
    ob, cb, instr, bad = 0, 0, False, False
    for c in s:
        if c == '"':
            instr = not instr
        elif not instr:
            if c == "{": ob += 1
            elif c == "}":
                cb += 1
                if cb > ob: bad = True
    if ob != cb or bad:
        errors.append(f"BRACE {p}: open={ob} close={cb}")

# 2. collect defined ids
decisions = {}
for p in glob.glob(MOD + "/common/decisions/**/*.txt", recursive=True):
    body = strip_comments(read(p))
    for m in re.finditer(r"^\t(BRGX_[A-Za-z0-9_]+) = \{", body, re.M):
        decisions[m.group(1)] = p
ideas = {}
for p in glob.glob(MOD + "/common/ideas/*.txt"):
    body = strip_comments(read(p))
    for m in re.finditer(r"^\t\t(BRGX_[A-Za-z0-9_]+) = \{", body, re.M):
        ideas[m.group(1)] = p
events = {}
for p in glob.glob(MOD + "/events/*.txt"):
    body = strip_comments(read(p))
    for m in re.finditer(r"id = (BRGX_gcw\.\d+)", body):
        events[m.group(1)] = p

# 3. duplicates inside mod
def dups(items, label):
    seen = {}
    for k, v in items.items():
        seen.setdefault(k, []).append(v)
    for k, v in seen.items():
        if len(v) > 1:
            errors.append(f"DUP {label} {k}: {v}")
dups(decisions, "decision")
dups(ideas, "idea")
dups(events, "event")

# 4. collisions with TNO
tno_all = ""
for p in glob.glob(TNO + "/common/**/*.txt", recursive=True) + glob.glob(TNO + "/events/**/*.txt", recursive=True):
    tno_all += "\n" + read(p)
for k in list(decisions) + list(ideas):
    if re.search(r"(?<![A-Za-z0-9_])" + re.escape(k) + r"(?![A-Za-z0-9_])", tno_all):
        errors.append(f"COLLIDE with TNO: {k}")
for k in events:
    if re.search(r"id = " + re.escape(k) + r"\b", tno_all):
        errors.append(f"COLLIDE event id with TNO: {k}")

# 5. events referenced vs defined
refs = set(re.findall(r"country_event = \{\s*id = (BRGX_gcw\.\d+)", tno_all and strip_comments(open(MOD + '/events/BRGX_germany_intervention.txt', encoding='utf-8-sig').read()))) 
mod_all = ""
for p in files:
    mod_all += "\n" + strip_comments(read(p))
refs = set(re.findall(r"id = (BRGX_gcw\.\d+)", mod_all))
for r in refs:
    if r not in events:
        errors.append(f"MISSING event id {r}")

# 6. ideas referenced in effects exist
for r in set(re.findall(r"idea = (BRGX_[A-Za-z0-9_]+)", mod_all)) | set(re.findall(r"add_ideas = \{\s*(BRGX_[A-Za-z0-9_]+)", mod_all)):
    if r not in ideas:
        errors.append(f"MISSING idea {r}")
for r in set(re.findall(r"^\t\t\t\t(BRGX_[A-Za-z0-9_]+)$", mod_all, re.M)):
    pass
# ideas added via block (multi-line add_ideas)
for blk in re.findall(r"add_ideas = \{([^}]*)\}", mod_all):
    for tok in blk.split():
        if tok.startswith("BRGX_") and tok not in ideas:
            errors.append(f"MISSING idea (block) {tok}")

# 7. scripted effects/triggers referenced exist in mod or TNO
def defined_names(root, sub):
    names = set()
    for p in glob.glob(os.path.join(root, sub, "**/*.txt"), recursive=True):
        body = strip_comments(read(p))
        for m in re.finditer(r"^([A-Za-z0-9_]+) = \{", body, re.M):
            names.add(m.group(1))
    return names
mod_eff = defined_names(MOD, "common/scripted_effects")
mod_trg = defined_names(MOD, "common/scripted_triggers")
tno_eff = defined_names(TNO, "common/scripted_effects")
tno_trg = defined_names(TNO, "common/scripted_triggers")
for tok in re.findall(r"([A-Za-z0-9_]+) = yes", mod_all):
    if tok.startswith("BRGX_") and tok not in mod_eff and tok not in mod_trg:
        errors.append(f"UNKNOWN scripted effect/trigger {tok} = yes")
for tok in re.findall(r"\b(TNO_[A-Za-z0-9_]+) = yes", mod_all):
    if tok not in tno_eff and tok not in tno_trg:
        errors.append(f"UNKNOWN TNO effect {tok}")

# 8. external TNO ids we depend on
deps = {
    "flags": ["german_civil_war", "german_civil_war_end", "BRG_GCW_advisor_level_1_flag",
              "BRG_GCW_advisor_level_2_flag", "BRG_GCW_advisor_level_3_flag"],
    "focuses": ["BRG_the_call_to_arms"],
    "ideas": ["GCW_hidden_debuff_1", "GCW_hidden_debuff_2", "GCW_hidden_debuff_3",
              "GCW_too_late_TOO_LATE"],
}
for f in deps["flags"]:
    if f not in tno_all and f not in mod_all:
        errors.append(f"MISSING TNO flag {f}")
for f in deps["focuses"]:
    if "id = " + f not in tno_all:
        errors.append(f"MISSING TNO focus {f}")
for f in deps["ideas"]:
    if "\t\t" + f + " = {" not in tno_all:
        errors.append(f"MISSING TNO idea {f}")

# 8b. focus trees
mod_trees = set()
for p in glob.glob(MOD + "/common/national_focus/*.txt"):
    body = strip_comments(read(p))
    for m in re.finditer(r"^\s*focus_tree = \{\s*\n\s*id = ([A-Za-z0-9_]+)", body, re.M):
        mod_trees.add(m.group(1))
    for m in re.finditer(r"^\tshared_focus = ([A-Za-z0-9_]+)$", body, re.M):
        if ("id = " + m.group(1)) not in tno_all:
            errors.append(f"UNKNOWN shared_focus {m.group(1)}")
for t in mod_trees:
    if re.search(r"^\tid = " + re.escape(t) + r"$", tno_all, re.M):
        errors.append(f"COLLIDE focus_tree with TNO: {t}")
for t in set(re.findall(r"load_focus_tree = ([A-Za-z0-9_]+)", mod_all)):
    if t not in mod_trees and ("id = " + t) not in tno_all:
        errors.append(f"UNKNOWN load_focus_tree {t}")

# 9. gfx references
gfx = ""
for p in glob.glob(TNO + "/interface/**/*.gfx", recursive=True):
    gfx += read(p)
for g in set(re.findall(r"picture = (GFX_[A-Za-z0-9_]+)", mod_all)) | set(re.findall(r"icon = (GFX_[A-Za-z0-9_]+)", mod_all)):
    if "name = \"" + g + "\"" not in gfx and "name = " + g not in gfx:
        errors.append(f"MISSING gfx sprite {g}")
idea_body = strip_comments(read(MOD + "/common/ideas/BRGX_germany_intervention_ideas.txt"))
for g in set(re.findall(r"picture = ([A-Z][A-Za-z0-9_]+)\n", idea_body)):
    if "name = \"GFX_idea_" + g + "\"" not in gfx:
        errors.append(f"MISSING idea picture GFX_idea_{g}")

# 10. equipment types
equip = set()
for p in glob.glob(TNO + "/common/units/equipment/*.txt"):
    body = strip_comments(read(p))
    for m in re.finditer(r"^\t([A-Za-z0-9_]+) = \{", body, re.M):
        equip.add(m.group(1))
for blk in re.findall(r"(?:add_equipment_to_stockpile|send_equipment) = \{([^}]*)\}", mod_all):
    for e in re.findall(r"\btype = ([a-z_0-9]+)", blk):
        if e not in equip:
            errors.append(f"UNKNOWN equipment type {e}")

# 10b. Heydrich focus tree (v1.3)
tree_p = MOD + "/common/national_focus/BRGX_HGR_civil_war_tree.txt"
tree = strip_comments(read(tree_p))
tno_shared = read(TNO + "/common/national_focus/TNO_Germany_Heydrich_Shared.txt")
shared_ids, shared_coords = set(), {}
for b in re.findall(r"^shared_focus = \{\n(.*?)\n\}", tno_shared, re.M | re.S):
    m = re.search(r"^\tid = (\w+)", b, re.M)
    if not m:
        continue
    fid = m.group(1)
    shared_ids.add(fid)
    x = re.search(r"^\tx = (\d+)", b, re.M)
    y = re.search(r"^\ty = (\d+)", b, re.M)
    if x and y:
        shared_coords[(int(x.group(1)), int(y.group(1)))] = fid
if not shared_ids:
    errors.append("could not parse TNO shared focuses")
for ref in set(re.findall(r"^\tshared_focus = (\w+)", tree, re.M)):
    if ref not in shared_ids:
        errors.append(f"UNKNOWN shared_focus {ref} in BRGX tree")
our_focus = {}
for b in re.findall(r"\tfocus = \{\n(.*?)\n\t\}", tree, re.S):
    m = re.search(r"^\t\tid = (\w+)", b, re.M)
    x = re.search(r"^\t\tx = (\d+)", b, re.M)
    y = re.search(r"^\t\ty = (\d+)", b, re.M)
    if not (m and x and y):
        errors.append("malformed focus block in BRGX tree")
        continue
    our_focus[m.group(1)] = (int(x.group(1)), int(y.group(1)), re.findall(r"focus = (\w+)", b))
for fid, (x, y, pre) in our_focus.items():
    if not fid.startswith("BRGX_HGR_"):
        errors.append(f"focus {fid} does not use the BRGX_HGR_ prefix")
    for p in pre:
        if p not in shared_ids and p not in our_focus:
            errors.append(f"focus {fid} has unknown prerequisite {p}")
    if (x, y) in shared_coords:
        errors.append(f"focus {fid} overlaps TNO focus {shared_coords[(x, y)]} at {x},{y}")
    for other, (ox, oy, _) in our_focus.items():
        if other != fid and (ox, oy) == (x, y):
            errors.append(f"focus {fid} overlaps our focus {other} at {x},{y}")
focus_loc_keys = set()
for fid in our_focus:
    focus_loc_keys.add(fid)
    focus_loc_keys.add(fid + "_desc")
for t in re.findall(r"^\tfocus_tree = \{\n\tid = (\w+)", tree, re.M):
    if t in tno_shared or ("id = " + t) in read(TNO + "/common/national_focus/TNO_Germany_Base.txt"):
        errors.append(f"focus_tree id {t} collides with TNO")

# 11. localisation coverage
loc = {}
for lang, p in (("en", MOD + "/localisation/english/BRGX_germany_intervention_l_english.yml"),
                ("zh", MOD + "/localisation/simp_chinese/BRGX_germany_intervention_l_simp_chinese.yml")):
    keys = set(re.findall(r"^ ([A-Za-z0-9_.\-]+):\d", read(p), re.M))
    loc[lang] = keys
if loc["en"] != loc["zh"]:
    errors.append("LOC mismatch en-only=%s zh-only=%s" % (loc["en"] - loc["zh"], loc["zh"] - loc["en"]))

needed = set()
needed.update(focus_loc_keys)
for d in decisions:
    needed.add(d); needed.add(d + "_desc")
for i in ideas:
    needed.add(i); needed.add(i + "_desc")
ev_body = strip_comments(read(MOD + "/events/BRGX_germany_intervention.txt"))
for e in events:
    needed.add(f"{e}.a")
    if re.search(r"^\ttitle = " + re.escape(e) + r"\.t$", ev_body, re.M):
        needed.add(f"{e}.t")
    if re.search(r"^\tdesc = " + re.escape(e) + r"\.d$", ev_body, re.M):
        needed.add(f"{e}.d")
for extra in ("BRGX_germany_intervention_category", "BRGX_germany_intervention_category_desc",
              "BRGX_germany_backed", "BRGX_germany_grateful", "BRGX_germany_resentful"):
    needed.add(extra)
for ev in events:
    pass
missing = sorted(k for k in needed if k not in loc["en"])
for k in missing:
    errors.append(f"MISSING loc key {k}")
unused = sorted(k for k in loc["en"] if k not in needed and not k.startswith("BRGX_germany_intervention_category"))
for k in unused:
    warns.append(f"unused loc key {k}")

# 12. event option names referenced as keys exist (custom titles/descs variants)
for k in re.findall(r"text = ([A-Za-z0-9_.]+)", mod_all):
    if k.startswith("BRGX_"):
        if k not in loc["en"]:
            errors.append(f"MISSING loc key (text=) {k}")
        else:
            needed.add(k)

# 13. flag read/write closure
setf = set(re.findall(r"set_country_flag = ([A-Za-z0-9_]+)", mod_all))
clrf = set(re.findall(r"clr_country_flag = ([A-Za-z0-9_]+)", mod_all))
hasf = set(re.findall(r"has_country_flag = ([A-Za-z0-9_]+)", mod_all))
for f in sorted(hasf - setf - clrf):
    if not f.startswith(("BRG_", "GER_", "HGR_")):
        warns.append(f"flag read but never written in mod: {f}")
for f in sorted(setf - hasf):
    warns.append(f"flag written but never read in mod: {f}")

# 14. decision category membership
cats = strip_comments(read(MOD + "/common/decisions/categories/BRGX_germany_intervention_categories.txt"))
if "BRGX_germany_intervention_category = {" not in cats:
    errors.append("missing decision category")
blog = strip_comments(read(MOD + "/common/decisions/BRGX_germany_intervention_decisions.txt"))
if not blog.strip().startswith("BRGX_germany_intervention_category = {"):
    errors.append("decisions file does not open the category block")

print("files:", len(files), "| decisions:", len(decisions), "| ideas:", len(ideas), "| events:", len(events))
print("loc en:", len(loc["en"]), "zh:", len(loc["zh"]))
for w in warns:
    print("WARN:", w)
for e in errors:
    print("ERROR:", e)
print("RESULT:", "FAIL" if errors else "PASS")
sys.exit(1 if errors else 0)
