
> 3 项不通过的性质见 §3.4，均为关键词字面命中，已按要求保留、未修改逻辑。

---

## 3. 冲突与文本

### 3.1 跨子模组重复 ID

| 类别 | 数量 | 跨模组重复 |
| --- | --- | --- |
| focus | 34 | 0 |
| event（country + news） | 131 | 0 |
| decision | 75 | 0 |
| decision category | 13 | 0 |
| idea | 81 | 0 |
| scripted effect | 82 | 0 |
| scripted trigger | 43 | 0 |
| opinion modifier | 7 | 0 |
| loc key（中/英各 893） | 893 | 0 |

命名空间互不重叠：`ordensstaat_ext` / `BRGX_gp` / `BRG_ordnung` + `BRGX_oc` / `BRGX_ep` /
`BRGX_gcw`。`BRGX_Cheat` 与 `brg_ordnung_legacy_hide` 不新增命名空间（前者只加决议与
效果，后者只覆盖 TNO 文件），符合预期。

### 3.2 中英 loc 覆盖

| 检查 | 结果 |
| --- | --- |
| 英文 loc 键数 / 中文 loc 键数 | 893 / 893 |
| 仅英文有、中文缺 | 0 |
| 仅中文有、英文缺 | 0 |
| 每个 focus 有 `id` + `id_desc` | 34/34 ✔ |
| 每个 event 有 title + desc + 每个 option 的 name | 131/131 ✔ |
| 每个 decision 有 `id` + `id_desc` | 75/75 ✔ |
| 每个 idea 有 `id` | 81/81 ✔ |
| 每个 decision category 有 `id` | 13/13 ✔ |
| 所有 `custom_cost_text` / `custom_effect_tooltip` 有对应键 | ✔ |
| 新模块的 72 处事件 `text =` 引用（含 `_hgr/_bgr/_ggr/_sgr` 分支标题） | 0 缺失 |
| UTF-8 BOM | 12/12 个 loc 文件全有 |
| CRLF | 0（原 2 个文件有，已统一为 LF） |
| 语言头 `l_english:` / `l_simp_chinese:` | 12/12 ✔ |

唯一发现的文本瑕疵（**不影响加载，只影响 tooltip 显示**，未修改）：
`tno_ordensstaat_ext` 里 3 个 `add_tech_bonus` 的 `name` 没有对应 loc 键，游戏内会直接
显示原始键名而不是可读文字：

- `ordensstaat_ext_armor_bonus`（`tno_burgundy.txt`，装甲加成）
- `ordensstaat_ext_nuclear_bonus`（`tno_burgundy.txt`，核科技加成）
- `ordensstaat_ext_enrichment_bonus`（`ordensstaat_ext_decisions.txt`，浓缩加成）

属原 `tno_ordensstaat_ext` 子模组的既有问题。

### 3.3 TNO 1.10.0c 依赖引用

| flag / focus | 引用处数 | 是否受保护 |
| --- | --- | --- |
| `BRG_unter_der_schwarzen_sonne` | 读取 6 处 | 6/6 用 `has_completed_focus` 或作为 `shared_focus` 声明 |
| `BRG_start_tree_complete` | 读取 4 处 | 4/4 用 `has_country_flag` |
| `BRG_start_tree` | 读取 1 处 | `has_country_flag` |
| `BRG_the_final_moves` | 0 处 | 包内无任何引用，不存在悬空读取 |

结论：所有对 TNO 侧 flag 的读取都包在 `has_country_flag` / `has_completed_focus` 里，
缺失时只会返回 false，不会产生空引用报错。

**无法验证的部分**：这三个 flag 在 TNO 1.10.0c 里是否真的存在，需要 TNO 主模组源码。
本环境与共享目录里都没有 TNO 源码。这一项只能在游戏内看 `error.log` 是否有
`unknown country flag` 之类提示。

### 3.4 违禁词扫描（3 项按字面命中，已按要求保留）

| 关键词 | 命中 | 位置 | 处理 |
| --- | --- | --- | --- |
| `end_game` | 0 | — | 通过 |
| `declare_war_on` | 3 | `BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:362,370,378` | **按字面命中保留（v1.2.0 新增）** |
| `nuclearwar` | 0 | — | 通过 |
| `type = annex` | 1 | `tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48` | **按字面误命中保留** |
| `annex_everything` | 1 | 同上 | **按字面误命中保留** |
| `ragnarok` | 10 | `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:461-469` | **按字面误命中保留** |

性质说明（这几处都不是需求真正想禁的东西，但确实命中关键词）：

0. `declare_war_on` 那 3 处是 v1.2.0 新引入的，位于 `BRGX_gcw_break_anti_heydrich_pact`：
   拆掉反海德里希同盟后，如果不让鲍曼 / 戈林 / 施佩尔重新互相开战，内战会因为三方
   全部停火而直接卡死。作者采用的做法与 TNO 自己的 `GER_GCW_off_a_fucker` 一致
   （`declare_war_on = { target = X type = civil_war }`）。它不是对玩家或第三国宣战，
   但仍属本包此前「新内容不含 `declare_war_on`」口径的例外，**原样保留**。

1. `annex_everything` 那一处是 `create_wargoal = { type = annex_everything target = BEL }`，
   位于「低地行动」事件 `ordensstaat_ext.2` 的选项 B。它是**造宣战借口**，不是直接吞并，
   但仍属需求点名的关键词，且是包内唯一会走向战争的新内容。
   按要求**原样保留**，请你自行决定是否保留这个选项。
2. `ragnarok` 的 10 处全部是旧存档清理代码里的 flag 名（`BRGX_gp_ragnarok_seen` 等），
   只做 `has_country_flag` 判定与 `clr_country_flag` 清除，**没有任何核战/灭国效果**。
   字面命中，功能上不是违禁内容，**原样保留**。

---

## 4. 跨子模组问题与兼容性核查

§4.1–4.3 是第 2 版修掉的 3 处不一致（记录保留，逻辑已验证）；
§4.4 是仍然保留的轻微问题；§4.5 是本次新并入模块的核查结论。

### 4.1 永久紧急状态：委员会与结局层互相看不见

**问题**：秩序委员会在 `BRGX_oc.510` 写 `BRG_ord_permanent_emergency`，结局层读的是
`BRGX_oc_permanent_emergency`。前缀不同 → 结局层永远认为没发生过永久紧急状态，
「生存与承认（C）」的兜底条件失效。

