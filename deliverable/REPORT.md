# 勃艮第「秩序委员会」重做 —— 交付报告

日期：2026-12-19
游戏版本基准：TNO 1.10.0c / HOI4 1.20.*
源码依据：GitHub `rallait/tno-mod` Release v1.0.0 的 `core.zip`（解压 8,096 个文件，descriptor 内 version=1.10.0c，supported_version=1.20.*）

---

## 1. 交付物

| 文件 | 大小 | SHA256 |
| --- | --- | --- |
| `brg_ordnung_core.zip` | 22,272 B | `ebc494801d1a9b30199be32218e606b05256a4509187173c0c7eee0baf1a69b5` |
| `brg_ordnung_legacy_hide.zip` | 11,630 B | `ab4813f338c3cf290c4465af4cf7decb9c7302893bff12e680553ac09758c53c` |

两个 zip 都是「`xxx.mod` + `xxx/` 目录」的标准结构，直接解压到
`文档/Paradox Interactive/Hearts of Iron IV/mod/` 即可被启动器识别。

加载顺序：TNO 主模组 → 汉化包 → `brg_ordnung`（核心）→ `brg_ordnung_legacy_hide`（可选补丁）。

---

## 2. 先 grep 后写码：与需求描述不一致的真实名字

下表中的「需求里写的」名字在 TNO 1.10.0c 源码里**不存在**，已按实际源码改写：

| 需求里写的 | 实际名字（已采用） | 证据 |
| --- | --- | --- |
| `BRG_workers` | `BRG_Skilled_Worker_Pop`（州级工人）+ `BRG_Skilled_Worker_National_Pop_Reserve` | `common/on_actions/TNO_Burgundy_on_actions.txt:144-161` |
| `BRG_police` | `BRG_Cops_Pop_State_Counter`（州级警察）+ `BRG_Cops_National_Reserve` + `BRG_Cops_Monthly_Gain` | 同上 `:167-188` |
| `BRG_investigation_complete` / `BRG_investigation_done` | **不存在** | 全库 grep 无结果 |
| `BRG_domestic_situation_started` | **不存在**，只有图片 `GFX_decision_image_BRG_domestic_situation`、分类 `BRG_domestic_gui`、开关 flag `BRG_domestic_GUI_disabled` | `common/decisions/categories/TNO_burgundy_categories.txt:7-26` |
| 四条调查线「完成 flag」 | Charlemagne：`BRG_Investigation_CHR_Evidence_21_Flag`；Walloon：`BRG_Investigation_WLN_Evidence_15_Flag`；RPY：`BRG_Investigation_RPY_Evidence_9_Flag`；DeGrelle 线：`BRG_Investigating_DeGrelle` → `BRG_Post_DeGrelle_Investigations_Unlocked`（`BRG_DeGrelle_Fled` 表示人已死/逃） | `common/scripted_guis/TNO_Unsuspecting_Investigation_GUI.txt:305/408/566`、`common/national_focus/tno_burgundy_domestic_political.txt:29/191`、`events/TNO_BurgundyDomesticEvents.txt:4812` |
| `BRG_the_final_moves` 的「前置 flag」 | 它是 **focus id**，前置是另外两个 focus：`BRG_expand_concealment_operations` + `BRG_accelerate_the_wait`，**不是 flag** | `common/national_focus/tno_burgundy_domestic_political.txt:554-558` |

替代方案：`BRG_the_final_moves` 无法用「点 flag」解锁（focus 树前置不可绕过）。核心只按新系统状态推进它下游决议用到的 country flag，focus 本身仍由玩家在国策树里点。

---

## 3. 核心机制实现

### 3.1 三条隐藏数值

- `BRG_ord_ordnung` 初始 55，每月 −3
- `BRG_ord_treue` 初始 65，每月 −2
- `BRG_ord_arbeit` 初始 60，每月 −4，另按工厂数回补 `round(工厂数/30)`，上限 +4
- 劳动力上限 `BRG_ord_arbeit_cap = 60 + 工厂数/10`（最高 92），每月刷新并把劳动力压到上限内
- 额外扣减：怠工浪潮期间秩序 −2；劳动力 >75 时秩序 −2；永久紧急状态时忠诚 −1
- 数值从不出现在界面上，只通过 11 个档位精神表达

