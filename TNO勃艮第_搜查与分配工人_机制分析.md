# TNO 勃艮第「搜查」与「分配工人」机制分析

> 结论先行：这两个机制都不是原版 HOI4 的普通决议，而是 TNO 为勃艮第（BRG）单独做的两套 **scripted GUI（脚本界面）**，入口都在政治页（Politics）：
>
> - **「搜查」= THE INVESTIGATION（调查/证据板）**：围绕德格雷勒、夏洛曼、瓦隆、红罂粟四条线，花“情报”逐个线索做行动（搜查宿舍、突袭住宅、装窃听器等），推进到后期清洗行动。
> - **「分配工人」= The Domestic Situation（国内局势）里的熟练工人/安全警察调配**：把“熟练工人”和“安全警察”在各省之间搬来搬去，用工人瞬间修基建、工厂、城市，同时维持警察/工人比例，否则忠诚度会倒向军团并可能引发崩溃。
>
> 两者都深度绑定国策树、内战/崩溃剧情和勃艮第经济雏形。**只删界面不改底层，会留下“看不见但仍在跑的月度结算”，反而更容易出错；最小安全方案是“隐藏入口 + 自动兜底”，而不是删除文件。**

---

## 0. 资料来源与版本说明（重要）

- 原任务给出的 `rallait/tno-mod` 仓库当前访问返回 404（需要登录/已转私有），Release 的 `core.zip` 无法直接下载。
- 本报告改用公开镜像（Skymods → ShareMods）的 **TNO 完整包 1.9.0a**（descriptor 内 `version="1.9.0a"`，`supported_version="1.17.*"`，压缩包约 2.41 GB）做静态定位；已实际解包核对脚本内容。
- 目标环境是 **TNO 1.10.0c / HOI4 1.20.***。两版之间勃艮第这套系统的文件结构和 ID 大概率一致，但**数值、行号、个别 flag 可能被调整**。
- 因此在真正写子模组前，需要用用户 1.10.0c 安装目录中的同路径文件做一次 diff，或让用户补传 `core.zip`。本报告中的行号以 1.9.0a 为准，仅用于定位。

---

## 1. 这两个机制在游戏里分别是什么

### 1.1 「搜查」：THE INVESTIGATION（调查证据板）

| 项目 | 内容 |
|---|---|
| 玩家入口 | 政治页（Politics）里政府首脑旁的小按钮，图标 `GFX_BRG_Investigation_Opener`；提示键 `BRG_Investigation_Button_Tooltip_Scripted_Key` |
| 界面 | `TNO_Burgundy_Investigation_GUI_3_Options`（选目标）→ 各目标的证据板 `..._CHR / _RPY / _WLN / _GameStart` → 证据详情窗、行动窗 |
| 开启条件 | 完成国策 `BRG_unternehmen_ludwig` 后设置 `BRG_Investigating_DeGrelle`（调查德格雷勒）；完成 `BRG_the_stench_of_deceit` 后设置 `BRG_Post_DeGrelle_Investigations_Unlocked`（开放三支军团调查） |
| 关闭条件 | 完成国策 `BRG_A_New_Dawn` 后入口不再显示 |
| 主要成本 | 每次“行动/Operation”消耗 `BRG_Gathered_Intelligence`，数量 = 当前目标怀疑度（约 25–100）；行动后怀疑度再增加“当前怀疑度 ÷ 7” |
| 情报循环 | 每月 `+7` 情报（`BRG_Monthly_Intel_Gain`），上限 100；怀疑度每月自然 `-4`（德格雷勒线 `-2`） |
| 降低怀疑度 | 专门决议花 5/10 指挥点，并附带稳定度/战争支持惩罚；冷却 20 天 |
| 结果 | 解锁证据 flag；部分行动是必定失败/死胡同；最终产出用于 `BRG_the_final_moves` 之后的清洗行动（追捕瓦隆/夏洛曼/抵抗组织） |
| 节奏 | 点击行动后触发 `BRG_political.2`（“两周内汇报”），`BRG_political.3` 在 10 天后判定成功；失败/无线索走 `.4` / `.7` / `.9` |

玩家实际体验：**情报永远不够、怀疑度越查越高、每查一次要看一段事件文本，还要回去点“压低怀疑度”决议**。这就是“搜查”被觉得烦的主要来源。

关键 ID：