**改法**（双向都认，任一侧命名都能生效）：

| 文件 | 改动 |
| --- | --- |
| `brg_ordnung/events/brg_ordnung_events.txt`（`BRGX_oc.510`） | 原来是单写 `BRG_ord_permanent_emergency`，增加一行 `set_country_flag = BRGX_oc_permanent_emergency` |
| `brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt`（`BRG_ord_init`） | 原来只清 `BRG_ord_permanent_emergency`，增加 `clr_country_flag = BRGX_oc_permanent_emergency` |
| `BRGX_Epilogue/common/scripted_triggers/BRGX_ep_triggers.txt`（`BRGX_ep_council_resolved_or_emergency`） | `OR` 里增加 `has_country_flag = BRG_ord_permanent_emergency` |
| `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt`（委员会轴兜底分支） | 同样增加 `has_country_flag = BRG_ord_permanent_emergency` |

**效果**：二次危机归零后，结局层能正确把委员会轴判为 STRAINED，C 结局的
「危机已解除或永久紧急」兜底恢复生效。旧存档（只有 `BRG_ord_` 那个旗标）也能被识别。

### 4.2 黑日会议死锁：180 天窗口过期后按钮永久消失

**问题**：`BRGX_gp.900` 用 `set_country_flag = { flag = BRGX_gp_conference_open days = 180 }`
开会议窗口，而「召开黑日会议」的可视条件依赖这个临时旗标。第 4 个区域计划一旦拖过
180 天，会议按钮就永久消失且无法重开（`BRGX_gp_converged_seen` 已置位）。

**改法**（永久资格 + 提前窗口分离）：

| 文件 | 改动 |
| --- | --- |
| `BRGX_Global_Plan/events/zz_brgx_gp_events.txt`（`BRGX_gp.900`） | 新增 `set_country_flag = BRGX_gp_conference_ready`（永久）；`conference_open` 的 180 天保持不变 |
| `BRGX_Epilogue/common/decisions/BRGX_ep_decisions.txt`（`BRGX_convene_conclave.visible`） | 改为 `OR = { has_country_flag = BRGX_gp_conference_ready  has_country_flag = BRGX_gp_conference_open }` |

**效果**：三区完成的那一刻起，会议**资格**永久保留；180 天只作为「可以提前开会」的
窗口。窗口过期不会让按钮消失，只是必须三轴总分达标（`BRGX_success_ready`）才可见。
开挂菜单第 3/4 个按钮写的是永久 `conference_open`，因此仍然有效，未改动。

### 4.3 委员会轴：委员会为权威，结局层不再覆盖

**问题**：委员会每月写 `BRGX_axis_council`（1/2/3）和 `BRGX_axis_council_SECURED/_STRAINED/_FAILED`；
结局层每月也写一套 `BRGX_axis_council_secured/_strained/_failed`（小写）和
`BRGX_axis_council_value`。两套档位判定各自维护，口径一旦分叉就会互相打架。

**改法**：`BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt` 的
`BRGX_ep_calc_council_axis` 增加权威判定：

```text
if = {
    limit = {
        has_variable = BRGX_axis_council
        check_variable = { var = BRGX_axis_council value > 0 }
    }
    # 权威值 3/2/1 换算成本层沿用的 2/1/0 口径
    set_variable = { var = BRGX_axis_council_value value = BRGX_axis_council }
    subtract_from_variable = { var = BRGX_axis_council_value value = 1 }
}
else = {
    # 原有的四分支档位计算整体移到这里，只在委员会层缺失时兜底
}
```

- 装了 `brg_ordnung` → 结局层**只读不写**档位旗标，`BRGX_axis_council_value` 从权威值
  换算（3/2/1 → 2/1/0，与本层原口径一致）。
- 没装 `brg_ordnung` → 走原来的兜底计算，行为与改前完全一致。
- 仍照旧计算的只有 `BRGX_axis_council_met` 与三个 band 旗标（`BRGX_ep_ordnung_band_b` /
  `BRGX_ep_loyalty_high` / `BRGX_ep_loyalty_band_b` / `BRGX_ep_arbeit_ok`），
  这些是 B/C 结局分支的判断依据，委员会不产出，必须由结局层自己算。

### 4.4 仍然保留的轻微问题（不影响运行，未修改）

1. **`bar` 与 `baer` 命名混用**：熊计划本体用 `BRGX_gp_active_bar` / `_bar_complete` /
   `_bar_ops`，停滞与闲置用 `BRGX_gp_stall_baer` / `_baer_idle` / `BRGX_plan_baer_done`。
   用法上自洽（每处成对出现，脚本校验未发现断裂），只是可读性差，未来改动容易漏改一处。
2. **`tno_burgundy.txt` 重声明同名 `focus_tree = { id = tno_burgundy_main }`**：子模组没有
   用 `replace_path`，而是再次声明同名树并追加 34 个 focus，同时重复声明了 TNO 的 7 条
   `shared_focus`。这依赖「同名 focus_tree 会合并」的行为。**本环境无 TNO 源码，无法静态
   确认合并结果**，必须进游戏确认（见 §6 第 1 项）。
3. **`BRGX_axis_council` 两套实现并存**：修复 3 之后委员会是唯一权威，但结局层仍保留
   一份兜底算法。若以后只改一边的阈值（目前两边一致：秩序 45–75、忠诚 40–80、劳动力
   >39），两套判定会在「未装委员会」的场景下分叉。这是刻意的降级设计，非缺陷。

### 4.5 BRGX_GER_Intervention v1.2.0 —— 兼容性核查