### 3.2 档位与精神（11 个，全部新 id `BRG_ord_idea_*`）

秩序：稳固 ≥80 / 可控 55–79 / 松动 35–54 / 动摇 20–34 / 崩解 <20
忠诚：可靠 ≥50 / 离心 25–49 / 私兵化 <25
劳动力：充足 ≥60 / 紧张 25–59 / 枯竭 <25

`BRG_ordnung.2` 只在档位数字变化时触发（初装/迁移期间用 `BRG_ord_silent` 抑制，避免开局弹窗）。

### 3.3 月度循环（`on_monthly` → `BRG_ord_monthly`）

结算数值 → 刷新劳动力上限 → 重算档位（换精神 + 必要时弹 .2）→ 危机判定 → 清洗禁令倒计时 → 清 `BRG_ord_lock` → 旧系统同步 → 成功轴 → AI 补指令。

三条指令共用 `BRG_ord_do_*` 效果，决议只负责收费与可用性：

| 指令 | 费用 | 效果 |
| --- | --- | --- |
| 监控强化 | 25 PP | 秩序 +5、忠诚 −1 |
| 强制劳动 | 15 PP + 500 人力 | 劳动力 +12、90 天「突击劳动」（工厂产出 +10%）、秩序 −2 |
| 内部清洗 | 40 PP | 忠诚 +7、清 1 层不安定、秩序 −3、purge_count +1、20% 反噬 |

什么都不做：秩序额外 −4、忠诚额外 −3。实现方式：月初检查 `BRG_ord_lock`，若上月没有发过任何指令则追加扣减（紧急状态期间不罚，因为指令本来就被锁）。

### 3.4 危机链（不可能必败）

- 秩序 <30 → `.3` 怠工浪潮：工厂产出 −25%、稳定度 −15%，90 天，期间秩序每月额外 −2
- 秩序 <15 连续 2 个月 → `.6` 启动 180 天危机时钟（`BRG_ord_crisis_clock`，按 30 天/月递减）
- 时钟归零 → `.7`（隐藏）→ `BRGX_oc.500`：稳定 −20%、政治点 −25%、三条月度指令锁死、时钟重置 90 天，游戏继续
- 三条恢复决议（紧急征调 / 赦免令 / 党卫队妥协）任意两条完成 → `BRGX_oc.501` 解除危机 + `BRGX_oc_crisis_resolved`
- 二次归零 → `BRGX_oc.510` 永久紧急状态：工厂 −25%、稳定 −30%，时钟隐藏，`BRGX_oc_ending_c_double_cost` 置位（结局 C 代价翻倍），恢复决议仍开放
- 全程 **没有** `end_game`、删国、强制内战

### 3.5 决议（分类 `BRG_ordnung`，12 条 `BRG_ord_decision_*`）

3 条月度指令 + 紧急镇压（100 PP + 12,000 人力，180 天冷却）+ 与军团交易（75 PP，一次性）+ 大清洗（200 PP + 30,000 人力 + 3% 稳定，仅时钟中一次）+ 工业突击 / 基建突击（50 PP + 5,000 工人，120 天冷却）+ 城市电力工程（100 PP + 12,500 工人，180 天冷却）+ 3 条恢复决议（90 天冷却）。

AI：12 条决议 `ai_will_do = factor 0`（不让 AI 与 `.10` 重复选择）；AI 每月由 `.10` 按 100/80/60 基础权重 + 档位动态加权自动补指令，危机时监控强化权重 ×3、其余降权，紧急状态下不再触发 `.10`（AI 改走恢复决议）。已确认 TNO 旧国内决议分类 `BRG_domestic_gui` 的 `visible = { is_ai = no }`，不存在与 AI 叠加的旧月度脚本。

### 3.6 事件

