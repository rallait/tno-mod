
> 3 项不通过的性质见 §3.4，均为关键词字面命中，已按要求保留、未修改逻辑。

---

## 3. 冲突与文本

### 3.1 跨子模组重复 ID

| 类别 | 数量 | 跨模组重复 |
| --- | --- | --- |
| focus | 34 | 0 |
| event（country + news） | 78 | 0 |
| decision | 62 | 0 |
| decision category | 12 | 0 |
| idea | 74 | 0 |
| scripted effect | 62 | 0 |
| scripted trigger | 40 | 0 |
| opinion modifier | 1 | 0 |
| loc key（中/英各 631） | 631 | 0 |

命名空间互不重叠：`ordensstaat_ext` / `BRGX_gp` / `BRG_ordnung` + `BRGX_oc` / `BRGX_ep`。
`BRGX_Cheat` 与 `brg_ordnung_legacy_hide` 不新增命名空间（前者只加决议与效果，
后者只覆盖 TNO 文件），符合预期。

### 3.2 中英 loc 覆盖

| 检查 | 结果 |
| --- | --- |
| 英文 loc 键数 / 中文 loc 键数 | 631 / 631 |
| 仅英文有、中文缺 | 0 |
| 仅中文有、英文缺 | 0 |
| 每个 focus 有 `id` + `id_desc` | 34/34 ✔ |
| 每个 event 有 title + desc + 每个 option 的 name | 78/78 ✔ |
| 每个 decision 有 `id` + `id_desc` | 62/62 ✔ |
| 每个 idea 有 `id` | 74/74 ✔ |
| 每个 decision category 有 `id` | 12/12 ✔ |
| 所有 `custom_cost_text` / `custom_effect_tooltip` 有对应键 | ✔ |
| UTF-8 BOM | 10/10 个 loc 文件全有 |
| CRLF | 0（原 2 个文件有，已统一为 LF） |
| 语言头 `l_english:` / `l_simp_chinese:` | 10/10 ✔ |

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
| `declare_war_on` | 0 | — | 通过 |
| `nuclearwar` | 0 | — | 通过 |
| `type = annex` | 1 | `tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48` | **按字面误命中保留** |
| `annex_everything` | 1 | 同上 | **按字面误命中保留** |
| `ragnarok` | 10 | `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:461-469` | **按字面误命中保留** |

性质说明（这两处都不是需求想禁的东西，但确实命中关键词）：

1. `annex_everything` 那一处是 `create_wargoal = { type = annex_everything target = BEL }`，
   位于「低地行动」事件 `ordensstaat_ext.2` 的选项 B。它是**造宣战借口**，不是直接吞并，
   但仍属需求点名的关键词，且是包内唯一会走向战争的新内容。
   按要求**原样保留**，请你自行决定是否保留这个选项。
2. `ragnarok` 的 10 处全部是旧存档清理代码里的 flag 名（`BRGX_gp_ragnarok_seen` 等），
   只做 `has_country_flag` 判定与 `clr_country_flag` 清除，**没有任何核战/灭国效果**。
   字面命中，功能上不是违禁内容，**原样保留**。

---

## 4. 3 处跨子模组不一致 —— 已修复

本节记录本次改动的**全部游戏逻辑变更**。除此之外没有动任何 trigger / effect / 数值 /
事件 / loc 文本。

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

---

## 5. 相对原始子模组做过的全部改动

61 个文件里改了 **12 个**，其余 49 个字节内容与原始 zip 完全一致（逐文件 SHA256 比对）。

### 5.1 游戏逻辑改动（6 个文件，对应 §4 的三处修复）

| 文件 | 修复 |
| --- | --- |
| `brg_ordnung/events/brg_ordnung_events.txt` | 4.1 补写 `BRGX_oc_permanent_emergency` |
| `brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt` | 4.1 补清 `BRGX_oc_permanent_emergency` |
| `BRGX_Epilogue/common/scripted_triggers/BRGX_ep_triggers.txt` | 4.1 同时读两个前缀 |
| `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt` | 4.1 同时读两个前缀；4.3 增加权威判定、兜底计算移入 `else` |
| `BRGX_Epilogue/common/decisions/BRGX_ep_decisions.txt` | 4.2 会议决议改为 `ready OR open` |
| `BRGX_Global_Plan/events/zz_brgx_gp_events.txt` | 4.2 `BRGX_gp.900` 增加永久 `BRGX_gp_conference_ready` |

### 5.2 格式改动（6 个文件，不含任何逻辑）

| 文件 | 改动 | 前 → 后 |
| --- | --- | --- |
| `BRGX_Cheat/localisation/english/brgx_cheat_l_english.yml` | CRLF → LF | 32 个 CRLF → 0 |
| `BRGX_Cheat/localisation/simp_chinese/brgx_cheat_l_simp_chinese.yml` | CRLF → LF | 32 个 CRLF → 0 |
| `tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt` | CRLF → LF | 638 个 CRLF → 0 |
| `BRGX_Global_Plan/descriptor.mod` | 补 `path="mod/BRGX_Global_Plan"` | 无 → 有 |
| `BRGX_Epilogue/descriptor.mod` | 补 `path="mod/BRGX_Epilogue"` | 无 → 有 |
| `BRGX_Cheat/descriptor.mod` | 补 `path="mod/BRGX_Cheat"` | 无 → 有 |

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
10. **loc 显示**：确认没有原始键名直接显示在界面上（除 §3.2 提到的 3 个 tech bonus）。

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
| `validate.py` | 括号/引号平衡、ID 抽取与跨模组重复检测、loc 覆盖、BOM/CRLF、`if` 带 `limit` | 55 文件 0 错误，0 重复，0 loc 缺失 |
| `chaincheck.py` | 按需求逐项判定 flag/ID 链路（含 §4 三处修复的回归断言） | 78 项，75 通过，3 项字面命中 |

运行方式：`timeout 180 python3 chaincheck.py <包目录>`。