| 检查项 | 结果 | 说明 |
| --- | --- | --- |
| 结构与版本 | 通过 | 根 `.mod` + 同名文件夹；`descriptor.mod` 的 `version="1.2.0"` 与 `supported_version="1.20.*"` 一致；`dependencies` 只写 TNO |
| 与现有 pack 重复 ID | 0 | 13 决议 / 19 事件 / 7 精神 / 3 好感修正 / 1 分类 / 1 国策树 / 5 效果 / 3 触发器 / 123 loc 键全部不重复 |
| loc 覆盖 | 通过 | 中英各 **123** 键，键集完全一致；事件 4 方分支标题（`.t_hgr/_bgr/_ggr/_sgr`）齐全 |
| `BRGX_recognition_germany` 与结局层枚举 | 兼容 | 全胜结局写该旗标；`BRGX_ep_calc_recognition` 的枚举已含它，计 1 个承认来源 |
| 是否引入新承认来源 | 否 | 全包只设 `BRGX_recognition_germany` 一个，校验断言「被设置的 ⊆ 被枚举的」通过 |
| `german_civil_war*` 只读 | 通过 | 6 个旗标共 17 处引用，**0 处 `set_global_flag` / `clr_global_flag`** |
| 对 TNO 的改动 | 无 | 只新增自有文件（12 个 `.txt`/`.yml`），0 处 `replace_path` |
| 对现有 pack 的写入 | 只读 | 仅读 `BRGX_plan_converged` / `BRGX_success_ready`（都包在 `has_country_flag` 里） |
| 新国策树 | 通过 | `BRGX_HGR_civil_war` 全包唯一；**80 条 `shared_focus`，去重后仍 80，无内部重复**；全部 `HGR_` 前缀；根焦点 `HGR_burgerkrieg` 排在第一条 |
| 树的分配条件（v1.2.1 修正） | 通过 | `country` 基础 `factor = 0`；两个 `modifier` 都带 `tag = HGR` + `BRG = { has_country_flag = BRGX_hgr_decisive_support / BRGX_hgr_official_support }`；校验断言「存在无条件 modifier」为假。即使作用域跳转失效，权重也停在 0，退化为纯 `load_focus_tree`，不会抢 TNO 原树 |
| 换树效果 | 通过 | `load_focus_tree = BRGX_HGR_civil_war` 出现 2 次，每次都配 `NOT = { has_focus_tree = ... }` 守卫，可重复调用不出错 |
| 反海德里希同盟 effect | 通过 | 设 `anti_heydrich_pact_chain_begins` + 幂等标记 `BRGX_hgr_pact_neutralized`；清 `anti_heydrich_pact_formed`；三方各 `remove_ideas = Anti_Heydrich_Pact` 并清 `anti_heydrich_pact`；2 处 `dismantle_faction`；3 处 `declare_war_on type = civil_war` 恢复互战。调用点恰好 2 处（每周 keepalive + 决断支援），只挂 HGR 路径 |
| 投降阈值 | 通过 | `BRGX_hgr_ss_zeal` 给 `surrender_limit = -0.20`、`BRGX_hgr_wartime_economy` 给 `-0.15`，合计 -0.35，用来抵消 TNO 给 HGR 的 `+0.30`，净效果比另外三方低约 0.05；瞭望事件用 `surrender_progress < 0.5` 判「还顶得住」，4 条线各一处 |
| 每周清理 TNO 削弱 | 通过 | `on_weekly_GER` 里清 `GCW_hidden_debuff_1/2/3` 与 `GCW_too_late_TOO_LATE`，只在 `BRGX_gcw_hgr_support_active` 为真时执行，三方 AI 不受影响 |
| 事件规范性 | 通过 | 19 个事件全部 `is_triggered_only`；结算与瞭望事件带 `hidden` / `fire_only_once` |
| 海德里希官方渠道互斥 | 部分（README 注明） | HGR 第 1 级已排除 `BRG_the_call_to_arms` + `BRG_GCW_advisor_level_1/2/3_flag`；`BRG_gcw_aid_heydrich` 在包内出现 0 次，未猜旗标名 |

**海德里希（HGR）线互斥的处理方式**

HGR 第 1 级 `visible` 里有 5 条判据（`can_intervene`、`country_exists`、未锁立场、
未走第 1 级、**未完成 `BRG_the_call_to_arms`**、**无三个 `BRG_GCW_advisor_level_*` 旗标**），
每周巡查还会反向识别「先走官方渠道」的情况并置 `BRGX_hgr_official_support`。

需求里点名的 `BRG_gcw_aid_heydrich_category` 是 TNO 侧的决议分类，**本环境没有 TNO
源码，无法确认该分类下的决议写哪些旗标**，因此按「无法安全判定就不改逻辑」处理：
没有新增任何猜测性的 `has_country_flag = BRG_gcw_aid_heydrich_*` 判据（猜错会变成
永远为假的空条件，反而制造「已互斥」的假象），全包检索确认该字符串出现 0 次，
结论与排查方式写进 README 第四节第 7 条。

### 4.6 无法静态确认、必须进游戏看的 2 项（v1.2.1）

| 项 | 为什么无法静态确认 | 进游戏怎么看 |
| --- | --- | --- |
| 80 个 `shared_focus` 是否都在 TNO 1.10.0c 存在 | 本环境与共享目录都没有 TNO 源码；只能确认 80 条不重复、都是 `HGR_` 前缀、根焦点 `HGR_burgerkrieg` 在首位。**存在性以 GCW 子模组开发任务的 TNO 源码核对为准**，整合环境只做结构校验并标注「无法确认」 | `error.log` 搜 `unknown shared focus` / `HGR_`；国策面板左侧应出现 80 个勃艮第风格国策 |
| `TNO_increase_volunteer_cap_4` 与 `MBT_chassis` 等 TNO 专有引用 | 依赖 TNO 的 scripted effect 与装备原型表，包内无法验证 | `error.log` 搜 `unknown effect` / `invalid equipment` |

以上两项均为子模组对 TNO 的内部依赖，整合环境无法验证，只记录 + 写进 README。
树分配那项已在本版修好，不再列为风险。

### 4.7 国策树返工包 + 全包 idea 图标审计（第 6 版新增）

#### 4.7.1 tno_ordensstaat_ext 返工包替换

| 检查 | 结果 |
| --- | --- |
| 包来源核对 | 31,511 B，SHA1 `ff1fd79ffaedbfe70b00d67951d21ffaac8f2b31`，与交付声明一致 |
| 结构 | 根 `.mod` + 同名文件夹，无嵌套；`descriptor.mod` 已含 `path`；`supported_version = 1.20.*`；`dependencies` 只写 TNO |
| 替换方式 | 旧目录整份删除、新目录整份替换，未与旧包混用 |
| 变化文件 | 4 个：`ordensstaat_ext_ideas.txt`、`tno_burgundy.txt`、中英 loc 各一 |
| CRLF | 新包的 `tno_burgundy.txt` 带回 769 个 CRLF，已按本包口径统一为 LF |
| 国策数 | 34 个，与返工前一致；`focus_tree` id 仍是 `tno_burgundy_main`，树头仍是 17 行 |

