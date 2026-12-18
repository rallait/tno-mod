# TNO「全球计划」（Globalplan）考据与恢复可行性报告

> 报告日期：2026-12-18  
> 资料基线：TNO 1.10.0c `core.zip`（Release v1.0.0，约 63 MB，解压 8,096 个文件）＋ 2020-10 旧版本地化快照 ＋ TNO Bug Tracker ＋ TNOpediA ＋ 勃艮第重做设计文档  
> 范围：只讨论游戏架空设定与脚本实现，不评价现实政治。

**可信度标记**：A＝脚本/本地化直接证据；B＝官方 changelog / bug tracker；C＝设计文档 / 社区资料；D＝推断，需旧版源文件验证。

---

## 0. 结论摘要

1. **「全球计划」不是德国国策，也不是通用机制，而是勃艮第骑士团国（`BRG`）在旧版 TNO 中的一套全球颠覆与终局系统。** 它属于希姆莱/勃艮第体制路线，核心目标是：通过区域代理战争和情报破坏，把世界推向全球热核战争（Ragnarök），让勃艮第的“纯净”核心在阿尔卑斯掩体中幸存并继承世界。
2. **旧版实现由三层组成**：① `Globalplan` 区域计划系统（8 个区域计划＋入门计划 Elefant）；② 独立的核计划/`Gjallarhorn`/`Ragnarök` 终局链；③ TNO 通用 WW3/`nuclearwar` 事件。
3. **旧版完成度并不平均**：Elefant、Wolf、Kondor、Adler、Bär、Puma 有大量国策、决议和事件；Löwe、Sonne、Drache 基本只有 GUI 占位，属于未完成骨架。
4. **当前 1.10.0c 已把全球计划整体移除**，只保留 `Fall Elefant`（南非战争代理决议）和核试验/`Gjallarhorn` 残片。勃艮第主线已改为“渗透并颠覆德国、1968—1970 年寻机政变”，不再是全球核毁灭。
5. **可以通过独立子模组恢复/重做，但应使用 `BRGX_` 新前缀，不改 TNO 核心文件。** 最小可行方案（MVP）建议只做“决议＋事件＋月度补给”的 4 个区域计划，不恢复旧 GUI；若要加国策，只需覆盖 17 行的 `tno_burgundy.txt`，不要覆盖 1,430 行的共享国策树。

**给策划的一句话**：如果只想让玩家重新体验旧版全球计划，做“决议＋事件”子模组即可；如果要把“全球核毁灭”重新写成勃艮第正史，就必须同时重写当前“政变德国”主线，否则两条终局会互相打架。

---

## 1. 「全球计划」的定义与剧情定位

### 结论

- **归属**：勃艮第骑士团国（`BRG`），希姆莱的勃艮第体制路线；不是德国四条内战路线中的任何一条。
- **性质**：既是叙事终局，也是玩法系统。玩家通过“区域计划”在非洲、意大利势力范围、伊比利亚、德国、俄罗斯、英国、日本、中国、美国制造危机，最终触发全球核战争。
- **剧情定位**：旧版把希姆莱塑造成“主动毁灭世界”的超级反派；全球计划就是他越过德国、直接操纵全球局势的工具。当前版本则把目标收缩为“先夺取德国”，全球核毁灭被移出正史。
- **术语**：文件内主要使用 `Globalplan`；`Weltplan` 是社区/设定概括，旧本地化中没有出现该词。中文“全球计划”是社区常用译名，未能在当前汉化包中核实官方用词（`TNO.zip` 下载失败，见第 5 节）。

### 依据

- 旧版本地化中，总览类别、计划名、GUI、事件全部挂在 `BRG_` 命名空间下，例如：
  - `BRG_globalplan_overview_category`
  - `BRG_globalplan_overview_category_desc`
  - `BRG_GUI_Info_tt`
  - `BRG_globalplan_wolf` / `BRG_globalplan_kondor` / `BRG_globalplan_adler` / `BRG_globalplan_bar` / `BRG_globalplan_puma`
- 旧版总览文本明确写到：计划锁定—投资—激活—在目标区域用国策和决议影响事件—区域操作能力耗尽后计划完成。
- 旧版核计划事件写到 `Operation Ragnarök`、`global thermonuclear war`、`Gjallarhorn` 死手开关，以及 `Niflheim`、`Jörmungand`、`Donar` 三个核投送项目。
- 当前 1.10.0c 的勃艮第主线文件只保留 `BRG_globalplan_elefant`，其余计划没有脚本定义；这与“全球计划已被移除”的判断一致。

### 风险 / 待确认

- `Weltplan` 不是文件内术语，引用时建议写成“Globalplan（社区常称 Weltplan/全球计划）”。
- 旧版全球计划究竟算“正史终局”还是“可选的疯狂路线”，官方没有留下完整说明；目前只能从旧文本和重做文档推断。

---

## 2. 原版实现范围

### 2.1 总览与运行机制

旧版 `Globalplan` 不是单纯的国策树，而是一套带资源、冷却和阶段状态的“全球颠覆”小系统。