- 入口脚本：`TNO_Burgundy_Investigation_GUI_Open`
- 目标选择：`TNO_Burgundy_Investigation_GUI_3_Options`
- 证据板：`TNO_Burgundy_Investigation_GUI_CHR / RPY / WLN / GameStart`
- 行动执行：`BRG_Investigation_Launcher_effect`
- 成功结算：`BRG_Investigations_Operation_Sucsess_Unlocker_Effect`
- 月度结算：`BRG_Investigations_Monthly_Calculations`
- 关键 flag：`BRG_Investigating_DeGrelle`、`BRG_Post_DeGrelle_Investigations_Unlocked`、`BRG_Investigation_*_open_flag`

### 1.2 「分配工人」：The Domestic Situation（熟练工人/安全警察调配）

| 项目 | 内容 |
|---|---|
| 玩家入口 | 政治页的“Assess the Domestic Situation”按钮（`TNO_Burgundy_Domestic_GUI_Opener`，提示 `BRG_Domestic_Gui_TT`） |
| 界面 | 勃艮第/法国各省地图；点一个省打开 `TNO_Burgundy_Domestic_GUI_State_Window`，里面有 Officers（安全警察）和 Skilled Laborers（熟练工人）两组 +/- 与 Transfer 按钮 |
| 开启条件 | `tag = BRG`，且没有 `BRG_domestic_GUI_disabled`；每局由 `BRG_Domestic_GUI_Initialize` 初始化 |
| 转移成本 | 转移本身不花资源；但每建一个项目会从该省扣除工人 |
| 建设项目成本 | 基础设施 6,000 工人；建筑槽 9,000；工厂 15,000（实际随机建成兵营/监狱并增加隐藏产能）；Brutalist City 20,000；热电厂 10,000（全部瞬间建成） |
| 决议成本 | `common/decisions/TNO_BRG.txt` 里另有 5,000–12,500 工人 + 25–100 政治点的全国性决议（加速生产、额外工厂产出、核计划等） |
| 关键比例 | 默认 1 名警察管理 2 名工人（`BRG_Cop_To_Worker_Ratio = 2`）；国策/事件可提高或降低 |
| 失败惩罚 | 某省 `警察数 × 比例 < 工人数` → 该省获得 `BRG_State_Doesnt_Have_Enough_Cops`；忠诚度从 Himmler 倒向军团/抵抗组织，地图上出现紫色覆盖 |
| 长期后果 | 忠诚度失控 + 丢失省份 → `BRG_Revolt_Calculation` → 崩溃警告/内战（`BRG_Fire_Revolt`、`BRG_collapse.101`） |
| 循环 | 每省每月工人 `+500`（法国省份）或 `+1,000`（核心省份）；全国警察每月 `+1,000`；全国工人储备上限 40,000；单省工人上限 90,000 |

玩家实际体验：**要不断把工人从储备搬到省里、再把警察搬过去压住，稍微忘记就会紫色/叛乱**。这是“分配工人”被觉得烦的主要来源。

关键 ID：

- 入口/主界面：`TNO_Burgundy_Domestic_GUI_Opener`、`TNO_Burgundy_Domestic_GUI`
- 省份窗口：`TNO_Burgundy_Domestic_GUI_State_Window`
- 工人转移：`BRG_DomesticGUI_Plus_State_Workers_click`、`BRG_DomesticGUI_Minus_State_Workers_click`
- 警察转移：`BRG_DomesticGUI_Plus_State_click`、`BRG_DomesticGUI_Minus_State_click`
- 建设项目：`BRG_DomesticGUI_Infra_Button_click`、`_Slots_`、`_Factory_`、`_City_`、`_Extra_Button_1_`
- 月度结算：`BRG_Domestic_Monthly_Pops_Update`、`BRG_Updating_State_Pops_Overlays`
- 关键变量：`BRG_Skilled_Worker_Pop`、`BRG_Skilled_Worker_National_Pop_Reserve`、`BRG_Cops_Pop_State_Counter`、`BRG_Cop_To_Worker_Ratio`

---

## 2. 对应的脚本、界面、本地化文件与关键 ID

以下路径均相对于 TNO 模组根目录 `The New Order Last Days of Europe/`。

### 2.1 脚本界面（真正的“入口”）

