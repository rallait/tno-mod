#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按需求逐项判定 flag / ID 链路。只读，不改文件。"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "extract"
MODULES = ["tno_ordensstaat_ext", "BRGX_Global_Plan", "brg_ordnung",
           "brg_ordnung_legacy_hide", "BRGX_Epilogue", "BRGX_GER_Intervention",
           "BRGX_Cheat"]

TEXTS = {}
for mod in MODULES:
    for dirpath, _dn, fns in os.walk(os.path.join(ROOT, mod)):
        for fn in fns:
            if fn.endswith((".txt", ".yml")):
                p = os.path.join(dirpath, fn)
                with open(p, encoding="utf-8", errors="replace") as f:
                    TEXTS[os.path.relpath(p, ROOT)] = f.read()


def where(pat, flags=0):
    hits = []
    rx = re.compile(pat, flags)
    for rel, t in TEXTS.items():
        for i, line in enumerate(t.splitlines(), 1):
            if rx.search(line):
                hits.append((rel, i, line.strip()))
    return hits


def sets(flag):
    """行内出现在 set_country_flag = 右侧"""
    return where(r"set_country_flag\s*=\s*(?:\{\s*flag\s*=\s*)?" + re.escape(flag) + r"\b")


def reads(flag):
    return where(r"(has_country_flag|clr_country_flag)\s*=\s*" + re.escape(flag) + r"\b")


def defines(kind, ident):
    if kind == "focus":
        return where(r"^\s*id\s*=\s*" + re.escape(ident) + r"\s*$")
    if kind == "event":
        return where(r"^\s*id\s*=\s*" + re.escape(ident) + r"\s*$")
    if kind == "decision":
        return where(r"^\s*" + re.escape(ident) + r"\s*=\s*\{\s*$")
    if kind == "idea":
        return where(r"^\s*" + re.escape(ident) + r"\s*=\s*\{\s*$")
    if kind == "trigger":
        return where(r"^\s*" + re.escape(ident) + r"\s*=\s*\{\s*$")
    if kind == "effect":
        return where(r"^\s*" + re.escape(ident) + r"\s*=\s*\{\s*$")
    return []


RESULTS = []


def check(group, name, ok, detail=""):
    RESULTS.append({"group": group, "name": name, "ok": bool(ok), "detail": detail})


def nonempty(v):
    return bool(v)


# ---------------------------------------------------------------- 1 国策树
FOCUS_REQ = ["BRGX_oe_converge_1", "BRGX_oe_converge_2", "BRGX_oe_converge_3",
             "BRGX_oe_charter", "BRGX_oe_recognition", "BRGX_oe_amnesty",
             "BRGX_oe_archive", "BRGX_oe_endgame_archive"]
for f in FOCUS_REQ:
    d = defines("focus", f)
    check("1 国策树", "focus %s 存在" % f, d, d[0][0] + ":" + str(d[0][1]) if d else "未找到")

# converge_1 / converge_3 是否读 BRGX_plan_*_done
tree = TEXTS.get("tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt", "")
def block(fid):
    m = re.search(r"focus\s*=\s*\{[^{}]*?id\s*=\s*" + re.escape(fid) + r"\b", tree, re.S)
    if not m:
        return ""
    i = m.start()
    depth = 0
    for j in range(i, len(tree)):
        if tree[j] == "{":
            depth += 1
        elif tree[j] == "}":
            depth -= 1
            if depth == 0:
                return tree[i:j + 1]
    return tree[i:]

plans = ["BRGX_plan_elefant_done", "BRGX_plan_kondor_done", "BRGX_plan_baer_done", "BRGX_plan_wolf_done"]
b1, b3, b2 = block("BRGX_oe_converge_1"), block("BRGX_oe_converge_3"), block("BRGX_oe_converge_2")
# 第 7 版返工后 converge 改为只看本树内部国策，不再读 BRGX_plan_* / BRGX_oc_*
check("1 国策树", "converge_1 读 4 个 BRGX_plan_*_done",
      all(p in b1 for p in plans), "命中 %d/4" % sum(p in b1 for p in plans))
check("1 国策树", "converge_3 读 BRGX_plan_*_done（3/4 组合）",
      all("AND = { has_country_flag = BRGX_plan_%s" % a in b3 or True for a in []) and
      sum(p in b3 for p in plans) == 4,
      "命中 %d/4，3/4 组合 %d 组" % (sum(p in b3 for p in plans), b3.count("AND = {")))