| 机制 | 旧版表现 | 证据级别 |
|---|---|---|
| 总览入口 | 一个 `BRG_globalplan_overview_category` 决策类别，列出各计划状态 | A |
| 计划数量 | GUI 列出 8 个：Wolf、Kondor、Adler、Löwe、Bär、Sonne、Drache、Puma | A |
| 入门计划 | `Elefant`（非洲/南非战争）更早出现，常被玩家视为全球计划的第一阶段 | A |
| 锁定与激活 | 计划先锁定；满足条件后可用“激活”决议；激活消耗资源 | A |
| 同时进行 | 同一时间只能激活一个计划 | A |
| 激活成本 | 约 500 步兵装备、50 支援装备、100 政治力，以及一笔“补给”库存 | A |
| 月度补给 | 每月消耗补给；稳定度/战争支持度低于 50% 时消耗增加；计划持续月数越多，消耗越高 | A/B |
| 失败后果 | 补给耗尽会对稳定度造成严重后果 | A |
| 取消 | 可随时取消，返还部分初始投资；再次激活需要等 6 个月 | A/B |
| 完成 | 目标区域的操作能力耗尽后，计划无论表现如何都会完成 | A |
| AI | 旧版 AI 会使用全球计划；1.0.5c 起关闭了勃艮第 AI 的全球计划决议 | B |

旧版总览文本的关键句（意译）：

> 锁定中的全球计划需要大量投资和准备才能激活。激活后，可以用国策和决议影响其他地区的事件。目标区域的操作能力耗尽后，计划就会完成。

旧版 GUI 文本中还直接引用了这些变量名，可作为重做时的命名参考：`BRG_supplies`、`BRG_supply_consumption`、`BRG_additional_supply_consumption`、`BRG_gp_months_counter`、`BRG_gp_activation_cost`。

### 2.2 八个区域计划

| 代号 | 中文含义 | 目标区域 | 主要手段 | 旧版完成度 |
|---|---|---|---|---|
| `Elefant` | 大象 | 非洲/南非战争 | 向南非战争各方送枪、破坏刚果/安哥拉/南非/美国 | 最高，当前版本仍残存 |
| `Wolf` | 狼 | 意大利势力范围、黎凡特、埃及、东非 | 挑动意大利—土耳其冲突、扶植埃及法鲁克腐败、破坏东非殖民地 | 高，30+ 国策、`BRG_wolf.1—102` 事件 |
| `Kondor` | 秃鹫 | 伊比利亚、阿尔及利亚、摩洛哥 | 资助 CNT-FAI/ETA/FSLP/TBA、控制阿斯图里亚斯营、引爆伊比利亚战争 | 高，20 国策、`BRG_kondor.1—25` 事件 |
| `Adler` | 鹰 | 德国 | 按 Speer/Bormann/Göring 分支破坏稳定、操纵媒体与军工、诱导德国对外冒险 | 高，28 国策、`BRG_adler.1—16` 事件 |
| `Bär` / `Braunbär` | 熊/棕熊 | 俄罗斯 | 扶植维亚特卡“沙皇”、破坏 Komi/Samara/雅利安兄弟会/WRRF、操纵乌拉尔争夺 | 高，23 国策、约 40 决议、`BRG.5000—5157` 等事件 |
| `Löwe` | 狮 | 英国 | 只有 GUI 占位和解锁触发器，解锁文本甚至是乱码彩蛋 | 低/未完成 |
| `Sonne` | 太阳 | 日本 | 只有 GUI 占位；要求 1972-01-01 后且目标处于势力边缘 | 低/骨架 |
| `Drache` | 龙 | 中国 | 只有 GUI 占位；要求 1972-01-01 后且目标处于势力边缘 | 低/骨架 |
| `Puma` | 美洲狮 | 美国 | 三K党、选举干预、分裂 R-D/NPP、RFK/Wallace 分支、`Operation Angriff` | 高，`BRG_puma.100—276+` 事件 |

**关于 Elefant 的说明**：它不在 8 计划 GUI 列表中，而是更早的独立国策分支；因为目标同样是“把区域冲突升级为全球冲突”，社区通常把它算作全球计划的第一阶段。当前 1.10.0c 保留了它的国策和南非战争决议，但已不再接入全球计划 GUI。

### 2.3 国策分支（旧版可辨认的名称）

旧版本地化中保留了完整的国策名，但脚本定义已不在当前 `core.zip`。以下为代表性名称，完整键名可在旧本地化中检索。

**Kondor（伊比利亚）**

- `Exploit Spanish Arrogance`、`Morocco Aflame`、`Skeletons In The Closet`
- `Weaponize Portuguese Idiocy`、`Algerian Opportunities`、`Light the Spark`
- `Division All Around`、`Provide The Fuel`、`Terrorism Is A Racket`
- `Blowing On The Sparks`、`Puppeting The Terrorists`、`Ignite The Powder Keg`
- `The Grand Finale`、`Cripple the Rooster`、`Strike the Bull`
- `Aid the Separatists`、`Aid the Successors`、`Useful Fools`
- `Harvest What Was Sowed`、`An End`

**Wolf（意大利/中东）**

- `Black Sun Over The Levant`、`Levantine Homes And Farms`、`Levantine Guns And Arms`
- `Provoke The Bull`、`Arms To The Turks`、`The Levant In Flames`
- `The Ruthless And Cunning`、`The Righteous And The Meek`、`A Pyrrhic Outcome`
- `The Black Sun Over The Nile`、`The Opportunity`、`Lavish Parties`、`More Luxuries`、`The Third Circle`
- `The Black Sun Over The Horn`、`Incite Ethnic Strife`、`SS In Correntia`、`Correntian Commerce`
- `The Black Sun Over The Desert`、`Ensure Profitability`、`Ensure Tension`、`Batten Down The Hatches`
- `The Black Sun Over Italy`、`Empower The Admiral`、`Support Our Friends`、`Fall Remus`
- `Empower The Count`、`Support Our Friends`、`Goad The Degenerates`、`Fall Romulus`

**Adler（德国）**

