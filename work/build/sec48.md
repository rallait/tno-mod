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