**坐标与 visible 重写后的外部依赖复查**

返工后 34 个国策**全部改用 `relative_position_id` 定位**，不再写绝对 `x/y`，因此：

- 绝对坐标重复：0 处（因为没有绝对坐标了）；
- 34 个 `relative_position_id` 目标里，33 个指向本树内部，唯一一个指向树外的是根节点
  `ordensstaat_ext_will_of_the_grandmaster → BRG_unter_der_schwarzen_sonne`，
  而 `BRG_unter_der_schwarzen_sonne` 在同一棵树第 11 行已作为 `shared_focus` 注册，
  所以锚点有效，不存在悬空引用。

**converge 链的外部 flag 读取（重点复查项）**

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| `BRGX_oe_converge_1` 仍读 4 个 `BRGX_plan_*_done` | 通过 | 4/4 命中，`tno_burgundy.txt:588` |
| `BRGX_oe_converge_2` 仍读 `BRGX_oc_crisis_resolved` | 通过 | 命中，`:613` |
| `BRGX_oe_converge_3` 仍读 `BRGX_plan_*_done` | 通过 | 4/4 命中，`:637` |
| `BRGX_oe_endgame_archive` 仍设 `BRGX_archive_sealed` | 通过 | `:750` |
| 8 个收束焦点全部存在 | 通过 | converge_1/2/3、charter、recognition、amnesty、archive、endgame_archive |
| `BRG_unter_der_schwarzen_sonne` 引用 | 通过 | 8 处全部为受保护读取 / 布局锚点 / 图标名，无裸读 |
| `BRG_start_tree_complete` 引用 | 通过 | 37 处全部包在 `has_country_flag` 内（返工后从 4 处增至 37 处） |

结论：树的位置和 `visible` 重写没有破坏任何对 `BRGX_plan_*` / `BRGX_oc_*` / `BRGX_archive_sealed`
的外部读取。

#### 4.7.2 全包 idea 图标审计

统计口径：扫 `common/ideas/*.txt` 里所有 idea 块，取 `picture`；本包自带的 `*.gfx`
里的 `name = "..."` 作为自有精灵集合。

| 项 | 结果 |
| --- | --- |
| idea 总数 | 81 |
| 缺 `picture` 的 idea | **0** |
| 本包自带 gfx 精灵 | **0 个**（本包不含 `interface/*.gfx`，全部图标都依赖 TNO） |
| 不同图标名 | 31 个 |

分模块：

| 模块 | idea 数 | 不同图标数 |
| --- | --- | --- |
| tno_ordensstaat_ext | 43 | 27 |
| BRGX_Global_Plan | 4 | 1 |
| brg_ordnung | 23 | 11 |
| BRGX_Epilogue | 4 | 4 |
| BRGX_GER_Intervention | 7 | 5 |
| BRGX_Cheat | 0 | — |

> 注：需求里估的 `brg_ordnung 11 个` 是「11 个不同图标」，实际 idea 块是 23 个
> （11 个精神 + 12 个档位/临时精神），其余模块数字与需求一致。

**修掉的 1 处真实图标缺陷**

`BRGX_Global_Plan` 的 4 个 idea 原本写的是 `picture = GFX_idea_BRG_generic`。
HOI4 的 idea `picture` 填的是**不带 `GFX_idea_` 前缀**的精灵名（游戏会自动补前缀），
本包其余 77 个 idea 也全部是裸名。这 4 处会解析成 `GFX_idea_GFX_idea_BRG_generic`，
游戏内表现为空白图标。

| 文件 | 原值 | 改为 | 依据 |
| --- | --- | --- | --- |
| `BRGX_Global_Plan/common/ideas/zz_brgx_gp_ideas.txt`（4 处） | `GFX_idea_BRG_generic` | `BRG_generic` | 与 `brg_ordnung` 已在用的 `BRG_generic` 一致，也与全包 idea 命名口径一致 |

**图标对照表（31 个）**

| picture | 用了几次 | 用在哪些模块 | 来源 |
| --- | --- | --- | --- |
| `BRG_army` | 6 | GCW/OC/OE | TNO（待核对） |
| `BRG_bunker` | 2 | GCW/OE | TNO（待核对） |
| `BRG_burgundian_education` | 1 | OE | TNO（待核对） |
| `BRG_generic` | 7 | EP/GP/OC/OE | TNO（待核对） |
| `BRG_government` | 9 | EP/GCW/OC/OE | TNO（待核对） |
| `BRG_industry` | 5 | GCW/OC/OE | TNO（待核对） |
| `BRG_iron_fist` | 4 | EP/OC | TNO（待核对） |
| `BRG_nuclear` | 5 | OE | TNO（待核对） |
| `BRG_purge_the_rot` | 3 | OC | TNO（待核对） |
| `BRG_rigorous_spartanism` | 2 | OC | TNO（待核对） |
| `BRG_the_bunkers` | 3 | OC/OE | TNO（待核对） |
| `BRG_the_burgundian_abwehr` | 2 | OC/OE | TNO（待核对） |
| `BRG_the_shadow_economy` | 1 | GCW | TNO（待核对） |
| `BRG_the_shadow_state` | 5 | OC/OE | TNO（待核对） |
| `BRG_the_three_realms` | 4 | EP/OC/OE | TNO（待核对） |
| `generic_attache` | 2 | OE | TNO（待核对） |
| `generic_breakneck_industrialization` | 1 | OE | TNO（待核对） |
| `generic_broken_supply_lines` | 2 | OE | TNO（待核对） |
| `generic_bureaucracy_purged` | 1 | OE | TNO（待核对） |
| `generic_economic_control` | 2 | OE | TNO（待核对） |
| `generic_fired_officials` | 1 | OE | TNO（待核对） |
| `generic_german_advisors` | 1 | OE | TNO（待核对） |
| `generic_intelligence_leaks` | 1 | OE | TNO（待核对） |
| `generic_international_diplomacy` | 3 | OE | TNO（待核对） |
| `generic_ministry_reorganizations` | 1 | OE | TNO（待核对） |
| `generic_ministry_strengthened` | 1 | OE | TNO（待核对） |
| `generic_planned_economy` | 1 | OE | TNO（待核对） |
| `generic_scales` | 1 | OE | TNO（待核对） |
| `generic_social_rights_3` | 1 | OE | TNO（待核对） |
| `generic_token_soldiers` | 1 | OE | TNO（待核对） |
| `generic_wheels_of_labor` | 2 | OE | TNO（待核对） |