- Speer 线：`Der Ruin des Architekten`、`Stable No Longer`、`Deform the Führer's Image`、`Let the Sparks Fly`
- 经济/情报线：`Connection on the Inside`、`Count to Four`、`Trick the RND`、`Whatever It Takes...`
- 社会线：`The Revolt`、`Load Schörner's Die`、`What is Left?`
- Bormann 线：`The Conservative's Bid`、`The Wheels of Industry`、`Control the Party`、`Infiltrate the Intelligence`、`Reap What We've Sown`
- Göring 线：`Göring's Turn`、`Equipment for their Enemies`、`Failure for their Friends`、`Find the Weak Links`
- 终局：`Slash the Chains`、`Goodbye Göring`、`Block Warplan B`、`Another Shot`、`Another Roadblock`、`The Final Plan`、`Der Entrückung`

**Bär（俄罗斯）**

- `Keep Them Divided`、`A Lesson on Democracy's Failure`、`The Useful Puppet`
- `The Pretenders`、`Dealing With the 'Brotherhood'`、`The Samaran Question`
- `A New Freikorps`、`Infiltrate The Okhrana`、`Rocky Road To Moscow`
- `Wo Alle Straßen Enden...`、`Unglueing the Congealed Disaster`、`The Thawing Wastes`
- `Throwing Off The Plan`、`Toppling the Giant`、`Strengthen Their Resolve`、`Enflame Their Tempers`
- `A Prosperous Bet`、`Stoke Their Anger`、`Lubricate the Economic Engines`
- `The Coming Inferno`、`Lay Down the Gunpowder`、`Pour On the Gas`、`Light the Fuse`

**Puma（美国）**

- `America Alight`、`Tilting the Scales`、`The Southern Ulcer`、`Arming The Minorities`
- `Corrupting The Bankers`、`Democratic Rabble`、`Giving Into Their Hate`、`Ingrained Into Their Minds`
- RFK 线：`Folly Of Hope`、`Whisper From the Shadows`、`Tear Open the Bleeding Hearts`、`Raising the Sword`
- 选举/资金线：`Dark Money Rules All`、`Channeling Hate`、`Push Forward the Crusades`
- Wallace/Bennett 线：`Economic Chaos`、`Split The OFN`、`Flaws Of Democracy`、`Sabotage the Silver Act`
- 终局：`Operation Angriff`（不同总统有不同版本）

**核计划（独立子树，旧版 loc 标题为 `DOMESTIC NUCLEAR PLAN`）**

`The True Goal`、`The Fuel`、`Expanded the Sites`、`Totalstandardisierung`、`Turn the Dials`、`Raise the Towers`、`The Atom in Our Hand`、`Across the Air`、`Across the Seas`、`The Dark Port`、`Expand the Facilities`、`The Silent Wolfpack`、`Flood the Oceans`、`Flood the Skies`、`The Next Generation`、`Crank them Out`、`The New Methods`、`The Silos`、`The Bunkers`、`Expanded Bunkers`、`Cheaper Bunkers`。

### 2.4 事件链

| 命名空间/ID 段 | 主题 | 备注 |
|---|---|---|
| `BRG_kondor.1—25` | 伊比利亚局势、巴塞罗那无政府、外国资助恐怖组织、伊比利亚战争爆发、阿斯图里亚斯营、葡萄牙/摩洛哥/阿尔及利亚 | 部分事件有 `desc.cnt/fslp/tba/eta` 分支 |
| `BRG_wolf.1—102` | 中东油价、黎凡特战争、埃及法鲁克、东非/科伦蒂亚、意大利危机 | 包含“全球计划 Wolf 开始狩猎/继续潜行”的阶段性事件 |
| `BRG_adler.1—16` | 德国各派系、Speer/Bormann/Göring 政策、暗杀/破坏、Göring 入侵勃艮第 | `Der Entrückung` 是核交换触发点之一 |
| `BRG.5000—5157`、`BRG.5400/5401` | 俄罗斯：分裂 WRRF、扶植维亚特卡、Komi 宣传、雅利安兄弟会奴隶 revolt、Samara 的 Oktan、乌拉尔争夺、西伯利亚计划破坏 | 事件量最大，包含“全球计划 Bär 可推进”提示 |
| `BRG_puma.100—276+` | 美国：三K党、黑人武装、华尔街、R-D/NPP 分裂、RFK/Wallace/Bennett、`Operation Angriff` | 与 1964/1968 美国总统选举强绑定 |
| `BRG_nuclear.1—30` | 阿尔卑斯掩体、铀危机、洲际导弹发射井、Langemarck/Charlemagne 争夺核设施、最终核试 | 最后事件以“Phase Two”收尾，推入核计划下一阶段 |

### 2.5 核计划与终局

旧版核计划是把“全球计划”从区域颠覆推进到世界毁灭的桥梁：

- **Hoddmimisholt 计划**：在阿尔卑斯山西北/西部修建掩体，保护高价值军事与“种族”人员。
- **Lifthrasir 计划**：把非必要人员迁往阿尔卑斯，修建巴黎等城市到掩体的地下高速铁路，部署法拉第笼防 EMP。
- **铀危机**：旧版事件 `BRG_nuclear.7/8` 表现铀矿耗尽、研究停摆，需要另找铀源。
- **核投送三件套**：`Niflheim`（发射井/陆基）、`Jörmungand`（潜艇）、`Donar`（空基）。
- **Gjallarhorn**：位于东巴黎地下的“死手开关”，持续向中继掩体广播代码；一旦广播停止或收到特定序列，就向其他世界大国首都发射全部核武，即 `Operation Ragnarök`。
- **最终核试**：`BRG_nuclear.30` 中希姆莱看完报告后说“Proceed with Phase Two”，表示核计划进入下一阶段；它是否直接接入 `Operation Ragnarök`，现有本地化无法完全证明（D 级）。