| 文件 | 大小 | 作用 |
|---|---:|---|
| `common/scripted_guis/TNO_Unsuspecting_Domestic_GUI.txt` | 31 KB | 国内局势 GUI 的显示条件、按钮效果、工人/警察转移逻辑 |
| `common/scripted_guis/TNO_Unsuspecting_Investigation_GUI.txt` | 75 KB | 调查 GUI 的显示条件、目标选择、证据行动点击逻辑 |

关键位置：

- 国内 GUI 入口显示条件：`TNO_Unsuspecting_Domestic_GUI.txt:3-38`（`visible` 检查 `tag = BRG` 与 `BRG_domestic_GUI_disabled`）
- 国内 GUI 主窗口：同文件 `40-531`
- 省份窗口与转移逻辑：同文件 `533-875`（工人 +/- 在 `697-777`，建设项目在 `778-873`）
- 调查 GUI 入口：`TNO_Unsuspecting_Investigation_GUI.txt:2-58`（`visible` 只检查 `tag = BRG` 和未完成 `BRG_A_New_Dawn`）
- 目标选择：同文件 `60-105`
- 各证据板：同文件 `107` 起（CHR / RPY / WLN / GameStart）

### 2.2 界面布局与图标

| 文件 | 大小 | 作用 |
|---|---:|---|
| `interface/Burgundy/TNO_Burgundy_Investigation_GUI.gui` | 36 KB | 调查窗口布局（入口按钮、三目标、证据板、行动窗） |
| `interface/Burgundy/TNO_Burgundy_Investigation_GUI.gfx` | 11 KB | 调查窗口用到的 sprite 定义 |
| `interface/Burgundy/TNO_Burgundy_Domestic_GUI.gui` | 17 KB | 国内局势窗口布局（地图、省份窗、工人/警察按钮、建设按钮） |
| `interface/Burgundy/TNO_Burgundy_Domestic_GUI.gfx` | 18 KB | 国内局势窗口 sprite 定义 |
| `gfx/interface/...` | — | 按钮、地图、省份覆盖图等贴图，不建议动 |

### 2.3 决议与分类

| 文件 | 大小 | 作用 |
|---|---:|---|
| `common/decisions/TNO_BRG.txt` | 116 KB | 勃艮第全部决议：国内局势决议、调查相关决议、后期清洗行动 |
| `common/decisions/categories/TNO_burgundy_categories.txt` | 3.8 KB | 决议分类的显示条件（`BRG_domestic_gui`、`BRG_Investigations_Decisions_Category`、`BRG_operations_category` 等） |

关键位置：

- `BRG_domestic_gui` 分类：`TNO_burgundy_categories.txt:7-26`
- `BRG_Investigations_Decisions_Category`：同文件 `28-46`
- `BRG_operations_category`（后期清洗行动）：同文件 `139-153`
- 国内局势决议组：`TNO_BRG.txt:237-558`
- 调查相关决议组：`TNO_BRG.txt:567` 起
- 后期清洗行动：`TNO_BRG.txt:1376` 起

### 2.4 脚本效果与触发器

| 文件 | 大小 | 作用 |
|---|---:|---|
| `common/scripted_effects/TNO_Burgundy_scripted_effects.txt` | 146 KB | 核心逻辑：月度脉冲、工人/警察结算、调查启动、成功结算、崩溃/起义 |
| `common/scripted_effects/TNO_Burgundy_Domestic_GUI_scripted_effects.txt` | 7 KB | 国内 GUI 初始化、钳制、法国省份加入 |
| `common/scripted_effects/TNO_Burgundy_Econ_scripted_effects.txt` | 5 KB | 与工人/经济联动的动态修正 |
| `common/on_actions/TNO_Burgundy_on_actions.txt` | 16 KB | 开局初始化所有变量（情报、怀疑度、工人、警察） |

关键位置：

- 月度脉冲 `BRG_monthly_pulse_effect`：`TNO_Burgundy_scripted_effects.txt:7-37`
- 工人/警察比例与忠诚度结算 `BRG_Updating_State_Pops_Overlays`：同文件 `43-388`
- 起义计算 `BRG_Revolt_Calculation`：同文件 `394-417`
- 月度人口/工人更新 `BRG_Domestic_Monthly_Pops_Update`：同文件 `707` 起
- 调查启动与情报/怀疑度扣减 `BRG_Investigation_Launcher_effect`：同文件 `4327-4441`
- 月度情报/怀疑度变化 `BRG_Investigations_Monthly_Calculations`：同文件 `4463-4491`
- 成功结算 `BRG_Investigations_Operation_Sucsess_Unlocker_Effect`：同文件 `2457` 起
- 开局变量：`TNO_Burgundy_on_actions.txt:89-102`（情报/怀疑度）、`144-169`（工人/警察）、`236-243`（后期行动）

