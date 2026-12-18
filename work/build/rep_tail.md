
> 4 项不通过的原因见 §4，**均未在包内修改**，按要求只做记录。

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
| CRLF | 修正前 2 个文件有（BRGX_Cheat 中英 loc 各 32 行），**已全部改为 LF** |
| 语言头 `l_english:` / `l_simp_chinese:` | 10/10 ✔ |

唯一发现的文本瑕疵（**不影响加载，只影响 tooltip 显示**）：
`tno_ordensstaat_ext` 里 3 个 `add_tech_bonus` 的 `name` 没有对应 loc 键，游戏内会直接
显示原始键名而不是可读文字：

- `ordensstaat_ext_armor_bonus`（`tno_burgundy.txt`，装甲加成）
- `ordensstaat_ext_nuclear_bonus`（`tno_burgundy.txt`，核科技加成）
- `ordensstaat_ext_enrichment_bonus`（`ordensstaat_ext_decisions.txt`，浓缩加成）

属原 `tno_ordensstaat_ext` 子模组的既有问题，未改。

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
本环境与共享目录里都没有 TNO 源码（`brg_ordnung` 的 REPORT.md 声称已用 `core.zip`
核对过，但那批文件不在交付范围内）。这一项只能在游戏内看 `error.log` 是否有
`unknown country flag` 之类提示。

### 3.4 违禁词扫描

| 关键词 | 命中 | 位置 | 判定 |
| --- | --- | --- | --- |
| `end_game` | 0 | — | 通过 |
| `declare_war_on` | 0 | — | 通过 |
| `nuclearwar` | 0 | — | 通过 |
| `type = annex` | 1 | `tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48` | **不通过** |
| `annex_everything` | 1 | 同上 | **不通过** |
| `ragnarok` | 10 | `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:446-459` | **字面不通过（非功能性）** |

说明：

1. `annex_everything` 那一处是 `create_wargoal = { type = annex_everything target = BEL }`，
   位于「低地行动」事件 `ordensstaat_ext.2` 的选项 B。这是**造宣战借口**，不是直接吞并，
   但仍属需求里点名的 `annex_everything`，且是唯一一处会走向战争的新内容。
   不在需求允许范围内，**未修改**，交由你决定是否保留。
2. `ragnarok` 的 10 处全部是旧存档清理代码里的 flag 名（`BRGX_gp_ragnarok_seen` 等），
   只做 `has_country_flag` 判定与 `clr_country_flag` 清除，**没有任何核战/灭国效果**。
   字面上命中了关键词，功能上不是违禁内容。

---

## 4. 跨子模组不一致（发现问题，未静默修改）

### 4.1 【阻断级】`BRGX_oc_permanent_emergency` 只被读、从未被写

| 位置 | 内容 |
| --- | --- |
| 读取 | `BRGX_Epilogue/common/scripted_triggers/BRGX_ep_triggers.txt:47` |
| 读取 | `BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:285` |
| 实际写入 | `brg_ordnung/events/brg_ordnung_events.txt:403` 写的是 **`BRG_ord_permanent_emergency`**（少了 `X_oc`） |

后果：

- 「委员会轴」永远拿不到「永久紧急状态 → STRAINED」这条兜底，二次危机归零后
  委员会轴会按普通算法掉到 FAILED。
- 「生存与承认（结局 C）」的 `BRGX_ep_council_resolved_or_emergency` 兜底条件失效。
- 结局层认为永久紧急状态从未发生。

修复方向（供参考，本包未做）：把 `brg_ordnung` 里那处 `set_country_flag` 改成
`BRGX_oc_permanent_emergency`，或在 `BRG_ord_calc_axis` 里同时写两个旗标。

### 4.2 【阻断级】`BRGX_gp_conference_open` 是 180 天临时旗标

| 位置 | 内容 |
| --- | --- |
| 写入 | `BRGX_Global_Plan/events/zz_brgx_gp_events.txt:358` → `set_country_flag = { flag = BRGX_gp_conference_open days = 180 }` |
| 读取 | `BRGX_Epilogue/common/decisions/BRGX_ep_decisions.txt:5`（`BRGX_convene_conclave.visible`） |
| 读取 | `BRGX_Epilogue/common/decisions/categories/BRGX_ep_categories.txt:9` |

后果：会议窗口在「第 3 个区域计划完成」那一刻打开、180 天后自动关闭。而
`BRGX_success_ready` 要求三轴都不 FAILED 且总分 > 59，通常要等第 4 个区域计划和
国策收束链跑完才达标。**只要第 4 个计划拖过 180 天，黑日会议按钮就永久消失**，
且没有第二次打开的机会（`BRGX_gp_converged_seen` 已置位）。

修复方向（供参考，本包未做）：把该处改成不带 `days` 的永久旗标，或在 Epilogue 里
改用 `BRGX_plan_converged` 作为可视条件。

### 4.3 【轻微】命名不统一：`bar` 与 `baer`

四个区域计划里，熊计划（Baer）的旗标混用两种写法：