**关于「TNO 或我们自己的 gfx 是否存在」**

- 「我们自己的 gfx」：本包不含任何 `interface/*.gfx`，自有精灵数为 0，因此所有 31 个
  图标都必须由 TNO 提供。
- 「TNO 的 gfx」：**本环境没有 TNO 源码 / gfx 目录，无法枚举精灵名**，所以无法逐条
  证明这 31 个名字在 TNO 1.10.0c 里存在。能确认的只有：
  1. 31 个名字全部是裸名（无 `GFX_idea_` 前缀），符合 HOI4 语法；
  2. 全部落在 TNO 的两套命名体系内：`BRG_*`（勃艮第国家精神）与 `generic_*`（TNO 通用
     精神），没有拼写异常的自造名；
  3. 同一个名字被 2~9 个 idea 跨模块复用，说明是稳定存在的公共图标而非临时命名。
- 存在性判定请以 GCW 子模组任务的 TNO 源码核对为准。进游戏看 `error.log` 里的
  `Unknown picture` / 精神面板空白即可暴露缺失项。


---

### 4.8 显示修复包（第 7 版）核查

#### 4.8.1 新增的 TNO 覆盖文件

本版 `tno_ordensstaat_ext` 多了一个文件：`common/national_focus/tno_burgundy_domestic_political.txt`，
与 TNO 同名文件**同路径同名**，靠后加载覆盖。这是本包第一次整体覆盖一个 TNO 逻辑文件
（此前的 `brg_ordnung_legacy_hide` 只覆盖两个界面文件）。

| 检查 | 结果 |
| --- | --- |
| 文件行数 | 919 行（`wc -l`） |
| 4 段 bypass | 恰好 4 段，位于 625 / 671 / 701 / 736 行，合计 26 行 |
| 被 bypass 的 4 个国策 | `BRG_the_silenced_rooster`、`BRG_the_slaughtered_lion`、`BRG_strangle_their_last_hope`、`BRG_a_thousand_years_secured`，**全部在文件内** |
| bypass 引用 | 4 段都以 `has_country_flag = ordensstaat_ext_legacy_ops_bypassed`（本模块自己设的 flag）+ TNO 侧状态旗标为条件，没有新增焦点 / ID / 数值 |
| `shared_focus` 定义 | 46 个（40 个是 `shared_focus = {\n id = ...` 换行写法，6 个是单行写法） |
| 括号平衡 | 0 失衡 |
| 新增内容行数 | 26 行 bypass + 8 行文件头注释 = 34 行 |

**881 这个数字对不上，必须说清楚**

需求里说「原文件 881 行」。实测 919 行，减去 4 段 bypass 的 26 行 = 893，再减文件头
8 行注释 = 885，与 881 差 4 行。可能的解释是作者在 4 段 bypass 前后各留了一个空行
（4 行），但**本环境没有 TNO 源码，无法用 diff 证明剩下 885 行与 TNO 原文件一字不差**。

因此：

- 能确认的：行数、括号、4 段 bypass 都在、被 bypass 的 4 个国策存在、没有新增 ID。
- **不能确认的：885 行 TNO 原文是否完整**。这一项请 GCW 任务用
  `diff <TNO>/common/national_focus/tno_burgundy_domestic_political.txt <本包同名文件>`
  核对，预期差异只有「8 行文件头 + 4 段 bypass + 可能的 4 个空行」。

风险等级高于之前的 17 行树头合并：TNO 只要改动这个文件里的任何一个国策，本包就会
整份盖掉。README 第四节第 2 条已按这个口径改写。

#### 4.8.2 根节点绝对坐标与 34 个 visible

| 检查 | 结果 |
| --- | --- |
| 根节点 `ordensstaat_ext_will_of_the_grandmaster` | 改用**绝对坐标 `x = 37, y = -5`**，不再有 `relative_position_id` |
| 其余 33 个国策 | 全部用 `relative_position_id` + `offset` 相对排布 |
| 绝对坐标重复 | 0（只有根节点一个绝对坐标） |
| `visible` 数量 | 34 处，**34 个国策全部带 visible** |
| 主树里的 `bypass` | 0 处（`bypass` 只出现在覆盖文件的 4 段里） |

上一版根节点是锚在 TNO 的 `BRG_unter_der_schwarzen_sonne` 上的，本版改成绝对坐标，
应该是为了绕开「锚点共享国策不在树里」导致的整块不显示。代价是：如果 TNO 调整了
勃艮第政治树的位置，新国策块的位置需要手动跟着调。

#### 4.8.3 converge 的外部 flag 读取 —— 三处联动被取消

这是本版最需要确认的行为变化。上一版 `converge` 依赖三个外部条件，本版全部改成
只读本树内部国策：

| 焦点 | 上一版条件 | 本版条件 | 结论 |
| --- | --- | --- | --- |
| `BRGX_oe_converge_1` | 读到 4 个 `BRGX_plan_*_done` 中的至少 1 个 | 6 条支线终点国策任选其一（`ordensstaat_ext_cabinet_reshuffle` / `_civil_defense` / `BRGX_oe_war_econ_transition` / `_black_international_conference` / `BRGX_oe_second_strike` / `BRGX_oe_bargain`） | **外部联动取消** |
| `BRGX_oe_converge_2` | 读 `BRGX_oc_crisis_resolved` | 只有 `prerequisite = converge_1`，无外部条件 | **外部联动取消** |
| `BRGX_oe_converge_3` | 读到 3 个 `BRGX_plan_*_done` | 只有 `prerequisite = converge_2` | **外部联动取消** |

验证结果：

- `tno_burgundy.txt` 里 `BRGX_plan_*` / `BRGX_oc_*` / `BRGX_gp_*` / `BRGX_success_*`
  的出现次数：**全部为 0**（整棵树已经不再引用任何兄弟子模组的 flag）。
- converge_1 引用的 6 个内部国策：**6/6 都在本树内**，没有悬空引用。
- 因此上一版接受的「converge_1/3 读 `BRGX_plan_*_done`、converge_2 读
  `BRGX_oc_crisis_resolved`」这条验收标准，**本版不成立**。校验表里这 3 项按 FAIL 记录。