### 2.5 事件

| 文件 | 大小 | 作用 |
|---|---:|---|
| `events/TNO_BurgundyDomesticEvents.txt` | 191 KB | 调查开始/成功/失败、崩溃、停电、起义等全部相关事件 |

关键事件：

- `BRG_political.2`：行动开始，提示“两周内汇报”
- `BRG_political.3`：成功结算（调用 `BRG_Investigations_Operation_Sucsess_Unlocker_Effect`）
- `BRG_political.4`：失败
- `BRG_political.7`：成功但没有新线索
- `BRG_political.9`：进一步确认已有发现
- `BRG_political.11`：开放红罂粟（抵抗组织）调查
- `BRG_novak_barbie.6`：停电事件中设置 `BRG_domestic_GUI_disabled`（游戏自带的“关闭国内 GUI”开关）
- `BRG_unlock.1`：设置 `BRG_Disable_Opening_Decisions`（隐藏开局阶段的国内决议分类）

### 2.6 本地化

| 文件 | 大小 | 作用 |
|---|---:|---|
| `localisation/english/TNO_Burgundy_l_english.yml` | 793 KB | 英文文本；汉化包对应 `localisation/simp_chinese/` 下的同名/同类文件 |

关键键：

- `BRG_domestic_gui` / `BRG_domestic_gui_desc`：`TNO_Burgundy_l_english.yml:1887-1888`
- `BRG_Info_Button_Domestic_GUI`：同文件 `1892`（解释熟练工人/警察/比例）
- `BRG_DomesticGUI_Total_Reserves`、`..._Workers`、`..._Workers_Transfer`：同文件 `2000-2010`
- `BRG_Investigation_Button_Tooltip_Scripted_Key`、`BRG_Investigation_Open_Button_Tooltip`：同文件 `595-596`
- `Burgundy_GUI_3_Title_tt`（THE INVESTIGATION）：同文件 `1871`
- 各证据行动名：同文件 `603` 起（如 `BRG_RPY_Evidence_1_Action_1: "Search the Worker Dorms"`）

### 2.7 国策入口与阶段

| 国策 ID | 作用 |
|---|---|
| `BRG_unternehmen_ludwig` | 开启德格雷勒调查，设置 `BRG_Investigating_DeGrelle` |
| `BRG_the_stench_of_deceit` | 开放三支军团调查，设置 `BRG_Post_DeGrelle_Investigations_Unlocked`、`BRG_Revolt_Possible` |
| `BRG_setting_the_trap` | 开启后期清洗行动，设置 `BRG_Operations_Begun` |
| `BRG_the_final_moves` | 解锁追捕目标决议 |
| `BRG_a_thousand_years_secured` | 结束清洗，清除 `BRG_Operations_Unlocked` |
| `BRG_A_New_Dawn` | 调查入口最终消失 |

对应文件：`common/national_focus/tno_burgundy_domestic_political.txt`（关键行 18-33、176-196、505-523、554、721）

---

## 3. 与 TNO 其他系统的耦合点和删除风险

| 系统 | 耦合方式 | 直接删掉会发生什么 |
|---|---|---|
| 勃艮第经济 | 工人是“瞬间建成基建/工厂/城市/电厂”的唯一货币；`BRG_Rodomo_*` 动态修正与工人数挂钩 | 经济几乎停摆；AI 也会变弱；后期国策给的建筑奖励失去意义 |
| 稳定度/战争支持 | 降低怀疑度决议、调查失败事件、工人/警察失衡都会扣稳定度/战争支持 | 删掉后勃艮第会明显变简单，原设计的“高压统治代价”消失 |
| 政治点/指挥点 | 国内决议花 25–100 政治点；调查压怀疑度花 5/10 指挥点 | 资源压力消失，节奏变快 |
| 国策树 | 调查证据 flag 是 `BRG_the_final_moves`、`BRG_pursue_*`、清洗国策的前置；工人系统与 `BRG_expand_the_camps`、`BRG_sonnenfinsternis` 等联动 | 只隐藏界面不补 flag，中后期国策会卡住；AI 也会卡 |
| 占领/抵抗 | 各省 `HimmlerSupport / WalloonSupport / LangemarckSupport / CharlemagneSupport / ResistanceSupport` 由工人/警察比例和调查结果驱动 | 忠诚度不再变化，内战/崩溃分支永远不触发，或反向永远触发 |
| 内战/崩溃剧情 | `BRG_Revolt_Calculation`、`BRG_Fire_Revolt`、`BRG_collapse.101`、`BRG_novak_barbie.*` | 直接破坏勃艮第 1969–1970 的核心叙事线 |
| 事件/AI | 大量事件检查 `BRG_Skilled_Worker_Pop`、`BRG_Cops_Pop_State_Counter`、`BRG_*_Sus` | 变量缺失会报错或条件永远为假；AI 行为异常 |
| GUI/脚本引用 | `.gui` 与 `scripted_guis` 按 window_name 绑定；删文件会留下空引用 | 打开政治页/调查时可能报 missing window 或按钮失效 |

