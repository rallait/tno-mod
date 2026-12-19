# 勃艮第成功线 全链整合包 —— 校验报告

日期：2026-12-19（第 9 版 · 最终修复：根节点 tag 判定 + 坐标下移 + 诊断事件）
基准：TNO 1.10.0c / HOI4 1.20.*（`supported_version = "1.20.*"`）
性质：**纯静态校验**。本环境没有 HOI4 客户端，**没有做任何游戏内测试**，
所有结论均来自脚本解析与字符串链路追踪。

---

## 0. 结论摘要

| 项 | 结果 |
| --- | --- |
| 7 个子模组全部解包成功，均为「根 `.mod` + 同名文件夹」 | 通过 |
| 无多余嵌套层级（无需修正目录） | 通过 |
| 脚本语法（花括号/引号平衡、`if` 必带 `limit`） | 70 个脚本文件，0 处错误 |
| 跨子模组重复 ID（focus / event / decision / idea / scripted effect / trigger / opinion / loc key） | 0 |
| 中英 loc 键覆盖（每个新 ID 都有 `.t`/`.d`/选项文本） | 893 / 893，0 缺失 |
| UTF-8 BOM / CRLF | 通过（统一 LF） |
| 全链 flag 校验 134 项 | 130 通过，4 项不通过 |
| 3 处跨子模组不一致（第 2 版） | 已修复（见 §4.1–4.3） |
| 德国内战干涉 v1.2.1 并网 | 通过；新树分配条件已收口（见 §4.5），仍有 1 项违禁词命中与 2 项无法静态确认（见 §4.6） |
| tno_ordensstaat_ext 最终修复包 | 已替换（SHA1 核对通过）；根节点 `tag=BRG` 判定、坐标下移到 y 4~10、诊断事件 `.930`（见 §4.8.5） |
| converge 外部联动 | **已恢复为双通道**：4 个 plan flag 与 `BRGX_oc_crisis_resolved` 全部在读，写入侧 5/5 为 `set_country_flag`（见 §4.8.4） |
| 全包 idea 图标审计 | 81 个 idea 全部有 `picture`，0 缺失；31 个图标待 TNO 核对（见 §4.7.2） |
| 可交付 | 是 |

剩余 4 项不通过全部是关键词的字面命中：

| 命中 | 数量 | 性质 |
| --- | --- | --- |
| `declare_war_on` | 3（v1.2.0 新增） | 拆反海德里希同盟后恢复三方互战，照抄 TNO 自身处理方式，原样保留 |
| `annex_everything` / `type = annex` | 各 1 | 低地行动事件造宣战借口，原样保留 |
| `ragnarok` | 10 | 旧存档清理用的 flag 名，无核战效果，原样保留 |

---

## 1. 结构与 descriptor 校验

| 子模组 | 版本 | zip 结构 | 根 `.mod` | `descriptor.mod` | `supported_version` | `dependencies` | `replace_path` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| tno_ordensstaat_ext | 最终版 | 根 `.mod` + 目录 ✔ | ✔ `path="mod/tno_ordensstaat_ext"` | ✔ | 1.20.* | TNO | 无 |
| BRGX_Global_Plan | 0.1.0 | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_Global_Plan"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |
| brg_ordnung | 1.0.0 | 根 `.mod` + 目录 ✔ | ✔ `path="mod/brg_ordnung"` | ✔ | 1.20.* | TNO | 无 |
| brg_ordnung_legacy_hide | 1.0.0 | 根 `.mod` + 目录 ✔ | ✔ `path="mod/brg_ordnung_legacy_hide"` | ✔ | 1.20.* | TNO + BRG Ordnung (Core) | 无 |
| BRGX_Epilogue | 1.0.0 | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_Epilogue"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |
| **BRGX_GER_Intervention** | **1.2.1** | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_GER_Intervention"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |
| BRGX_Cheat | 1.0.0 | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_Cheat"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |

- 七个 zip **都没有多套一层**，解压即得标准结构，未做目录搬迁。
- 全包 `replace_path` 出现次数：**0**。`brg_ordnung_legacy_hide` 是以同名文件覆盖
  TNO 的两个 `scripted_guis` 文件（覆盖式加载），不需要也不应该写 `replace_path`。
- `BRGX_GER_Intervention` 由 v1.0.0 升级到 **v1.2.0**，再微调到 **v1.2.1**：旧目录整份删除、
  新目录整份替换，根 `.mod` 保留（其中 `path` 原本就有，未改动）。文件数由 10 增至 13
  （新增 `common/national_focus/`、`common/on_actions/`、`common/ai_strategy/`）。
- v1.2.1 只动两处：`descriptor.mod` 的 `version` 由 `1.2.0` 改为 `1.2.1`（并补 `path`），
  以及 `BRGX_HGR_civil_war_tree.txt` 的 `country` 块加了支持条件（见 §4.5）。

---

## 2. 全链 flag / ID 校验（逐项）

判定方法：对包内全部 `.txt` 做 token 化解析，按「定义点 / 写入点 / 读取点」分别正则
追踪；脚本全部包在 `timeout 180` 下运行。第 8 组是第 2 版 3 处修复的回归断言，
第 9 组是德国干涉模块的基础断言，第 10 组是 v1.2.x 新增内容的专项断言（22 条）。