当前 1.10.0c 仍保留 `BRG_expand_project_gjallarhorn`、`BRG_the_ultimate_deterrent`、`BRG_the_ultimate_salvation`、`BRG_die_enzig_hoffnung` 等国策，但最终只给政治力、稳定度和战争支持，不再发射核弹。核计划的事件命名空间 `BRG_nuclear_plan` 甚至没有事件定义。

### 2.6 触发条件与结局

旧版触发条件大多与世界局势 flag 绑定；下表把“旧版推断”与“当前版本可用的锚点”并列，便于恢复时直接复用。

| 计划 | 旧版触发（推断） | 当前可用的全局 flag/条件 | 证据级别 |
|---|---|---|---|
| Elefant | 南非战争爆发 | `has_global_flag = south_african_war_happening` | A |
| Wolf | 石油危机/意大利势力动摇 | `oil_crisis_foreshocks`、`oil_crisis_full_swing`、`ITA_lost_oil_crisis` | A/B |
| Kondor | 伊比利亚战争爆发 | `IBW_happening`、`IBW_CONFLICT` | A |
| Adler | 德国内战结束/一方掌权 | `german_civil_war`，再加德国路线判断 | A/B |
| Bär | 西俄罗斯统一/全俄统一 | `RUS_West_Russian_unification`、`RUS_Russia_unification`、`RUS_national_unification` | A |
| Puma | 1964 年后美国总统选举/内政危机 | 1964+ 日期、美国选举事件；精确 flag 待确认 | D |
| Löwe | 未知，旧 GUI 解锁文本为乱码彩蛋 | 无 | A/D |
| Sonne | 1972-01-01 后，目标处于势力边缘 | `date > 1972.1.1` | A |
| Drache | 1972-01-01 后，目标处于势力边缘 | `date > 1972.1.1` | A |

**结局分支**：

1. **计划完成 → Ragnarök**：完成足够多的区域计划并建成核投送体系后，触发全球热核战争，进入 TNO 通用 WW3/`nuclearwar` 事件链。
2. **德国入侵勃艮第 → 核交换**：`BRG_der_entruckung` 事件描述 Göring 入侵勃艮第时，勃艮第可诱导德国发射部分核武，从而引爆全球冲突。
3. **勃艮第崩溃 → 核武被移除**：当前代码仍保留 `BRG_collapse` 效果，把 `nuclear_stockpile` 设为 0，并将 `BRG` 从 `global.nuclear_powers_array` 移除。
4. **计划取消/失败**：没有终局，只有补给与稳定度惩罚。

### 风险 / 待确认

- 旧版国策/决议的**精确脚本 ID** 已不在当前 `core.zip`，本节的国策名来自旧本地化键，不能保证与旧脚本 ID 一一对应。
- Puma 的旧触发 flag 无法从现有资料确认；当前版本美国选举 flag 与旧版可能不同。
- Löwe/Sonne/Drache 是否曾经可玩，还是纯占位，现有证据倾向于“未完成”。

---

## 3. 被删除/失效的原因与当前版本状态

### 结论

当前 1.10.0c 中，**作为一套“全球计划系统”整体不可用**；只有 `Fall Elefant` 作为普通南非代理决议保留下来：

- 只剩 `Fall Elefant` 国策分支和南非战争决议；
- 没有 `Globalplan` 决策类别、没有总览 GUI、没有区域计划脚本；
- 旧代码只剩数组、flag 和本地化“尸体”；
- 核计划被删，`Ragnarök` 无法通过全球计划触发；
- 勃艮第主线改为“渗透德国、寻机政变”，不再是全球核毁灭。

### 依据：当前版本实测

| 内容 | 当前状态 | 直接证据 |
|---|---|---|
| `BRG_globalplan_elefant` 国策 | **保留** | `common/national_focus/tno_burgundy_shared.txt:552`；当前本地化仅 3 处 `globalplan`，全部是 Elefant |
| Elefant 南非决议组 | **保留** | `common/decisions/TNO_BRG.txt:12—229`，含送枪、破坏刚果/安哥拉/南非/美国等 8 个决议 |
| Wolf/Kondor/Adler/Bär/Puma | **删除** | 当前无对应决策类别/国策定义；旧本地化仍有大量键名 |
| Globalplan 总览 GUI | **删除** | `interface/` 无 Burgundy globalplan 资产；无 `BRG_globalplan_overview_category` 脚本定义 |
| `BRG_GP_*` 数组系统 | **死代码** | `common/scripted_effects/TNO_Burgundy_scripted_effects.txt:4515—4632`；`BRG_GP_StartupDecisions`、`BRG_GP_Array_Check`、`BRG_GP_NukeCoverage_Update` 没有调用者 |
| 核计划 `DOMESTIC NUCLEAR PLAN` | **删除** | `localisation/english/TNO_Burgundy_l_english.yml:3354—3388` 保留 20+ 个国策名和 `BRG_unlock_nuclear_plan_foci`，但无对应 `shared_focus` |
| `BRG_nuclear_plan` 命名空间 | **空** | `events/TNO_BurgundyDomesticEvents.txt:18` 只声明命名空间，无事件；第 5469 行 `BRG_nuclear_plan_unlocked` 被注释 |
| `BRG_WMD_flag` | **只清不设** | 仅在 `TNO_Burgundy_scripted_effects.txt:2220` 被 `clr_country_flag`，没有 `set_country_flag` |
| `Ragnarök Must Wait` | **孤儿本地化** | `common/scripted_localisation/TNO_Burgundy_scripted_localisation.txt:427` 仍有 defined_text，但没有国策使用 |
| 通用 WW3/核战 | **保留** | `events/TNO_nuclear_war.txt`，`nuclearwar.1` 仍是核打击入口 |