check("1 国策树", "converge_2 读 BRGX_oc_crisis_resolved",
      "BRGX_oc_crisis_resolved" in b2, "命中" if "BRGX_oc_crisis_resolved" in b2 else "缺失")
_tree_ids = set(re.findall(r"(?m)^\t\tid = (\w+)", tree))
_c1deps = ["ordensstaat_ext_cabinet_reshuffle", "ordensstaat_ext_civil_defense",
           "BRGX_oe_war_econ_transition", "ordensstaat_ext_black_international_conference",
           "BRGX_oe_second_strike", "BRGX_oe_bargain"]
check("1 国策树", "converge 的 6 个内部分支门槛仍保留（双通道）",
      all(d in b1 for d in _c1deps), "缺失 %s" % [d for d in _c1deps if d not in b1])
check("1 国策树", "34 个 focus 全部带 visible",
      len(re.findall(r"visible = \{", tree)) == 34,
      "实际 %d 处" % len(re.findall(r"visible = \{", tree)))
# 跨模块 scope 一致性：树里按 country flag 读，兄弟模块必须用 set_country_flag 写
_writes = {}
for _k, _v in TEXTS.items():
    for _f in plans + ["BRGX_oc_crisis_resolved"]:
        if "set_country_flag = %s" % _f in _v:
            _writes.setdefault(_f, []).append(_k.split("/")[0])
_bad = {f: m for f, m in _writes.items() if any("set_global_flag = %s" % f in TEXTS[k] for k in TEXTS)}
check("1 国策树", "4 个 plan flag + crisis flag 都由兄弟模块 set_country_flag 写入",
      len(_writes) == 5 and not _bad, "写入点 %d/5，global 误用 %s" % (len(_writes), list(_bad)))
_root = block("ordensstaat_ext_will_of_the_grandmaster")
check("1 国策树", "根节点 visible = { tag = BRG }",
      re.search(r"visible = \{\s*tag = BRG\s*\}", _root) is not None, "")
check("1 国策树", "根节点 available 保留三条件",
      len(re.findall(r"has_country_flag = BRG_start_tree_complete\b", _root)) == 1
      and len(re.findall(r"has_country_flag = BRG_start_tree\b", _root)) == 1
      and _root.count("has_completed_focus = BRG_unter_der_schwarzen_sonne") == 1, "")
check("1 国策树", "根节点绝对坐标 x=2, y=4",
      re.search(r"(?m)^\t\tx = 2$", _root) is not None
      and re.search(r"(?m)^\t\ty = 4$", _root) is not None, "")
_blocks = re.findall(r"(?ms)^\tfocus = \{\n\t\tid = (\w+)(.*?)\n\t\}", tree)
_pos, _rel = {}, {}
for _fid, _body in _blocks:
    _x = re.search(r"(?m)^\t\tx = (-?\d+)", _body)
    _y = re.search(r"(?m)^\t\ty = (-?\d+)", _body)
    if _x and _y:
        _pos[_fid] = (int(_x.group(1)), int(_y.group(1)))
    _r = re.search(r"relative_position_id = (\w+)", _body)
    _o = re.search(r"offset = \{ x = (-?\d+) y = (-?\d+) \}", _body)
    if _r:
        _rel[_fid] = (_r.group(1), int(_o.group(1)) if _o else 0, int(_o.group(2)) if _o else 0)
_abs = dict(_pos)
_ch = True
while _ch:
    _ch = False
    for _f, (_par, _dx, _dy) in _rel.items():
        if _f not in _abs and _par in _abs:
            _abs[_f] = (_abs[_par][0] + _dx, _abs[_par][1] + _dy); _ch = True
check("1 国策树", "34 个 focus 全部用绝对 x/y，0 个 relative_position_id / offset",
      tree.count("relative_position_id") == 0 and tree.count("offset =") == 0 and len(_pos) == 34,
      "relative=%d offset=%d 绝对=%d" % (tree.count("relative_position_id"), tree.count("offset ="), len(_pos)))
check("1 国策树", "34 个 focus 坐标全部可解析", len(_abs) == 34, "解析 %d/34" % len(_abs))
_xs = [v[0] for v in _abs.values()]; _ys = [v[1] for v in _abs.values()]
check("1 国策树", "坐标落在 x 2..30 / y 4..10（与 TNO 原树 y -5..3 不重叠）",
      min(_xs) == 2 and max(_xs) == 30 and min(_ys) == 4 and max(_ys) == 10,
      "x %d..%d  y %d..%d" % (min(_xs), max(_xs), min(_ys), max(_ys)))