- 计划本体与 ID：`BRGX_gp_active_bar`、`BRGX_gp_bar_complete`、`BRGX_gp_bar_ops`
- 停滞与闲置：`BRGX_gp_stall_baer`、`BRGX_gp_baer_idle`、`BRGX_plan_baer_done`

**用法上自洽**（每一处都成对出现，脚本校验未发现断裂），只是可读性差，未来改动容易
漏改一处。不影响本包运行。

### 4.4 【轻微】`BRGX_axis_council` 数值语义与说明文档不符

`brg_ordnung/REPORT.md` 写的是「3/2/1」，代码实际为
SECURED=3 / STRAINED=2 / FAILED=1，与文档一致；但 `BRGX_ep` 侧完全不读这个变量，
而是用 `BRG_ord_ordnung/treue/arbeit` 自己重算。两边口径目前**能对上**（阈值相同：
秩序 45–75、忠诚 40–80、劳动力 >39），属于重复实现而非冲突。若以后只改一边的阈值，
两套判定会分叉。

### 4.5 【轻微】`tno_burgundy.txt` 重声明了同一个 `focus_tree = { id = tno_burgundy_main }`

子模组没有用 `replace_path`，而是再次声明同名 `focus_tree` 并追加 34 个 focus，
同时重复声明了 TNO 的 7 条 `shared_focus`。这依赖「同名 focus_tree 会合并」的行为。
**本环境无 TNO 源码，无法静态确认合并后的结果**，必须进游戏确认：

- 34 个新国策是否出现在国策树左侧；
- `error.log` 里是否有 `duplicate focus tree` / `shared focus already exists` 一类提示。

---

## 5. 本包相对原始子模组做过的唯一改动（全部为格式，无逻辑）

| 文件 | 改动 | 前 → 后 |
| --- | --- | --- |
| `BRGX_Cheat/localisation/english/brgx_cheat_l_english.yml` | CRLF → LF | 32 个 CRLF → 0 |
| `BRGX_Cheat/localisation/simp_chinese/brgx_cheat_l_simp_chinese.yml` | CRLF → LF | 32 个 CRLF → 0 |
| `tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt` | CRLF → LF | 638 个 CRLF → 0 |
| `BRGX_Global_Plan/descriptor.mod` | 补 `path="mod/BRGX_Global_Plan"` | 无 → 有 |
| `BRGX_Epilogue/descriptor.mod` | 补 `path="mod/BRGX_Epilogue"` | 无 → 有 |
| `BRGX_Cheat/descriptor.mod` | 补 `path="mod/BRGX_Cheat"` | 无 → 有 |

除以上 6 个文件外，其余 55 个文件的字节内容与原始 zip 完全一致（已用 SHA256 逐文件比对）。
未改动：任何 trigger / effect / 数值 / 事件 / loc 文本、TNO 上游文件、
所有 `supported_version`、`gfx/`、`sound/`。

---

## 6. 仍需进游戏确认的项目（本报告不声称已验证）

用启动器加 `-debug` 起局，然后看 `logs\error.log`。按优先级：

1. **国策树是否合并**：34 个新国策是否出现；有无 duplicate focus tree 报错。（§4.5）
2. **全链是否走得通**：点「开挂菜单 → 第 7 个按钮一键全开」，然后看
   「召开黑日会议」是否出现、能否选到 A/B/C 三个结局。
3. **秩序委员会数值是否每月变化**：三个档位精神是否会自动替换；`BRG_ordnung.2`
   是否只在档位变化时弹一次。
4. **危机链**：秩序压到 15 以下连续两个月，是否走到 `BRG_ordnung.6` → `.7` →
   `BRGX_oc.500`；三条恢复决议完成两条是否触发 `BRGX_oc.501`。
5. **旧 GUI 是否消失**：装 `brg_ordnung_legacy_hide` 后旧国内窗口是否不可见；
   取消勾选后是否恢复。
6. **四个区域计划**：对应的全球 flag 出现后，四个计划的「启动」决议是否可用；
   阶段与终局的解锁顺序是否正确。
7. **loc 显示**：确认没有原始键名直接显示在界面上（除 §3.2 提到的 3 个 tech bonus）。

---

## 7. 交付物

| 文件 | 说明 |
| --- | --- |
| `BRG_Success_Pack.zip` | 解压到 `Hearts of Iron IV/mod/` 即可，根目录直接是 6 个文件夹 + 6 个 `.mod` + `README_安装说明.txt` + 本报告 |
| 包内 `README_安装说明.txt` | 安装路径、加载顺序、四类内容触发方式、已知风险 |

zip 大小与 SHA256 见交付消息（无法写进 zip 自身）。

---

## 8. 校验脚本

本报告全部结论由两个脚本产生，均已 `timeout` 包裹：

| 脚本 | 作用 |
| --- | --- |
| `validate.py` | 括号/引号平衡、ID 抽取与跨模组重复检测、loc 覆盖、BOM/CRLF、`if` 带 `limit` |
| `chaincheck.py` | 按需求逐项判定 67 条 flag/ID 链路，输出上表 |

运行方式：`timeout 180 python3 chaincheck.py <包目录>`。