影响评估：

- 不会报错、不会卡死。国策树自身是自洽的（内部门槛全在树内）。
- 但「四个区域计划 → 国策收束 → 黑日会议」这条链在**国策树这一端断开了**：
  区域计划不再影响收束链；秩序委员会危机也不再卡汇流 II。
- 区域计划仍通过 `BRGX_plan_*_done` 独立给黑日会议计分（§1/§2 的检查仍然通过），
  所以结局链本身没坏，只是少了一层耦合。
- 按要求**没有回改**：这是上游返工包的设计变更，我只记录，不动逻辑。若要恢复旧联动，
  需要把上表「上一版条件」重新加回三个 `visible` / `available`。

---

### 4.8.4 最终包（第 8 版）：事件挂载与 converge 双通道

这是最终整合版，`tno_ordensstaat_ext` 文件名从 12 个增至 13 个，新增
`events/ordensstaat_ext_focus_events.txt`（33 个焦点事件）。

| 检查 | 结果 |
| --- | --- |
| 包来源 | 55,261 B，SHA1 `c75029ac3137fd8f8ca1a52af764ede881eca385`，与声明一致 |
| 结构 | 根 `.mod` + 同名目录；`descriptor.mod` 已含 `path`；`supported_version = 1.20.*`；依赖只写 TNO |
| CRLF | 新包带回 1,784 个 CRLF（`tno_burgundy.txt` 865 + 覆盖文件 919），已统一为 LF |
| 事件命名空间 | `ordensstaat_ext_ev`，与既有的 `ordensstaat_ext` 无冲突 |
| 焦点事件 | 33 个，ID 无重复，全部 `is_triggered_only` |
| completion_reward | 34 个（33 个在 `tno_burgundy.txt`，1 个是根节点），与 34 个 `country_event` 调用一一对应 |
| 事件调用全解析 | 34 个调用全部在包的 ID 集合内：33 个 `ordensstaat_ext_ev.*`（新文件）+ 1 个 `ordensstaat_ext.1`（既有开场事件） |
| 悬空事件 | 0 |
| 模块 loc | 中英各 **351** 键，与需求一致；全包 888 / 888，双向 0 缺失 |
| focus | 34 个；`visible` 34 处；`bypass` 4 段（都在 TNO 覆盖文件里） |
| 根节点 | 绝对坐标 `x=37, y=-5`，其余 33 个用 `relative_position_id` |

**converge 三处外部 flag 读取（结论：已恢复，且为双通道）**

| 焦点 | 本版条件 | 4 个 plan flag | `BRGX_oc_crisis_resolved` |
| --- | --- | --- | --- |
| `converge_1` | `OR` = 4 个 plan flag ∪ 6 个支线终点国策 | 4/4 全在 | — |
| `converge_2` | `prerequisite converge_1` + 危机已解除 | — | 在读（唯一硬门槛） |
| `converge_3` | 4 个 plan flag 的 **3/4 AND 组合**（4 组），无国策替代 | 4/4 全在，且 4 组 AND 组合齐全 | — |

与上一版（§4.8.3 记录的「外部门槛被取消」）相比，本版把外部条件加回来了：

- `converge_1` 恢复对 plan flag 的读取，同时保留支线国策通道（**双通道**）；
- `converge_2` 恢复对 `BRGX_oc_crisis_resolved` 的硬要求；
- `converge_3` 恢复「3/4 计划」的硬要求，而且**没有国策替代通道**——纯点国策最多推到
  汇流 II，推不到汇流 III。

因此上一版记的 3 项 FAIL 现已全部转为 PASS，校验表里不再有 converge 相关失败项。

**scope 一致性（跨模块）**

树里 5 个 flag 都按 `has_country_flag`（country scope）读取，写入侧逐个核对：

| flag | 写入点 | 写法 | scope |
| --- | --- | --- | --- |
| `BRGX_plan_elefant_done` | `BRGX_Global_Plan/common/decisions/zz_brgx_gp_elefant.txt:174` | `set_country_flag` | BRG（决议拥有者） |
| `BRGX_plan_kondor_done` | `zz_brgx_gp_kondor.txt:178` | `set_country_flag` | 同上 |
| `BRGX_plan_baer_done` | `zz_brgx_gp_bar.txt:177` | `set_country_flag` | 同上 |
| `BRGX_plan_wolf_done` | `zz_brgx_gp_wolf.txt:179` | `set_country_flag` | 同上 |
| `BRGX_oc_crisis_resolved` | `brg_ordnung/events/brg_ordnung_events.txt:374`（`BRGX_oc.501` immediate） | `set_country_flag` | BRG |

5/5 都是 `set_country_flag`，没有任何一处误用 `set_global_flag`，读取侧全部对得上。

---

### 4.8.5 最终修复包（第 9 版）：根节点改为 tag 判定、坐标整体下移

| 检查 | 结果 |
| --- | --- |
| 包来源 | 56,361 B，SHA1 `b764e1742f24adde3ca2b99843ebe825c02ed1a4`，与声明一致 |
| 根节点 `visible` | `visible = { tag = BRG }` —— 勃艮第必定可见（开局灰色未解锁），子节点随根可见性 |
| 根节点 `available` | 三条件 `OR`：`BRG_start_tree_complete` / `BRG_start_tree` / `has_completed_focus = BRG_unter_der_schwarzen_sonne` 各 1 处 |
| 根节点坐标 | 绝对 `x=2, y=4` |
| 全树坐标 | 34/34 可解析（1 个绝对 + 33 个相对），x 范围 **2..30**，y 范围 **4..10**，**0 处重叠** |
| 与 TNO 原树重叠 | TNO 原树 x -5..31、y -5..3；本树 y 从 4 起，**纵向完全分离** |
| `tno_burgundy.txt` 编码 | 无 BOM、无 CRLF（原包 729 处 CRLF 已统一为 LF） |
| focus / shared_focus | 34 个 focus、7 条 shared_focus |
| 事件 | 33 个焦点事件（`ordensstaat_ext_ev`）+ 诊断事件 `ordensstaat_ext.930`；全包 131 个事件 |
| 挂载 | 34 处 `completion_reward` ↔ 34 处 `country_event`，全部可解析 |
| 模块 loc | 中英各 **356** 键；全包 893 / 893，双向 0 缺失 |
| 调试决议 | 2 条：`ordensstaat_ext_debug_unlock_branch`、`ordensstaat_ext_debug_tree_info`（后者弹 `.930` 并写 log） |