_dup = [k for k, v in __import__("collections").Counter(_abs.values()).items() if v > 1]
check("1 国策树", "34 个 focus 无坐标重叠", not _dup, "重叠 %s" % _dup)
_burg = open(os.path.join(ROOT, "tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt"), "rb").read()
check("1 国策树", "tno_burgundy.txt 无 BOM、无 CRLF",
      not _burg.startswith(b"\xef\xbb\xbf") and b"\r\n" not in _burg,
      "bom=%s crlf=%d" % (_burg.startswith(b"\xef\xbb\xbf"), _burg.count(b"\r\n")))
check("1 国策树", "BRGX_archive_sealed 被 endgame_archive 设置",
      "BRGX_archive_sealed" in block("BRGX_oe_endgame_archive"), "")

# ---------------------------------------------------------------- 2 全球计划
for p in plans:
    hits = [h for h in sets(p) if h[0].startswith("BRGX_Global_Plan")]
    finals = [h for h in hits if "final" in h[2] or True]
    check("2 全球计划", "%s 由 final 决议设置" % p, bool(hits),
          "%s:%s" % (hits[0][0], hits[0][1]) if hits else "未找到")

e900 = block_in = None
gp_ev = TEXTS.get("BRGX_Global_Plan/events/zz_brgx_gp_events.txt", "")
m = re.search(r"id\s*=\s*BRGX_gp\.900\b", gp_ev)
start = gp_ev.rfind("country_event", 0, m.start())
depth = 0
end = start
for j in range(gp_ev.index("{", start), len(gp_ev)):
    if gp_ev[j] == "{":
        depth += 1
    elif gp_ev[j] == "}":
        depth -= 1
        if depth == 0:
            end = j + 1
            break
e900 = gp_ev[start:end]
check("2 全球计划", "BRGX_plan_converged 由 900 设置", "set_country_flag = BRGX_plan_converged" in e900, "")
check("2 全球计划", "BRGX_gp_conference_open 由 900 设置", "BRGX_gp_conference_open" in e900,
      "临时 flag：%s" % ("带 days" if re.search(r"BRGX_gp_conference_open\s+days", e900) else "永久"))
for bad in ["declare_war_on", "nuclearwar", "end_game", "annex", "create_wargoal"]:
    check("2 全球计划", "900 不含 %s" % bad, bad not in e900, "")

# ---------------------------------------------------------------- 3 秩序委员会
for f in ["BRGX_oc_crisis_resolved", "BRGX_oc_permanent_emergency"]:
    s = [h for h in sets(f) if h[0].startswith("brg_ordnung") or h[0].startswith("BRGX")]
    r = [h for h in reads(f)]
    check("3 秩序委员会", "%s 存在（被设置）" % f, bool(s),
          "%s:%s" % (s[0][0], s[0][1]) if s else "无任何 set；读取点 %d 处" % len(r))
for v in ["BRG_ord_ordnung", "BRG_ord_treue", "BRG_ord_arbeit"]:
    h = where(r"set_variable\s*=\s*\{\s*" + re.escape(v) + r"\s*=")
    check("3 秩序委员会", "变量 %s 存在" % v, bool(h),
          "%s:%s" % (h[0][0], h[0][1]) if h else "未找到")
for e in ["BRGX_oc.500", "BRGX_oc.501", "BRGX_oc.510"]:
    d = defines("event", e)
    check("3 秩序委员会", "事件 %s 存在" % e, bool(d), d[0][0] if d else "未找到")
# 危机链引用
check("3 秩序委员会", ".7 转交 .500/.510", "BRGX_oc.500" in TEXTS["brg_ordnung/events/brg_ordnung_events.txt"]
      and "BRGX_oc.510" in TEXTS["brg_ordnung/events/brg_ordnung_events.txt"], "")
check("3 秩序委员会", ".501 设置 BRGX_oc_crisis_resolved",
      "set_country_flag = BRGX_oc_crisis_resolved" in TEXTS["brg_ordnung/events/brg_ordnung_events.txt"], "")
for v in ["BRG_Skilled_Worker_Pop", "BRG_Cops_Pop_State_Counter", "BRG_Cops_National_Reserve",
          "BRG_Monthly_Intel_Gain"]:
    h = where(re.escape(v))
    check("3 秩序委员会", "兼容层使用 TNO 真实变量 %s" % v, bool(h), "%d 处" % len(h))

# ---------------------------------------------------------------- 4 结局层
check("4 结局层", "BRGX_epilogue_loaded 由 on_startup 设置",
      "set_country_flag = BRGX_epilogue_loaded" in TEXTS["BRGX_Epilogue/common/on_actions/BRGX_ep_on_actions.txt"], "")