当前 `BRG_die_enzig_hoffnung`（“唯一的希望”）的效果只是：

```text
add_political_power = 50
add_stability = 0.03
add_war_support = 0.03
remove_ideas = BRG_idea_changed_plans
hidden_effect = {
    country_event = { id = BRG_unlock.1 days = 3 }
    country_event = { id = BRG_opening.16 days = 7 }
}
```

没有任何 `nuclearwar` 调用，也没有 `Operation Ragnarök`。这说明旧终局在重做时被截断，只留下叙事外壳。

### 依据：删除原因

**1. 叙事重做：从“超级反派”转向“更可信的情报国家”**

勃艮第重做设计文档（Lamounier，`(V&J) Burgundy Rework - Key Points`）明确写到：

> “The nuke plan is completely removed from the game, as are globalplans.”  
> “more grounded, more restrained, less powerful, less competent, and less edgy.”  
> 希姆莱的新目标是：通过恐怖袭击、破坏、渗透和招募 sympathetic elements 颠覆德国，并在 **1968—1970 年** 寻找政变窗口。

这与当前代码中的 `BRG_start_tree`、`BRG_assassination_failed`、国内 GUI、德国渗透线一致。也就是说，删除全球计划不是“漏做”，而是勃艮第整体重做的一部分。

**2. QA 与脚本复杂度**

TNO Bug Tracker 中保留了大量全球计划 bug，说明旧系统的阶段/flag/冷却逻辑很脆弱：