`BRG_ordnung.1`–`.10` + `BRGX_oc.500/.501/.510`，共 13 个，全部 `is_triggered_only`。
`.1/.7/.9/.10` 为隐藏/纯逻辑事件，其余为通知事件；图片全部复用 TNO 已有 `GFX_report_event_BRG_*`。

---

## 4. 兼容层（不删除旧系统，只自动化）

每月 `BRG_ord_sync_legacy` 执行：

1. **工人**：新劳动力 ×5,000 = 目标工人总量，按各州现有比例缩放写回 `BRG_Skilled_Worker_Pop`（1 点劳动力 = 5,000 工人）
2. **警察**：州级 `BRG_Cops_Pop_State_Counter = 工人 / 2`（1:2 派生）；`BRG_Cops_National_Reserve = 警察总量/10`，夹在 5,000–40,000
3. **情报**：`BRG_Monthly_Intel_Gain` 保留原值；缺失时补 7（即「保留 +7」，不冻结）
4. **州分配**：清除所有自有州的 `BRG_State_Doesnt_Have_Enough_Cops`（视为已分配）
5. **旧 flag 批量点**：只有旧调查线**已经启动**（`BRG_Investigating_DeGrelle`）且新数值够稳时才推进——秩序 >49/忠诚 >44 解锁 `BRG_Post_DeGrelle_Investigations_Unlocked`；秩序 >64/忠诚 >49/劳动力 >49 再解锁 `BRG_Unlocked_RPY_Investigation` 与三条线的终局证据 flag。这样既能把旧内容跑通，又不会凭空开启玩家没碰过的旧剧情
6. **旧 GUI 关闭**：核心设置 TNO 自带的 `BRG_domestic_GUI_disabled`（`TNO_bottom.txt:17`、`TNO_Unsuspecting_Domestic_GUI.txt:10/48` 都认这个开关）
7. **旧存档迁移**：`.1` 中若日期 > 1962.1.10（TNO 开局为 1962.1.1），把旧工人总量折算成新劳动力；新开局保持 55/65/60 的设定初值

成功轴每月计算并写 flag：`BRGX_axis_council_SECURED` / `_STRAINED` / `_FAILED`，同时写数值变量 `BRGX_axis_council`（3/2/1）供结局层读取。永久紧急状态强制 STRAINED。

---

## 5. 旧 GUI 隐藏补丁（独立子模组）

`brg_ordnung_legacy_hide` 覆盖 2 个文件：

- `common/scripted_guis/TNO_Unsuspecting_Domestic_GUI.txt`（6 个界面块）
- `common/scripted_guis/TNO_Unsuspecting_Investigation_GUI.txt`（8 个界面块）

做法：保留原文件全部 `triggers` / `effects` / `properties`，只把每个界面块的 `visible = { ... }` 整块替换成 `visible = { always = no }`。校验：块数 6/8 全部命中、括号 516→514 / 506→503（仅减掉被折叠的 visible 内层括号）、无 CRLF。

补丁与核心分开加载：TNO 若更新这两个文件，补丁失效时核心仍能靠 `BRG_domestic_GUI_disabled` 关掉旧国内窗口（旧调查窗口在该情况下会重新出现，属可接受的降级）。

---

## 6. 已知偏差 / 剩余风险