**一句话：这两个机制不是“独立小游戏”，而是勃艮第的经济底层 + 忠诚度底层 + 中后期国策前置。删除风险高，隐藏/自动化风险低。**

---

## 4. 去掉、简化或替换的最小改动方案（独立子模组，不改 TNO 原文件）

### 4.0 原则

1. 子模组加载顺序必须在 TNO 主模组和汉化包之后。
2. 只新增文件，不改 TNO 目录；用“同名 ID 覆盖”或“利用 TNO 已有的开关 flag”。
3. 不删除任何 TNO 文件；不整体 `replace_path` 大目录（会把 TNO 内容一并顶掉）。
4. 先做“简化”，确认稳定后再考虑“隐藏入口”。

### 4.1 方案 A（推荐，低风险）：保留界面，去掉资源管理和惩罚

适合“不喜欢 micro，但还想看剧情/建东西”的情况。

| 改动 | 文件 | 具体做法 |
|---|---|---|
| 工人自动兜底 | 覆盖 `BRG_monthly_pulse_effect` | 复制原 31 行，在末尾加 `BRG_QOL_Workers_Autopilot = yes` |
| 自动兜底逻辑 | 新增 `BRG_QOL_Workers_Autopilot` | 每月把每省 `BRG_Cop_To_Worker_Ratio` 至少设为 10，`HimmlerSupport` 至少 60，警察月收入提高，工人月增长提高 |
| 调查免费/即时 | 覆盖 `BRG_Investigation_Launcher_effect` | 不再扣情报、不再加怀疑度，直接 `country_event = { id = BRG_political.3 days = 1 }` |
| 保留入口 | 不改 GUI | 玩家仍可打开调查看文本，但每次行动都成功且无成本 |

效果：

- 不需要再搬工人/警察，也不会因为忘记而紫色/叛乱。
- 调查不再需要刷情报、压怀疑度；点一次行动，第二天出结果。
- 国策 flag 仍按原逻辑产出，不会卡国策。
- 改动量最小，回退容易。

风险：

- 覆盖 `BRG_monthly_pulse_effect` / `BRG_Investigation_Launcher_effect` 依赖 HOI4 的“同名脚本效果后加载覆盖”。需要在 `error.log` 确认没有 duplicate 报错，且实际生效。
- 若 1.10.0c 改了这两个效果的名字/结构，需要按新文件调整。
- 如果实测发现同名覆盖不生效，退路是：复制整个 `common/scripted_effects`（190 个文件、约 15.2 MB）并加 `replace_path="common/scripted_effects"`；这只是文件拷贝，不改 TNO 原目录，但体积大、跨版本维护成本高。更稳妥的是先只做“自动兜底”，不改调查逻辑。

### 4.2 方案 B（中等风险）：隐藏两个入口，自动补关键 flag

适合“眼不见为净，但不想破坏国策”的情况。