- [#15](https://github.com/TNODevs/TNO-Bug-Tracker/issues/15)：Elefant 树在南非战争结束后仍然残留。
- [#16](https://github.com/TNODevs/TNO-Bug-Tracker/issues/16)：全球计划 infobox 与计时器不一致（120 天 vs 4 个月）。
- [#19](https://github.com/TNODevs/TNO-Bug-Tracker/issues/19)：Wolf/Kondor 阶段结束后决议没有隐藏。
- [#22](https://github.com/TNODevs/TNO-Bug-Tracker/issues/22)：Kondor 第二阶段决议在第三阶段仍然可用。
- [#26](https://github.com/TNODevs/TNO-Bug-Tracker/issues/26)：Kondor/Puma 的选举事件重复、本地化缺失/损坏。
- [#90](https://github.com/TNODevs/TNO-Bug-Tracker/issues/90)、[#91](https://github.com/TNODevs/TNO-Bug-Tracker/issues/91)：国策/决议缺少描述。
- [#824](https://github.com/TNODevs/TNO-Bug-Tracker/issues/824)：RND 行动本地化错误或结果 bug。

**3. AI 滥用**

TNO 1.0.5c changelog 明确写到：

> “Ended the Aryan-Burgundian conspiracy (disabled Globalplan decisions for Burgundy AI, thereby ending NTS dominance in the Vyatka regional elections...)”

也就是说，旧全球计划不仅影响玩家，还会让 AI 勃艮第操纵维亚特卡选举，导致 NTS 异常主导。对平衡和叙事都是负担。

**4. 性能与维护成本**

`BRG_GP_Array_Check` 的作者注释直接写着：

> “It just works - Todd Howard (its prolly laggy af but this is the only way I could think of to do this)”

旧系统用大量循环、数组、临时变量和每月检查来模拟“区域操作能力”，在 TNO 这种已经很大的模组里维护成本很高。

### 风险 / 待确认

- V&J 文档是**设计提案**，不是官方公告；“完全移除”是设计目标，具体删除版本仍需旧版源码验证。
- 1.0.5c 只是“对 AI 关闭”，不是删除；删除应发生在 2020 年之后的勃艮第重做中。报告无法确定精确版本号。

---

## 4. 恢复/重做的最小可行方案

### 4.1 方案选择

建议把恢复做成**独立 legacy 子模组**，而不是改 TNO 本体。分三档：

| 档位 | 内容 | 工作量 | 风险 |
|---|---|---|---|
| A. MVP | 4 个区域计划（Elefant 复用＋Wolf/Kondor/Bär/Puma 重做）＋决议/事件＋月度补给＋终局决议 | 中 | 低 |
| B. 加国策 | 在 A 基础上加 1—2 个 `shared_focus` 入口，只覆盖 17 行 `tno_burgundy.txt` | 中高 | 中 |
| C. 加 GUI | 用 `scripted_guis` 重做总览/状态面板 | 高 | 高 |

**推荐先做 A**。旧版全球计划的乐趣主要来自“用决议和事件在别国搞破坏”，GUI 只是包装；MVP 不需要复刻旧 GUI。

### 4.2 文件清单

| 文件（相对模组根目录） | 作用 | 是否覆盖 TNO | 备注 |
|---|---|---|---|
| `descriptor.mod` | 子模组描述、版本、依赖 | 否 | `supported_version="1.20.*"`，加载顺序在 TNO 之后 |
| `common/decisions/categories/zz_brgx_gp_categories.txt` | 全球计划总览/区域类别 | 否 | 新文件名，避免覆盖 |
| `common/decisions/zz_brgx_gp_decisions.txt` | 激活/取消/阶段决议 | 否 | 所有 ID 用 `BRGX_` |
| `common/scripted_triggers/zz_brgx_gp_triggers.txt` | 计划可用/完成条件 | 否 | 复用当前全局 flag |
| `common/scripted_effects/zz_brgx_gp_effects.txt` | 激活、月度补给、阶段推进、终局 | 否 | 不要调用旧 `BRG_GP_*` 死代码 |
| `events/zz_brgx_gp_events.txt` | 新事件，命名空间 `brgx_gp` | 否 | 不要复用 `BRG_political`/`BRG_nuclear_plan` |
| `common/on_actions/zz_brgx_gp_on_actions.txt` | `on_monthly` 扣补给/检查阶段 | 否 | **不要** `replace_path` |
| `common/ideas/zz_brgx_gp_ideas.txt` | 计划进行中的国家精神（可选） | 否 | ID 用 `BRGX_gp_*` |
| `common/national_focus/zz_brgx_gp_focuses.txt` | 新 `shared_focus` 定义（B 档） | 否 | 只放新增国策 |
| `common/national_focus/tno_burgundy.txt` | 在 `tno_burgundy_main` 中追加 `shared_focus`（B 档） | **是** | 仅 17 行；必须按 TNO 版本同步 |
| `localisation/simp_chinese/zz_brgx_gp_l_simp_chinese.yml` | 中文文本 | 否 | UTF-8 **带 BOM** |

`descriptor.mod` 示例：

```text
name="TNO - Globalplan Restored"
version="0.1.0"
supported_version="1.20.*"
dependencies={
    "The New Order: Last Days of Europe"
}
```

> `dependencies` 里必须写 TNO 的实际 mod 名称；如果名称不匹配，HOI4 不会保证加载顺序。最稳妥的做法是让玩家把本子模组放在 TNO 之后。

### 4.3 ID 与命名规范

**不要复用旧 ID。** 当前 TNO 仍保留 `BRG_globalplan_elefant`、`BRG_GP_*`、`BRG_Master_GP_*`、`BRG_nuclear_plan` 等残片；复用可能和未来 TNO 更新或死代码冲突。

| 类型 | 规范 | 示例 |
|---|---|---|
| 国家 tag | 继续用 `BRG` | 不新建 tag/cosmetic tag |
| 决议类别 | `BRGX_gp_*` | `BRGX_gp_overview`、`BRGX_gp_wolf` |
| 决议 | `BRGX_gp_<plan>_<action>` | `BRGX_gp_wolf_activate`、`BRGX_gp_kondor_phase_1` |
| 国策 | `BRGX_gp_<plan>_<name>` | `BRGX_gp_bar_the_tsar` |
| 事件 | 命名空间 `brgx_gp` | `brgx_gp.1`、`brgx_gp.100` |
| flag | `BRGX_gp_*` | `BRGX_gp_wolf_active`、`BRGX_gp_kondor_complete` |
| 变量 | `BRGX_gp_*` | `BRGX_gp_supplies`、`BRGX_gp_months` |
| 本地化 | `BRGX_gp_*` | `BRGX_gp_wolf_activate:0 "..."` |
| 国家精神 | `BRGX_gp_*` | `BRGX_gp_wolf_in_progress` |

### 4.4 触发条件

建议把“计划是否可见/可激活/可完成”拆成三层，避免旧版“阶段决议泄漏”问题：

```text
visible   = 计划已解锁（世界 flag + 勃艮第存活 + 没有其他计划激活）
available = 资源足够 + 冷却结束 + 目标区域存在
complete  = 阶段 3 完成 + 目标区域操作计数达标
```

| 计划 | 建议的 `visible` 条件 | 说明 |
|---|---|---|
| Elefant | `has_global_flag = south_african_war_happening` | 直接复用当前决议组 |
| Wolf | `has_global_flag = oil_crisis_foreshocks` 或 `oil_crisis_full_swing` | 石油危机期间才可见 |
| Kondor | `has_global_flag = IBW_happening` 或 `IBW_CONFLICT` | 伊比利亚战争开始后 |
| Adler | `has_global_flag = german_civil_war` | 德国内战期间/结束后按路线分支 |
| Bär | `has_global_flag = RUS_West_Russian_unification` 或 `RUS_Russia_unification` | 俄罗斯统一阶段 |
| Puma | `date > 1964.1.1` ＋ 美国总统选举/内政危机事件 flag | 精确 flag 待确认 |
| Sonne/Drache | `date > 1972.1.1` | 旧版就是硬日期锁 |

**根条件**建议统一加：

```text
tag = BRG
NOT = { has_country_flag = BRG_collapsed }
has_country_flag = BRG_start_tree
```

如果不想依赖 `BRG_start_tree`，可以退化为 `tag = BRG` ＋ `is_ai = no`，但会失去“重做后时间线”的 gate。

### 4.5 终局设计

MVP 的终局不要直接复刻旧版“自动全球核战”，而是做成一个**可见、可解释、可测试**的决议：

```text
BRGX_gp_launch_ragnarok:
    available = {
        tag = BRG
        has_country_flag = BRGX_gp_wolf_complete
        has_country_flag = BRGX_gp_kondor_complete
        has_country_flag = BRGX_gp_bar_complete
        has_completed_focus = BRG_die_enzig_hoffnung
        check_variable = { nuclear_stockpile > 99 }
    }
    complete_effect = {
        # 先让勃艮第与三极处于战争状态，再调用 TNO 的核战入口
        USA = { country_event = { id = nuclearwar.1 days = 1 } }
    }
```

注意事项：

- `nuclearwar.1` 的逻辑是“对与 ROOT 交战且有核武的国家发动打击”。如果勃艮第没有与目标交战，事件不会按预期生效；需要先通过自定义事件宣战，或直接调用 TNO 的 WW3 事件链。
- 更安全的做法是：终局决议先 `declare_war_on` 三极，再延迟 1—3 天触发 `nuclearwar.1`，并在 `error.log` 中确认没有“无效目标”。
- 如果只想做“叙事终局”而不真的打核战，可以只触发一个超事件 + `set_global_flag = BRGX_ragnarok`，把核战留给玩家/其他系统。

### 4.6 冲突规避

1. **不要使用 `replace_path`**：  
   不要写 `replace_path="common/decisions"`、`replace_path="events"`、`replace_path="common/national_focus"` 或 `replace_path="common/on_actions"`。这会把 TNO 的同类文件整体替换掉，造成灾难性冲突。

2. **只覆盖一个文件（如果加国策）**：  
   只覆盖 `common/national_focus/tno_burgundy.txt`。它只有 17 行，内容是一个 `focus_tree` 和 7 个 `shared_focus` 引用；把新增的 `shared_focus = BRGX_gp_wolf_root` 等追加进去即可。不要覆盖 1,430 行的 `tno_burgundy_shared.txt`。

3. **新文件用 `zz_` 前缀**：  
   HOI4 按文件名加载，`zz_` 可以降低被其他子模组覆盖的概率；同时便于排查。

4. **不要复用旧 flag/变量**：  
   旧 `BRG_GP_*`、`BRG_Master_GP_*`、`BRG_WMD_flag` 可能被 TNO 的清空逻辑或未来更新误伤。全部新建 `BRGX_*`。

5. **AI 默认关闭**：  
   旧版 AI 全球计划曾导致维亚特卡选举异常。MVP 中给所有玩家向决议加：

   ```text
   ai_will_do = { factor = 0 }
   ```

   或者直接在 `available` 里加 `is_ai = no`。如果以后要做 AI 版，单独写一套低权重逻辑。

6. **本地化 UTF-8 BOM**：  
   TNO 汉化包使用 UTF-8 BOM；新文件也必须带 BOM，否则中文可能乱码。

7. **测试**：  
   用 `-debug` 启动，检查 `logs/error.log` 中的 `unknown trigger`、`unknown effect`、`duplicate ID`、`missing localization`；用 CWTools 做静态校验。

### 4.7 分阶段实施

| 阶段 | 目标 | 验收 |
|---|---|---|
| Phase 0 | 空子模组能加载，不报错 | `error.log` 无新错误 |
| Phase 1 | 复刻 Elefant 决议组，接入现有 `south_african_war_happening` | 南非战争期间决议可见、可用、能送枪/破坏 |
| Phase 2 | 新增 Kondor（伊比利亚）与 Bär（俄罗斯） | `IBW_happening` / `RUS_West_Russian_unification` 后可见；三阶段推进；完成 flag 正确 |
| Phase 3 | 新增 Wolf（意大利/中东）与 Puma（美国） | 石油危机/1964 美国大选后可见；阶段决议不泄漏 |
| Phase 4 | 终局决议 + 超事件 | 满足条件后可触发；不满足时不可见；不误触发核战 |
| Phase 5（可选） | 加 1—2 个入口国策 | 只覆盖 `tno_burgundy.txt`；旧树布局不崩 |

### 风险 / 待确认

- 旧版全球计划的“区域操作能力”具体如何计数，现有资料只能看到数组和 `BRGTimesChecked` 等变量，无法完全还原；MVP 应简化成“阶段 1/2/3 + 完成 flag”。
- 如果 TNO 未来更新 `tno_burgundy.txt` 或 `tno_burgundy_shared.txt`，覆盖文件需要同步；这是唯一的高风险点。
- Puma 的触发 flag 需要旧版源码或实测确认。

---

## 5. 待确认项与所需资料

| 编号 | 待确认问题 | 影响 | 需要的资料 |
|---|---|---|---|
| 1 | 中文“全球计划”是否为官方汉化用词 | 本地化键名/术语统一 | TNO 简体中文汉化包 `localisation/simp_chinese`；本次 `TNO.zip` 资产返回 404，未能核对 |
| 2 | 旧版全球计划的完整脚本 ID/文件名 | 精确复刻国策、决议、事件 | TNO 1.0.5c / 1.1.2a 完整 `common/`、`events/` |
| 3 | 全球计划被删除的精确版本 | 报告时间线、兼容性 | TNO 各版本 changelog / dev diary / git 历史 |
| 4 | Löwe、Sonne、Drache 是否曾经可玩 | 是否值得恢复 | 旧版脚本/实况视频/开发者说明 |
| 5 | 旧版终局是否真的会发射核弹，还是只触发 WW3 | 终局设计 | 旧版 `BRG_nuclear.30` 后续脚本 |
| 6 | Wolf/Puma 的旧触发 flag | 触发条件复刻 | 旧版 `common/scripted_triggers` / 事件 |
| 7 | V&J 重做文档的权威性 | 删除原因表述 | 官方 dev diary / Discord 记录 |
| 8 | 当前 `Fall Elefant` 是官方保留的 legacy，还是临时残片 | 是否可以直接复用 | TNO 开发者说明 / 后续版本 changelog |

**目前最缺的资料**：旧版 TNO 的完整脚本。`core.zip` 只有 1.10.0c；旧版本地化能证明“有什么”，但不能证明“怎么写的”。如果能拿到 1.0.5c 或 1.1.2a 的 `common/` 与 `events/`，就可以把本报告中的 D 级推断升级为 A 级证据。

---

## 附录 A：证据索引

### A.1 本地 `core.zip`（TNO 1.10.0c）

| 文件 | 关键内容 |
|---|---|
| `descriptor.mod` | `version="1.10.0c"` |
| `common/national_focus/tno_burgundy.txt` | 17 行，`tno_burgundy_main` 的 `shared_focus` 列表 |
| `common/national_focus/tno_burgundy_shared.txt` | 1,430 行，46 个 `shared_focus`；`BRG_globalplan_elefant` 在 552 行 |
| `common/decisions/TNO_BRG.txt` | 4,580 行；Elefant 决议组在 12—229 行 |
| `events/TNO_BurgundyDomesticEvents.txt` | 7,207 行；`BRG_nuclear_plan` 命名空间在 18 行；`BRG_nuclear_plan_unlocked` 注释在 5469 行 |
| `common/scripted_effects/TNO_Burgundy_scripted_effects.txt` | 4,515—4,632 行：`BRG_GP_*` 死代码；472 行：崩溃时清空核武 |
| `common/scripted_localisation/TNO_Burgundy_scripted_localisation.txt` | 427 行：`GetBRGFocusRagnarok_Must_Wait` 孤儿定义 |
| `localisation/english/TNO_Burgundy_l_english.yml` | 2,978 行：Elefant 描述；3,354—3,388 行：`DOMESTIC NUCLEAR PLAN` 孤儿国策名 |
| `events/TNO_nuclear_war.txt` | `nuclearwar.1` 核打击入口 |

### A.2 旧版本地化（2020-10 快照）

- 仓库：[Kreg-Translate/TheNewOrderKoreanTranslation](https://github.com/Kreg-Translate/TheNewOrderKoreanTranslation)
- 文件：
  - [TNO_Burgundy_l_english_01.yml](https://github.com/Kreg-Translate/TheNewOrderKoreanTranslation/blob/master/localisation/TNO_Burgundy_l_english_01.yml)
  - [TNO_Burgundy_l_english_02.yml](https://github.com/Kreg-Translate/TheNewOrderKoreanTranslation/blob/master/localisation/TNO_Burgundy_l_english_02.yml)
- 说明：该仓库是韩化项目，文件名为 `_l_english` 但值为韩文/英文混合；键名和英文段落仍保留旧版全球计划结构。最后提交时间为 2020-10-04，对应 TNO 1.0.5 前后。

### A.3 官方/社区资料

- [TNO Bug Tracker #15：Elefant Tree Remains After SAW](https://github.com/TNODevs/TNO-Bug-Tracker/issues/15)
- [TNO Bug Tracker #16：Infobox and Timer on Globalplan Disagreement](https://github.com/TNODevs/TNO-Bug-Tracker/issues/16)
- [TNO Bug Tracker #19：Globalpläne Wolf and Kondor Phase Don't Hide](https://github.com/TNODevs/TNO-Bug-Tracker/issues/19)
- [TNO Bug Tracker #22：Kondor Phase 2 Decisions Available in Phase 3](https://github.com/TNODevs/TNO-Bug-Tracker/issues/22)
- [TNO Bug Tracker #26：Missing/Broken/Duplicate Loc](https://github.com/TNODevs/TNO-Bug-Tracker/issues/26)
- [TNO Bug Tracker #90：Missing description of a focus](https://github.com/TNODevs/TNO-Bug-Tracker/issues/90)
- [TNO Bug Tracker #91：Missing description of a decision](https://github.com/TNODevs/TNO-Bug-Tracker/issues/91)
- [TNO Bug Tracker #824：RND Operation Loc Incorrect or Bugged Result](https://github.com/TNODevs/TNO-Bug-Tracker/issues/824)
- [TNOpediA：V1.0.5c Release](https://tno.miraheze.org/wiki/V1.0.5c_Release)
- [TNOpediA：Burgundy](https://tno.miraheze.org/wiki/Burgundy)
- [TNOpediA：World War III](https://tno.miraheze.org/wiki/World_War_III)
- [TNOpediA：V1.10.0 The Modern Tordesillas](https://tno.miraheze.org/wiki/V1.10.0_The_Modern_Tordesillas)
- [V&J Burgundy Rework - Key Ideas and Concepts Overview](https://www.studocu.com/my/document/alcoholics-anonymous-knowledge/hoi4modding/vj-burgundy-rework-bullet-points/122008182)

### A.4 发布包

- [tno-mod Release v1.0.0](https://github.com/rallait/tno-mod/releases/tag/v1.0.0)
- `core.zip`：https://github.com/rallait/tno-mod/releases/download/v1.0.0/core.zip

---

## 附录 B：术语表

| 术语 | 含义 |
|---|---|
| `Globalplan` | 旧版勃艮第的全球区域颠覆系统；社区常译“全球计划” |
| `Weltplan` | 社区/设定概括，文件内未出现 |
| `Ragnarök` | 勃艮第的核毁灭行动代号 |
| `Gjallarhorn` | 东巴黎地下的核报复“死手开关” |
| `Niflheim` | 陆基核投送项目 |
| `Jörmungand` | 潜艇核投送项目 |
| `Donar` | 空基核投送项目 |
| `Hoddmimisholt` | 阿尔卑斯掩体计划 |
| `Lifthrasir` | 人员疏散/地下铁路计划 |
| `Elefant` | 非洲/南非战争入门计划 |
| `Wolf` | 意大利势力范围/中东计划 |
| `Kondor` | 伊比利亚计划 |
| `Adler` | 德国计划 |
| `Löwe` | 英国计划（未完成） |
| `Bär` / `Braunbär` | 俄罗斯计划 |
| `Sonne` | 日本计划（骨架） |
| `Drache` | 中国计划（骨架） |
| `Puma` | 美国计划 |