与上一版（§4.8.4）的差异：

- 根节点从「绝对坐标 + 三条件 `visible`」改为「`tag = BRG` 的 `visible` + 三条件
  `available`」。可见性判定和可点性判定分离了——开局就能看见这块区域（灰色），
  不会出现「完全不知道有这棵树」的情况。
- 坐标整体从 y=-5 一带下移到 y 4~10，与 TNO 原树纵向分离，这是本版修的重点。
- 新增诊断事件 `.930` 与配套决议，用于定位「树没加载」还是「条件没满足」。

---

### 4.8.6 坐标最终版（第 10 版）：34 个国策全部改绝对坐标

| 检查 | 结果 |
| --- | --- |
| 包来源 | 56,305 B，SHA1 `74e2502b0fff4c533c2a77af44f3f7b173c0e4d8`，与声明一致 |
| `relative_position_id` | **0 个**（上一版 33 个） |
| `offset` | **0 个**（上一版 33 个） |
| 绝对 `x` / `y` | **34 / 34**，全部显式写出 |
| 坐标唯一性 | 34 个坐标两两不同，**0 处重叠** |
| 范围 | x **2..30**、y **4..10**，无越界 |
| 与 TNO 原树（x -5..31、y -5..3） | 纵向分离，不重叠 |
| `visible` | 34 处，根节点 `visible = { tag = BRG }` 保留 |
| `available` | 5 处（根 + 4 个收束焦点），三条件 `OR` 保留 |
| 4 段 bypass | 都在 TNO 覆盖文件里，未受影响 |
| 33 个焦点事件 | 未变，命名空间 `ordensstaat_ext_ev`，34 处挂载全部可解析 |
| 模块 loc | 中英各 356 键；全包 893 / 893，双向 0 缺失 |
| 图标 | 81 个 idea 全部有 `picture`，0 缺失 |
| 编码 | `tno_burgundy.txt` 无 BOM；原包 729 处 + 覆盖文件 919 处 CRLF 已统一为 LF |

本版只改定位方式，不动 `visible` / `available` / 事件 / loc / bypass。绝对坐标做法的取舍：

- 好处：不受 TNO 原树相对锚点变化影响，位置固定、不会突然被挤到别处；
- 代价：TNO 若调整原树布局，本树不会自动避让，只能靠人工调 `x`/`y`。

---

## 5. 相对原始子模组做过的全部改动

包内模块目录共 70 个文件 + 7 个根 `.mod`。相对各子模组的原始 zip，本包亲手改过 **15 个文件**
（8 个逻辑、7 个格式）；另有 `tno_ordensstaat_ext` 整包由上游返工包替换（其中 4 个文件内容是
上游提供，本包只把 `tno_burgundy.txt` 的换行归一为 LF）。其余文件与上游逐字节一致（SHA256 比对）。

### 5.1 游戏逻辑改动（8 个文件）

| 文件 | 修复 |
| --- | --- |
| `brg_ordnung/events/brg_ordnung_events.txt` | 4.1 补写 `BRGX_oc_permanent_emergency` |
| `brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt` | 4.1 补清 `BRGX_oc_permanent_emergency` |
| `BRGX_Epilogue/common/scripted_triggers/BRGX_ep_triggers.txt` | 4.1 同时读两个前缀 |
| `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt` | 4.1 同时读两个前缀；4.3 增加权威判定、兜底计算移入 `else` |
| `BRGX_Epilogue/common/decisions/BRGX_ep_decisions.txt` | 4.2 会议决议改为 `ready OR open` |
| `BRGX_Global_Plan/events/zz_brgx_gp_events.txt` | 4.2 `BRGX_gp.900` 增加永久 `BRGX_gp_conference_ready` |
| `BRGX_GER_Intervention/common/national_focus/BRGX_HGR_civil_war_tree.txt` | v1.2.1：`country` 块加「勃艮第支持海德里希」条件，避免无条件匹配 HGR 抢走 TNO 原树 |
| `BRGX_Global_Plan/common/ideas/zz_brgx_gp_ideas.txt` | 4 处 `picture = GFX_idea_BRG_generic` 改为 `BRG_generic`，去掉重复前缀（见 §4.7.2） |

### 5.2 格式改动（7 个文件，不含任何逻辑）

| 文件 | 改动 | 前 → 后 |
| --- | --- | --- |
| `BRGX_Cheat/localisation/english/brgx_cheat_l_english.yml` | CRLF → LF | 32 个 CRLF → 0 |
| `BRGX_Cheat/localisation/simp_chinese/brgx_cheat_l_simp_chinese.yml` | CRLF → LF | 32 个 CRLF → 0 |
| `tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt` | CRLF → LF | 769 个 CRLF → 0（返工包再次带回 CRLF，第 6 版重新归一） |
| `BRGX_Global_Plan/descriptor.mod` | 补 `path="mod/BRGX_Global_Plan"` | 无 → 有 |
| `BRGX_Epilogue/descriptor.mod` | 补 `path="mod/BRGX_Epilogue"` | 无 → 有 |
| `BRGX_Cheat/descriptor.mod` | 补 `path="mod/BRGX_Cheat"` | 无 → 有 |
| `BRGX_GER_Intervention/descriptor.mod` | 补 `path="mod/BRGX_GER_Intervention"` + `version` 由 1.2.0 改 1.2.1 | 无 path → 有 |

### 5.3 德国内战干涉（v1.2.1，13 个文件）

`BRGX_GER_Intervention.mod` + `BRGX_GER_Intervention/` 下的 8 个 `common/` 脚本
（decisions / categories / ideas / opinion_modifiers / scripted_effects /
scripted_triggers / **national_focus** / **on_actions** / **ai_strategy** 中的 8 个 .txt）、
1 个 `events/`、2 个 `localisation/`、1 个 `descriptor.mod`。v1.0.0 的旧目录已整份删除，无残留。
其中 2 个文件被改动（见上方 §5.1 的 v1.2.1 说明），其余 11 个原样保留。

未改动：所有 `supported_version`、TNO 上游文件、`gfx/`、`sound/`、任何 loc 文本、
任何 focus 的图标与坐标、任何决议的费用与冷却。