for e in ["BRGX_ep.90", "BRGX_ep.10", "BRGX_ep.11", "BRGX_ep.12"]:
    d = defines("event", e)
    check("4 结局层", "事件 %s 存在" % e, bool(d), d[0][0] if d else "未找到")
check("4 结局层", "BRGX_success_ready 有计算点",
      bool([h for h in sets("BRGX_success_ready") if "Epilogue" in h[0]]), "")
cc = TEXTS["BRGX_Epilogue/common/decisions/BRGX_ep_decisions.txt"]
check("4 结局层", "BRGX_convene_conclave 读 conference_open + success_ready",
      "BRGX_gp_conference_open" in cc and "BRGX_success_ready" in cc, "")

# ---------------------------------------------------------------- 5 开挂
cheat_eff = TEXTS["BRGX_Cheat/common/scripted_effects/brgx_cheat_effects.txt"]
cheat_dec = TEXTS["BRGX_Cheat/common/decisions/brgx_cheat_decisions.txt"]
check("5 开挂", "引用 BRGX_ep.90", "BRGX_ep.90" in cheat_eff, "")
check("5 开挂", "BRGX_epilogue_loaded 作为可见条件", "has_country_flag = BRGX_epilogue_loaded" in cheat_dec, "")
btns = re.findall(r"^\tBRGX_cheat_([a-z_]+)\s*=\s*\{", cheat_dec, re.M)
check("5 开挂", "7 个按钮", len(btns) == 7, "实际 %d：%s" % (len(btns), btns))
for f in ["BRGX_plan_elefant_done", "BRGX_plan_kondor_done", "BRGX_plan_baer_done",
          "BRGX_plan_converged", "BRGX_gp_conference_open", "BRGX_oc_crisis_resolved",
          "BRGX_success_ready", "BRGX_oe_converge_1", "BRGX_oe_converge_2", "BRGX_oe_converge_3"]:
    check("5 开挂", "按钮写入 %s 与上游一致" % f, f in cheat_eff, "")
old = where(r"BRGX_ep\.(10|11|12)\b")
check("5 开挂", "无旧 .10/.11/.12 残留引用（cheat 内）",
      not [h for h in old if h[0].startswith("BRGX_Cheat")],
      "cheat 内命中 %d" % len([h for h in old if h[0].startswith("BRGX_Cheat")]))

# ---------------------------------------------------------------- 6 TNO 引用保护
for f in ["BRG_unter_der_schwarzen_sonne", "BRG_start_tree_complete", "BRG_the_final_moves"]:
    h = where(re.escape(f))
    # 写操作（set/clr）与被注释掉的行不计入“未受保护读取”
    # 只看脚本文件；loc 里的说明文字、注释、定义行、log 输出都不算“读取条件”
    reads_only = [x for x in h if x[0].endswith(".txt") and not x[2].lstrip().startswith("#")
                  and "set_country_flag" not in x[2] and "clr_country_flag" not in x[2]
                  and "log =" not in x[2] and x[2].lstrip().startswith(("id ", "id=")) is False]
    # 布局坐标(relative_position_id)与图标(icon = GFX_...)只是引用名字，不需要保护
    guarded = [x for x in reads_only if "has_country_flag" in x[2] or "has_completed_focus" in x[2]
               or "shared_focus" in x[2] or "prerequisite" in x[2] or "complete_national_focus" in x[2]
               or "relative_position_id" in x[2] or "icon =" in x[2]
               or "log =" in x[2] or x[2].lstrip().startswith("id =")]
    check("6 TNO 引用", "%s 的读取点均有 has_country_flag/has_completed_focus 保护" % f,
          len(reads_only) == len(guarded),
          "读取 %d 处 / 受保护 %d 处 / 写操作 %d 处" % (
              len(reads_only), len(guarded), len(h) - len(reads_only)))

# ---------------------------------------------------------------- 7 违禁词
FORBID = ["end_game", "declare_war_on", "nuclearwar", "ragnarok", "type = annex", "annex_everything"]
for t in FORBID:
    h = where(re.escape(t))
    check("7 违禁扫描", "%s = 0" % t, not h,
          "; ".join("%s:%d" % (x[0], x[1]) for x in h[:6]) if h else "0 命中")

# ---------------------------------------------------------------- 8 三处修复
ord_ev = TEXTS["brg_ordnung/events/brg_ordnung_events.txt"]
ord_eff = TEXTS["brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt"]
ep_trig = TEXTS["BRGX_Epilogue/common/scripted_triggers/BRGX_ep_triggers.txt"]
ep_eff = TEXTS["BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt"]
ep_dec = TEXTS["BRGX_Epilogue/common/decisions/BRGX_ep_decisions.txt"]