| 目标 | 做法 |
|---|---|
| 隐藏国内 GUI | 设置 TNO 已有的 `BRG_domestic_GUI_disabled`（只在 `TNO_Unsuspecting_Domestic_GUI.txt:8-11`、`45-49` 两处被检查，副作用最小） |
| 隐藏调查 GUI | 覆盖 `TNO_Burgundy_Investigation_GUI_Open`，把 `visible` 改为 `always = no`；若同名覆盖不生效，则复制整个 `common/scripted_guis`（128 个文件、1.76 MB）并加 `replace_path="common/scripted_guis"` |
| 防国策卡住 | 在 `BRG_the_stench_of_deceit` 完成后补齐 `BRG_Post_DeGrelle_Investigations_Unlocked`、`BRG_Unlocked_RPY_Investigation`；在 `BRG_the_final_moves` 前补齐 `BRG_Charla_Final_Pieces = 2`、`BRG_RPY_Has_Henri_Evidence`、`BRG_WLN_Has_Lions_Den_Evidence` |
| 防经济崩 | 用动态修正补偿被隐藏的建设按钮（如 construction speed +15%、factory output +10%），或用月度事件自动给建筑 |
| 防忠诚崩 | 同方案 A 的 `BRG_QOL_Workers_Autopilot` |

注意：

- **不要**用 `BRG_Blackout` / `BRG_collapsed` 来“隐藏界面”。这两个 flag 会触发停电、 demilitarized zone、崩溃剧情等一串后果。
- 隐藏调查后，`BRG_A_New_Dawn` 之前的剧情文本仍在事件里，但玩家看不到证据板；如果用户在意剧情，方案 A 更合适。

### 4.3 方案 C（高风险，不建议）：彻底删掉两套系统

需要同时：

- 删除/停用两个 scripted GUI、两个 `.gui`、相关决议分类；
- 把所有调查证据 flag 改成按月自动发放；
- 把工人系统替换成被动经济修正；
- 重写 `BRG_Revolt_Calculation` 和依赖忠诚度的事件；
- 处理 AI 行为与存档兼容。

这已经不是“最小改动”，而是重做勃艮第内政，容易造成国策卡死、事件空引用、AI 崩坏。

### 4.4 子模组文件清单（按方案 A）

```text
tno_brg_qol/
├─ descriptor.mod
├─ common/
│  └─ scripted_effects/
│     └─ brg_qol_effects.txt        # 覆盖 BRG_monthly_pulse_effect / BRG_Investigation_Launcher_effect
│                                   # 新增 BRG_QOL_Workers_Autopilot
└─ localisation/
   └─ simp_chinese/
      └─ brg_qol_l_simp_chinese.yml # 仅当新增提示文本时需要；不新增则不建
```

`descriptor.mod` 示例：

```text
name="TNO Burgundy QoL"
supported_version="1.20.*"
dependencies={
    "The New Order: Last Days of Europe"
}
```

不需要 `replace_path`；不需要 gfx。

如果方案 B 需要覆盖调查 GUI，再增加：

```text
├─ common/
│  └─ scripted_guis/
│     └─ brg_qol_investigation_gui.txt
```

若同名覆盖失败，才退化为“复制整个 `common/scripted_guis` + `replace_path`”，此时子模组体积约 1.8 MB。

### 4.5 验证方法

1. 启动器只开 TNO + 汉化 + 本子模组，顺序在最后。
2. 用 `-debug` 启动，开一局勃艮第，跑 1962–1972。
3. 检查 `Documents/Paradox Interactive/Hearts of Iron IV/logs/error.log`：
   - 不应有 `duplicate scripted effect` / `unknown effect` / `missing window`；
   - 不应有 `BRG_Skilled_Worker_Pop` 相关空引用。
4. 游戏内检查：
   - 政治页国内按钮/调查按钮是否符合预期；
   - 工人/警察不再出现紫色；
   - 完成 `BRG_unternehmen_ludwig`、`BRG_the_stench_of_deceit`、`BRG_setting_the_trap` 后国策树不卡；
   - 1969–1970 崩溃/内战剧情仍能触发（或按预期不触发）。

---

## 5. 待确认项

1. **「搜查」具体指哪一个？**
   - A. 政治页的 THE INVESTIGATION 证据板（本报告 1.1）；
   - B. 后期 `BRG_operations_category` 里的“清洗行动/准备工作”决议（`BRG_the_final_moves` 之后）；
   - C. 两者都算。
   建议用户截一张政治页/调查界面的图，或在游戏内看按钮提示文字。

2. **「分配工人」具体指哪一层？**
   - A. 国内局势 GUI 里把 Skilled Laborers 在省之间 Transfer；
   - B. 花工人解锁的全国性决议（Accelerate Weapons Production 等）；
   - C. 两者都算。

3. **不喜欢的具体点是什么？**
   - 操作太繁琐（点太多次）？
   - 惩罚太隐蔽/太狠（忘记派警察就叛乱）？
   - 数值不透明（不知道要多少警察）？
   - 剧情/设定不喜欢？
   这决定是“自动化”还是“彻底移除”。