---

## 6. 仍需进游戏确认的项目（本报告不声称已验证）

用启动器加 `-debug` 起局，然后看 `logs\error.log`。按优先级：

1. **国策树是否合并**：34 个新国策是否出现；有无 duplicate focus tree 报错。（§4.4-2）
2. **全链是否走得通**：点「开挂菜单 → 第 7 个按钮一键全开」，看「召开黑日会议」是否
   出现、能否选到 A/B/C 三个结局。
3. **修复 1 是否生效**：把秩序压到触发两次危机归零（或直接用控制台给
   `BRG_ord_permanent_emergency`），确认结局层能识别、C 结局选项变为可签。
4. **修复 2 是否生效**：完成三个区域计划后**等过 180 天**，确认「召开黑日会议」仍在
   （补齐 `BRGX_success_ready` 后应可见），不再永久消失。
5. **修复 3 是否生效**：确认结局层不再改写 `BRGX_axis_council_SECURED/_STRAINED/_FAILED`
   这组大写旗标，且会议界面的「已达标的委员会指标」数字仍正常。
6. **秩序委员会数值是否每月变化**：三个档位精神是否会自动替换；`BRG_ordnung.2`
   是否只在档位变化时弹一次。
7. **危机链**：秩序压到 15 以下连续两个月，是否走到 `BRG_ordnung.6` → `.7` →
   `BRGX_oc.500`；三条恢复决议完成两条是否触发 `BRGX_oc.501`。
8. **旧 GUI 是否消失**：装 `brg_ordnung_legacy_hide` 后旧国内窗口是否不可见；
   取消勾选后是否恢复。
9. **四个区域计划**：对应的全球 flag 出现后，四个计划的「启动」决议是否可用；
   阶段与终局的解锁顺序是否正确。
10. **德国内战干涉**：内战爆发后「德国干涉」分类是否出现；点第 1 级后其余三条线
    是否立刻消失（`side_locked`）；内战结束后是否在 30 天内结算出四种结果之一；
    全胜时 `BRGX_recognition_germany` 是否被写入并被会议界面计为 1 个承认来源。
11. **海德里希互斥**：如果走完 TNO 官方党卫队援助渠道，勃艮第 HGR 第 1 级是否确实
    不再出现；若仍能点，按 §4.5 的说明反馈实际旗标名。
12. **v1.2.x 换树**：未支援时 HGR 是否仍是 TNO 原树（v1.2.1 已把分配条件收口，见 §4.5）；
    支持后国策面板是否换成 80 个勃艮第风格国策，`error.log` 有无 `unknown shared focus`。
13. **v1.2.0 反同盟**：反海德里希同盟成立后再点支持，同盟是否解散、三方是否重新
    互相开战、内战是否继续推进而不卡死。
14. **v1.2.0 投降阈值**：支持海德里希后他的投降进度条是否明显比另外三方耐打。
15. **国策树返工后的布局**：34 个新国策是否都在树右侧正确排开、没有被 TNO 原节点压住
    （返工后全部用 `relative_position_id`，布局错误只影响观感，不影响触发）。
16. **idea 图标**：81 个精神是否都有图标、没有空白格；`error.log` 搜 `Unknown picture`。
    重点看 `BRGX_Global_Plan` 的 4 个计划精神（本版刚改过前缀）。
17. **TNO 覆盖文件是否真的生效**：进游戏确认勃艮第政治树那 4 个国策的 bypass 是否可点
    （需要 `ordensstaat_ext_legacy_ops_bypassed` 或 TNO 侧对应状态）。如果 4 段 bypass
    完全看不到，多半是本模块加载顺序被 TNO 盖回去了。
18. **converge 新条件**：点完任一条支线终点国策后，汇流 I 是否出现；汇流 II、III 是否
    只靠前置就能点（本版已不看区域计划和委员会危机）。
19. **调试决议**：点「强制解锁扩展分支」后 34 个国策是否立刻显示；`error.log` 有无
    `unknown effect`（它调用了 TNO 的 `TNO_BRG_domestic_tree_swap`）。
19b. **焦点事件**：点完 33 个新国策后是否各弹一个事件（1 天后），正文/选项/效果是否正常，
    有没有空白或原始键名；事件里的 `desc` 用了 4 方分支标题的需要对应政府形态。
19d. **树的位置与可见性**：进游戏确认这块区域在 TNO 原树**下方**、不与原节点重叠；
    开局（未完成黑太阳）时能看见但国策是灰的；点「诊断当前国策树」看 `.930` 事件
    报的是不是 `tno_burgundy_main` + 34 个扩展国策。
19c. **converge 双通道**：只做区域计划不点支线，汇流 I 是否出现；只点支线不做计划，
    汇流 I/II 是否出现但汇流 III 始终不出现（这是设计如此，不是 bug）。
20. **loc 显示**：确认没有原始键名直接显示在界面上（除 §3.2 提到的 3 个 tech bonus）。

---

## 7. 交付物

| 文件 | 说明 |
| --- | --- |
| `BRG_Success_Pack.zip` | 解压到 `Hearts of Iron IV/mod/` 即可。根目录直接是 6 个文件夹 + 6 个 `.mod` + `README_安装说明.txt` + 本报告 |
| 包内 `README_安装说明.txt` | 安装路径、加载顺序、四类内容触发方式、已知风险 |

zip 大小与 SHA256 见交付消息（无法写进 zip 自身）。

---

## 8. 校验脚本

本报告全部结论由两个脚本产生，均已 `timeout` 包裹：

| 脚本 | 作用 | 本次结果 |
| --- | --- | --- |
| `validate.py` | 括号/引号平衡、ID 抽取与跨模组重复检测、loc 覆盖、BOM/CRLF、`if` 带 `limit` | 70 文件 0 错误，0 重复，0 loc 缺失 |
| `chaincheck.py` | 按需求逐项判定 flag/ID 链路（含 §4 三处修复的回归断言、§4.5 新模块兼容性断言） | 135 项，131 通过，4 项不通过（全部为关键词字面命中） |
| `idea_audit.py` | 逐个 idea 抽 `picture`、统计图标复用、比对自有 gfx | 81 个 idea / 0 缺图标 / 31 个图标 |

运行方式：`timeout 180 python3 chaincheck.py <包目录>`。
