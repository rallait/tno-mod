# 勃艮第成功线 全链整合包 —— 校验报告

日期：2026-12-19（第 2 版，含 3 处修复）
基准：TNO 1.10.0c / HOI4 1.20.*（`supported_version = "1.20.*"`）
性质：**纯静态校验**。本环境没有 HOI4 客户端，**没有做任何游戏内测试**，
所有结论均来自脚本解析与字符串链路追踪。

---

## 0. 结论摘要

| 项 | 结果 |
| --- | --- |
| 6 个子模组全部解包成功，均为「根 `.mod` + 同名文件夹」 | 通过 |
| 无多余嵌套层级（无需修正目录） | 通过 |
| 脚本语法（花括号/引号平衡、`if` 必带 `limit`） | 55 个脚本文件，0 处错误 |
| 跨子模组重复 ID（focus / event / decision / idea / scripted effect / trigger / loc key） | 0 |
| 中英 loc 键覆盖（每个新 ID 都有 `.t`/`.d`/选项文本） | 631 / 631，0 缺失 |
| UTF-8 BOM / CRLF | 通过（已统一为 LF） |
| 全链 flag 校验 78 项 | 75 通过，3 项不通过 |
| 3 处跨子模组不一致 | **已修复**（见 §4） |
| 可交付 | 是 |

剩余 3 项不通过**全部是违禁词的字面命中**（`annex_everything` 2 项、`ragnarok` 1 项），
按你的要求保留原样，只在 §3.4 注明性质，不视为缺陷。

---

## 1. 结构与 descriptor 校验

| 子模组 | zip 结构 | 根 `.mod` | `descriptor.mod` | `supported_version` | `dependencies` | `replace_path` |
| --- | --- | --- | --- | --- | --- | --- |
| tno_ordensstaat_ext | 根 `.mod` + 目录 ✔ | ✔ `path="mod/tno_ordensstaat_ext"` | ✔ | 1.20.* | TNO | 无 |
| BRGX_Global_Plan | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_Global_Plan"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |
| brg_ordnung | 根 `.mod` + 目录 ✔ | ✔ `path="mod/brg_ordnung"` | ✔ | 1.20.* | TNO | 无 |
| brg_ordnung_legacy_hide | 根 `.mod` + 目录 ✔ | ✔ `path="mod/brg_ordnung_legacy_hide"` | ✔ | 1.20.* | TNO + BRG Ordnung (Core) | 无 |
| BRGX_Epilogue | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_Epilogue"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |
| BRGX_Cheat | 根 `.mod` + 目录 ✔ | ✔ `path="mod/BRGX_Cheat"` | ✔（已补 `path`） | 1.20.* | TNO | 无 |

- 六个 zip **都没有多套一层**，解压即得标准结构，未做目录搬迁。
- 全包 `replace_path` 出现次数：**0**。`brg_ordnung_legacy_hide` 是以同名文件覆盖
  TNO 的两个 `scripted_guis` 文件（覆盖式加载），不需要也不应该写 `replace_path`，
  因此不存在 `replace_path` 冲突。
- 3 个 `descriptor.mod` 原本缺 `path` 行（`.mod` 里有）。已补齐，使 6 个模块的
  `.mod` 与 `descriptor.mod` 完全一致。**此项仅为文件一致性，不影响游戏加载。**

---

## 2. 全链 flag / ID 校验（逐项）

判定方法：对包内全部 `.txt` 做 token 化解析，按「定义点 / 写入点 / 读取点」分别正则
追踪；脚本全部包在 `timeout 180` 下运行。第 8 组是本次 3 处修复的回归断言。