4. **版本核对**：需要用户 1.10.0c 的以下文件（或 `core.zip`）做 diff：
   - `common/scripted_guis/TNO_Unsuspecting_Domestic_GUI.txt`
   - `common/scripted_guis/TNO_Unsuspecting_Investigation_GUI.txt`
   - `common/scripted_effects/TNO_Burgundy_scripted_effects.txt`
   - `common/decisions/TNO_BRG.txt`
   - `common/decisions/categories/TNO_burgundy_categories.txt`
   - `events/TNO_BurgundyDomesticEvents.txt`

5. **是否接受“自动赢”**：方案 A 会让调查无成本、工人无惩罚，勃艮第会明显变简单；用户是否接受这种平衡变化，还是希望保留一定压力但减少点击？

6. **存档兼容**：是只开新档，还是要在已有存档上生效？已有存档中变量/flag 可能已经处于中间状态，隐藏 GUI 后需要额外兜底。

7. **汉化包版本**：如果新增提示文本，需要确认汉化包的 loc 键命名习惯，避免覆盖或缺失。

---

## 附录：关键证据摘录

### A. 国内 GUI 的“关闭开关”已经存在

`common/scripted_guis/TNO_Unsuspecting_Domestic_GUI.txt:8-11`：

```text
visible = {
    tag = BRG
    NOT = { has_country_flag = BRG_domestic_GUI_disabled }
}
```

同文件 `45-49` 的主窗口也检查同一个 flag。该 flag 只在停电事件 `BRG_novak_barbie.6` 中设置，说明它是官方预留的“关闭国内 GUI”开关。

### B. 调查入口的显示条件

`common/scripted_guis/TNO_Unsuspecting_Investigation_GUI.txt:7-14`：

```text
visible = {
    AND = {
        tag = BRG
        NOT = {
            has_completed_focus = BRG_A_New_Dawn
        }
    }
}
```

没有类似 `BRG_..._disabled` 的开关，所以隐藏调查入口需要覆盖 scripted GUI 或界面文件。

### C. 调查行动的成本与怀疑度

`common/scripted_effects/TNO_Burgundy_scripted_effects.txt:4355-4361`：

```text
round_variable = BRG_Temp_Sus_Calc_Var
set_variable = { BRG_Used_Intel_In_Operation = BRG_Temp_Sus_Calc_Var }
subtract_from_variable = { BRG_Gathered_Intelligence = BRG_Used_Intel_In_Operation }
set_variable = { BRG_Used_Intel_In_Operation = 0 }
```

同文件 `4365-4381`：行动后 `BRG_Degrelle_Sus += BRG_Degrelle_Sus / 7`，并 clamp 到 5–100。

### D. 工人/警察比例判定

`common/scripted_effects/TNO_Burgundy_scripted_effects.txt:56-80`：

```text
multiply_temp_variable = { BRG_Ratio_Check_Current_Cops = BRG_Ratio_Check_Current_Ratio }
if = {
    limit = {
        AND = {
            check_variable = { BRG_Ratio_Check_Current_Cops < BRG_Ratio_Check_Current_Workers }
            ...
        }
    }
    set_state_flag = BRG_State_Doesnt_Have_Enough_Cops
}
```

### E. 开局工人/警察数值

`common/on_actions/TNO_Burgundy_on_actions.txt:144-169`：

```text
set_variable = { BRG_Skilled_Worker_National_Pop_Reserve = 25000 }
set_variable = { BRG_Skilled_Worker_National_Pop_Change_Value = 1500 }
set_variable = { 6.BRG_Skilled_Worker_Pop = 45500 }
...
set_variable = { BRG_Cops_National_Reserve = 30000 }
set_variable = { BRG_Cops_Monthly_Gain = 1000 }
```

### F. 工人建设项目成本

`common/scripted_guis/TNO_Unsuspecting_Domestic_GUI.txt:778-873`：

- 基础设施：`subtract_from_variable = { BRG_Skilled_Worker_Pop = 6000 }`
- 建筑槽：`9000`
- 工厂：`15000`
- Brutalist City：`20000`
- 热电厂：`10000`

---

*报告基于 TNO 1.9.0a 静态脚本；所有改动方案均需在 1.10.0c 上实测后再交付。*
