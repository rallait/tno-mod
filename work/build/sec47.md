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

ICON_TABLE_PLACEHOLDER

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