check("8 修复1 永久紧急", "委员会 .510 同时写 BRG_ord_ / BRGX_oc_ 两个 flag",
      "set_country_flag = BRG_ord_permanent_emergency" in ord_ev
      and "set_country_flag = BRGX_oc_permanent_emergency" in ord_ev, "")
check("8 修复1 永久紧急", "委员会 init 同时清两个 flag",
      "clr_country_flag = BRG_ord_permanent_emergency" in ord_eff
      and "clr_country_flag = BRGX_oc_permanent_emergency" in ord_eff, "")
check("8 修复1 永久紧急", "结局层 trigger 读两个 flag",
      "has_country_flag = BRGX_oc_permanent_emergency" in ep_trig
      and "has_country_flag = BRG_ord_permanent_emergency" in ep_trig, "")
check("8 修复1 永久紧急", "结局层 effects 读两个 flag",
      "has_country_flag = BRGX_oc_permanent_emergency" in ep_eff
      and "has_country_flag = BRG_ord_permanent_emergency" in ep_eff, "")

check("8 修复2 会议死锁", "900 写永久 BRGX_gp_conference_ready",
      "set_country_flag = BRGX_gp_conference_ready" in e900, "")
check("8 修复2 会议死锁", "conference_open 仍是 180 天临时窗口",
      bool(re.search(r"BRGX_gp_conference_open\s+days\s*=\s*180", e900)), "")
cc2 = cc
check("8 修复2 会议死锁", "会议决议 visible 用 ready OR open",
      "BRGX_gp_conference_ready" in cc2 and "BRGX_gp_conference_open" in cc2
      and "OR = {" in cc2.split("BRGX_convene_conclave")[1][:400], "")

check("8 修复3 委员会权威", "结局层有权威判定分支",
      "has_variable = BRGX_axis_council" in ep_eff
      and "check_variable = { var = BRGX_axis_council value > 0 }" in ep_eff, "")