1. **人力百分比**：脚本无法可靠读取人力总量做百分比运算，2% / 5% / 1% 用固定值近似：紧急镇压 12,000、大清洗 30,000、清洗反噬 6,000，并配 `has_manpower` 门槛。若需要严格百分比，需要额外的月度人力缓存变量（可按需追加）。
2. **「三条恢复决议锁定」**：字面理解会与「任意两条完成即解除」矛盾，按「不能必败」的设计意图实现为：紧急状态下**锁三条月度指令**、开放三条恢复决议。若原意是别的，只需改 `BRG_ord_orders_blocked` 与恢复决议的 `available`。
3. **劳动力成本折算**：5,000 工人 = 1 点劳动力、12,500 工人 ≈ 3 点（向上取整），因此工业/基建突击各扣 1 点、城市工程扣 3 点。
4. **工人池缩放**：同步层按比例缩放各州工人数，长期会让州间分布逐渐趋同；旧 GUI 已隐藏，实际影响仅限旧决议的「某州工人 >9999」门槛。
5. **`.2` 文本**以秩序档位为主叙述，忠诚/劳动力单独变动时也复用这套文本。
6. **`on_actions` / `scripted_triggers` / `events` 目录**：TNO descriptor 对这些目录用了 `replace_path`。子模组作为更高优先级来源追加文件是通行做法，但若实际加载时被吞掉，症状是「决议不出现、数值不动」，此时把 `on_actions` 内容改挂到 TNO 已有的 `BRG_monthly_pulse_effect` 末端即可（已在效果文件里保持函数独立，改挂只需一行）。
7. **未做游戏内运行测试**：本环境没有 HOI4 客户端，只能做静态校验。下列项目需在游戏里用 `-debug` 复核：决议是否出现、`.2` 是否只弹一次、时钟归零是否走 `.500`、旧窗口是否消失。
8. **AI 计费**：`.10` 事件里按决议同价扣 PP/人力，AI 可能因 PP 不足而扣成 0，属预期。

---

## 7. 静态校验记录（全部带 timeout）

| 检查 | 命令 | 结果 |
| --- | --- | --- |
| 括号 / 方括号平衡、CRLF、BOM、loc 键重复 | `timeout 90 python3 tools/validate.py build/brg_ordnung` | 10 个文件，0 问题 |
| 同 TNO 全库 ID 冲突（57,762 个 id） | `timeout 300 python3 tools/validate.py build/brg_ordnung ref/tno` | 我方 130 个 id，0 冲突 |
| 引用 / loc 覆盖（决议、精神、事件、custom_cost_text、脚本调用、事件引用） | `timeout 90 python3 tools/crosscheck.py build/brg_ordnung` | 0 问题 |
| 补丁文件结构 | `timeout 90 python3 tools/validate.py build/brg_ordnung_legacy_hide` | 3 个文件，0 问题 |
| `if`/`else_if` 是否都带 `limit` | 内联脚本 | 全部通过 |
| 12 条决议是否都有 cost 与 ai_will_do | grep | 12/12/12 |
| 引用的 sprite 是否存在 | 逐个 grep `interface/` | 16/16 存在 |
| 引用的 TNO 变量/flag 是否存在 | 逐个 grep `common/` `events/` | 12/12 存在 |

---

## 8. 改动清单

核心 `brg_ordnung/`（全部新增文件，无覆盖）：

```
brg_ordnung.mod
brg_ordnung/descriptor.mod
brg_ordnung/common/decisions/categories/brg_ordnung_categories.txt
brg_ordnung/common/decisions/brg_ordnung_decisions.txt
brg_ordnung/common/ideas/brg_ordnung_ideas.txt
brg_ordnung/common/on_actions/brg_ordnung_on_actions.txt
brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt
brg_ordnung/common/scripted_triggers/brg_ordnung_triggers.txt
brg_ordnung/events/brg_ordnung_events.txt
brg_ordnung/localisation/english/brg_ordnung_l_english.yml
brg_ordnung/localisation/simp_chinese/brg_ordnung_l_simp_chinese.yml
```

补丁 `brg_ordnung_legacy_hide/`（覆盖 2 个 TNO 文件，仅改 visible）：

```
brg_ordnung_legacy_hide.mod
brg_ordnung_legacy_hide/descriptor.mod
brg_ordnung_legacy_hide/common/scripted_guis/TNO_Unsuspecting_Domestic_GUI.txt
brg_ordnung_legacy_hide/common/scripted_guis/TNO_Unsuspecting_Investigation_GUI.txt
```

未改动：TNO 的 `TNO_BRG.txt`、`TNO_burgundy_categories.txt`、`TNO_Burgundy_scripted_effects.txt`、`TNO_BurgundyDomesticEvents.txt`、任何 descriptor 的 supported_version、gfx/、sound/。