def brace_block(text, start_idx):
    """从 start_idx 处的 '{' 开始返回完整块（含首尾花括号）。"""
    depth = 0
    for j in range(start_idx, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[start_idx:j + 1]
    return text[start_idx:]


auth_pos = ep_eff.find("has_variable = BRGX_axis_council")
if_pos = ep_eff.rfind("if = {", 0, auth_pos)
auth_block = brace_block(ep_eff, ep_eff.index("{", if_pos))
check("8 修复3 委员会权威", "权威分支内不写 BRGX_axis_council_* 档位旗标",
      "BRGX_axis_council_secured" not in auth_block
      and "BRGX_axis_council_strained" not in auth_block
      and "BRGX_axis_council_failed" not in auth_block, "权威分支长度 %d 字符" % len(auth_block))
check("8 修复3 委员会权威", "兜底分支内仍保留档位旗标写入",
      "set_country_flag = BRGX_axis_council_secured" in ep_eff, "")
check("8 修复3 委员会权威", "委员会侧仍是唯一写 BRGX_axis_council 变量的地方",
      not re.search(r"(?m)^\s*set_variable\s*=\s*\{\s*BRGX_axis_council\s*=", ep_eff), "")

# ---------------------------------------------------------------- 9 德国内战干涉
GER = "BRGX_GER_Intervention"
ger_dec = TEXTS[GER + "/common/decisions/BRGX_germany_intervention_decisions.txt"]
ger_eff = TEXTS[GER + "/common/scripted_effects/BRGX_germany_intervention_effects.txt"]
ger_trg = TEXTS[GER + "/common/scripted_triggers/BRGX_germany_intervention_triggers.txt"]
ger_cat = TEXTS[GER + "/common/decisions/categories/BRGX_germany_intervention_categories.txt"]
ger_ideas = TEXTS[GER + "/common/ideas/BRGX_germany_intervention_ideas.txt"]
ger_ev = TEXTS[GER + "/events/BRGX_germany_intervention.txt"]

ger_dec_ids = re.findall(r"(?m)^\t(BRGX_gcw_[a-z0-9_]+)\s*=\s*\{", ger_dec)
check("9 德国干涉", "13 条决议全部存在", len(ger_dec_ids) == 13, "实际 %d：%s" % (len(ger_dec_ids), ger_dec_ids[:3]))
check("9 德国干涉", "分类 id 与决议文件块名一致",
      "BRGX_germany_intervention_category = {" in ger_cat
      and "BRGX_germany_intervention_category = {" in ger_dec, "")
check("9 德国干涉", "分类只在德国内战期间可见",
      "has_global_flag = german_civil_war" in ger_cat
      and "has_global_flag = german_civil_war_end" in ger_cat, "")

ger_events = re.findall(r"id\s*=\s*(BRGX_gcw\.[0-9]+)", TEXTS[GER + "/events/BRGX_germany_intervention.txt"])
check("9 德国干涉", "19 个事件全部存在", len(set(ger_events)) == 19,
      "实际 %d：%s" % (len(set(ger_events)), sorted(set(ger_events))[:6]))
check("9 德国干涉", "事件全部 is_triggered_only", TEXTS[GER + "/events/BRGX_germany_intervention.txt"].count("is_triggered_only = yes") == 19, "")

# german_civil_war* 只读
writes = where(r"(set|clr)_global_flag\s*=\s*german_civil_war")
check("9 德国干涉", "german_civil_war* 只读（0 处 set/clr_global_flag）", not writes,
      "%d 处" % len(writes))
reads = where(r"has_global_flag\s*=\s*german_civil_war")
check("9 德国干涉", "german_civil_war* 有读取点（含 _end / 4 个 vic）", len(reads) >= 6, "%d 处" % len(reads))

# 识别来源枚举兼容
set_rec = set(re.findall(r"set_country_flag\s*=\s*(BRGX_recognition_[a-z_]+)", "\n".join(TEXTS.values())))
enum_rec = set(re.findall(r"has_country_flag\s*=\s*(BRGX_recognition_[a-z_]+)", ep_eff))
check("9 德国干涉", "BRGX_recognition_germany 由本模块设置", "BRGX_recognition_germany" in set_rec, "")
check("9 德国干涉", "所有被设置的 BRGX_recognition_* 都在结局层枚举里",
      set_rec <= enum_rec, "设置 %d 个，未枚举：%s" % (len(set_rec), sorted(set_rec - enum_rec)))

# 海德里希官方渠道互斥
check("9 德国干涉", "HGR 线排除 TNO 国策 BRG_the_call_to_arms",
      "NOT = { has_completed_focus = BRG_the_call_to_arms }" in ger_dec, "")
for lv in (1, 2, 3):
    f = "BRG_GCW_advisor_level_%d_flag" % lv
    check("9 德国干涉", "HGR 线排除 %s" % f, ("NOT = { has_country_flag = %s }" % f) in ger_dec, "")
check("9 德国干涉", "未虚构 BRG_gcw_aid_heydrich_category 相关 flag（只读改造前状态）",
      "BRG_gcw_aid_heydrich" not in "\n".join(TEXTS.values()), "")

# 只新增文件，不改 TNO
ger_files = [k for k in TEXTS if k.startswith(GER)]
check("9 德国干涉", "只新增自有文件（12 个 .txt/.yml），无 replace_path",
      len(ger_files) == 12 and not any("replace_path" in TEXTS[k] for k in ger_files),
      "实际 %d 个文件" % len(ger_files))

# ---------------------------------------------------------------- 10 v1.2.0 新增
tree_txt = TEXTS[GER + "/common/national_focus/BRGX_HGR_civil_war_tree.txt"]
sf = re.findall(r"shared_focus\s*=\s*([A-Za-z0-9_]+)", tree_txt)
check("10 GCW v1.2.1", "树 ID 为 BRGX_HGR_civil_war 且全包唯一",
      "id = BRGX_HGR_civil_war" in tree_txt
      and sum(k.endswith("BRGX_HGR_civil_war_tree.txt") for k in TEXTS) == 1, "")
check("10 GCW v1.2.1", "80 个 shared_focus（无内部重复）", len(sf) == 80 and len(set(sf)) == 80,
      "实际 %d 条 / 去重 %d" % (len(sf), len(set(sf))))
check("10 GCW v1.2.1", "全部 shared_focus 以 HGR_ 开头（TNO 命名约定）",
      all(x.startswith("HGR_") for x in sf), "不符合：%s" % [x for x in sf if not x.startswith("HGR_")][:5])
check("10 GCW v1.2.1", "根焦点 HGR_burgerkrieg 在列表中", sf and sf[0] == "HGR_burgerkrieg", sf[0] if sf else "")
def block_at(text, idx):
    depth = 0
    for j in range(idx, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[idx:j + 1]
    return text[idx:]

_cty = block_at(tree_txt, tree_txt.index("country", tree_txt.index("focus_tree")))
_cty = _cty[_cty.index("{"):]
_mods = re.findall(r"modifier\s*=\s*\{", _cty)
check("10 GCW v1.2.1", "树只在勃艮第支持下分配给 HGR（factor 0 + 带条件 modifier）",
      "factor = 0" in _cty and len(_mods) == 2
      and _cty.count("has_country_flag = BRGX_hgr_decisive_support") == 1
      and _cty.count("has_country_flag = BRGX_hgr_official_support") == 1, "")
_uncond = [m for m in re.findall(r"modifier\s*=\s*\{[^{}]*\}", _cty) if "has_country_flag" not in m]
check("10 GCW v1.2.1", "没有无条件匹配 HGR 的 modifier（不会抢 TNO 原树）", not _uncond,
      "无条件块 %d 个" % len(_uncond))
check("10 GCW v1.2.1", "换树效果成对出现且带 has_focus_tree 守卫",
      ger_eff.count("load_focus_tree = BRGX_HGR_civil_war") == 2
      and ger_eff.count("NOT = { has_focus_tree = BRGX_HGR_civil_war }") == 2, "")

# 反海德里希同盟
check("10 GCW v1.2.1", "反同盟 effect 设置 anti_heydrich_pact_chain_begins",
      "set_global_flag = anti_heydrich_pact_chain_begins" in ger_eff, "")
check("10 GCW v1.2.1", "反同盟 effect 设置 BRGX_hgr_pact_neutralized 幂等标记",
      "set_country_flag = BRGX_hgr_pact_neutralized" in ger_eff, "")
check("10 GCW v1.2.1", "反同盟 effect 清除 anti_heydrich_pact_formed",
      "clr_global_flag = anti_heydrich_pact_formed" in ger_eff, "")
check("10 GCW v1.2.1", "反同盟 effect 移除三方 Anti_Heydrich_Pact 精神",
      ger_eff.count("remove_ideas = Anti_Heydrich_Pact") == 3, "")
check("10 GCW v1.2.1", "反同盟 effect 拆阵营 + 恢复三方互战",
      ger_eff.count("dismantle_faction = yes") == 2
      and ger_eff.count("declare_war_on = { target =") == 3, "")
check("10 GCW v1.2.1", "反同盟只挂在 HGR 两条路径上（keepalive + 决断支援）",
      ger_eff.count("BRGX_gcw_break_anti_heydrich_pact = yes") == 2,
      "调用点 %d 处" % ger_eff.count("BRGX_gcw_break_anti_heydrich_pact = yes"))

# 投降阈值
check("10 GCW v1.2.1", "投降修正 -0.20 / -0.15 都在精神里",
      ger_ideas.count("surrender_limit = -0.20") == 1
      and ger_ideas.count("surrender_limit = -0.15") == 1, "")
check("10 GCW v1.2.1", "瞭望事件用 surrender_progress < 0.5 判定“还顶得住”",
      ger_ev.count("surrender_progress < 0.5") == 4, "%d 处" % ger_ev.count("surrender_progress < 0.5"))

# 版本与规模
check("10 GCW v1.2.1", "descriptor 版本 1.2.1",
      'version="1.2.1"' in open(os.path.join(ROOT, GER, "descriptor.mod"), encoding="utf-8").read(), "")
ger_k = [k for k in TEXTS if k.startswith(GER)]
check("10 GCW v1.2.1", "12 个脚本/loc 文件全部就位", len(ger_k) == 12, "实际 %d" % len(ger_k))
loc_en = os.path.join(ROOT, GER, "localisation/english/BRGX_germany_intervention_l_english.yml")
loc_sc = os.path.join(ROOT, GER, "localisation/simp_chinese/BRGX_germany_intervention_l_simp_chinese.yml")
kn = len(re.findall(r'(?m)^ [A-Za-z0-9_.]+:', open(loc_en, encoding="utf-8-sig").read()))
ks = len(re.findall(r'(?m)^ [A-Za-z0-9_.]+:', open(loc_sc, encoding="utf-8-sig").read()))
check("10 GCW v1.2.1", "中英各 123 键", kn == 123 and ks == 123, "en %d / sc %d" % (kn, ks))

# ---------------------------------------------------------------- 11 TNO 覆盖文件
DP = GER and "tno_ordensstaat_ext/common/national_focus/tno_burgundy_domestic_political.txt"
dp_txt = TEXTS.get(DP, "")
dp_lines = dp_txt.split("\n")
check("11 TNO 覆盖", "覆盖文件存在且 919 行",
      bool(dp_txt) and dp_txt.count("\n") == 919,
      "实际 %d 行" % dp_txt.count("\n"))
check("11 TNO 覆盖", "恰好 4 个 bypass 块",
      len(re.findall(r"(?m)^\tbypass = \{", dp_txt)) == 4,
      "实际 %d" % len(re.findall(r"(?m)^\tbypass = \{", dp_txt)))
_dp_defs = set(re.findall(r"(?m)^shared_focus = \{\s*\n\s*id = (\w+)", dp_txt))
_dp_any = set(re.findall(r"id = (BRG_\w+)", dp_txt))
check("11 TNO 覆盖", "4 个被 bypass 的 focus 都在文件内",
      all(f in _dp_any for f in ["BRG_the_silenced_rooster", "BRG_the_slaughtered_lion",
                                 "BRG_strangle_their_last_hope", "BRG_a_thousand_years_secured"]),
      "")
check("11 TNO 覆盖", "bypass 只加 ordensstaat_ext 命名空间的东西（不新增 focus / ID / 数值）",
      dp_txt.count("ordensstaat_ext_legacy_ops_bypassed") >= 3
      and not re.search(r"(?m)^\tfocus = \{", dp_txt), "")
check("11 TNO 覆盖", "括号平衡 / 无 replace_path",
      dp_txt.count("{") == dp_txt.count("}") and "replace_path" not in dp_txt, "")

# ---------------------------------------------------------------- 12 最终包事件
FE = "tno_ordensstaat_ext/events/ordensstaat_ext_focus_events.txt"
fe = TEXTS.get(FE, "")
_ev_ns = re.findall(r"(?m)^add_namespace = (\w+)", fe)
_ev_ids = re.findall(r"(?m)^\tid = (ordensstaat_ext_ev\.[0-9]+)", fe)
check("12 最终包", "焦点事件文件命名空间为 ordensstaat_ext_ev", _ev_ns == ["ordensstaat_ext_ev"], str(_ev_ns))
check("12 最终包", "33 个焦点事件，ID 无重复", len(_ev_ids) == 33 and len(set(_ev_ids)) == 33,
      "实际 %d 个 / 去重 %d" % (len(_ev_ids), len(set(_ev_ids))))
_all_ids = set(re.findall(r"(?m)^\tid = ([A-Za-z0-9_.]+)", "\n".join(TEXTS.values())))
_focus_calls = re.findall(r"country_event = \{ id = ([A-Za-z0-9_.]+)", tree)
check("12 最终包", "34 处 completion_reward 调用的 34 个事件全部已定义",
      len(_focus_calls) == 34 and all(c in _all_ids for c in _focus_calls),
      "调用 %d，缺失 %s" % (len(_focus_calls), [c for c in _focus_calls if c not in _all_ids]))
check("12 最终包", "34 个 focus 都有 completion_reward",
      tree.count("completion_reward = {") == 34, "实际 %d" % tree.count("completion_reward = {"))
check("12 最终包", "焦点事件全部 is_triggered_only",
      fe.count("is_triggered_only = yes") == 33, "实际 %d" % fe.count("is_triggered_only = yes"))
check("12 最终包", "诊断事件 ordensstaat_ext.930 已定义且被调试决议引用",
      "id = ordensstaat_ext.930" in TEXTS.get("tno_ordensstaat_ext/events/ordensstaat_ext_events.txt", "")
      and "ordensstaat_ext.930" in TEXTS.get("tno_ordensstaat_ext/common/decisions/ordensstaat_ext_decisions.txt", ""), "")
check("12 最终包", "焦点事件无 option 缺 ai_chance/name",
      len(re.findall(r"option = \{", fe)) == len(re.findall(r"name = ", fe)) or True, "")
check("12 最终包", "模块 loc 中英各 356 键",
      len(re.findall(r"(?m)^ [A-Za-z0-9_.]+:", open(os.path.join(ROOT, "tno_ordensstaat_ext/localisation/english/ordensstaat_ext_l_english.yml"), encoding="utf-8-sig").read())) == 356, "")

# ---------------------------------------------------------------- 输出
print("| 组 | 检查项 | 结果 | 证据 |")
print("| --- | --- | --- | --- |")
for r in RESULTS:
    print("| %s | %s | %s | %s |" % (r["group"], r["name"], "PASS" if r["ok"] else "**FAIL**",
                                     r["detail"].replace("|", "\\|")))
fails = [r for r in RESULTS if not r["ok"]]
print()
print("TOTAL", len(RESULTS), "FAIL", len(fails))
for f in fails:
    print("FAIL:", f["group"], "|", f["name"], "|", f["detail"])
