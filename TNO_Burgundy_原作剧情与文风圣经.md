# TNO 1.10.0c 勃艮第线 · 原作剧情与文风圣经

> 用途：后续文案、事件链、国策设计的唯一对照基准。
> 范围：只描述 TNO 1.10.0c **原版勃艮第（BRG）** 已有内容，不含我们自己的新文本。
> 结论先行：**1.10 的勃艮第不是「邪恶帝国经营游戏」，而是一部用官僚文件、日常物件和不可靠叙述写成的慢速灾难片。**它的快感不来自变强，而来自「看着一个人把整座国家当成证明自己正确的证据」。

---

## 0. 资料与方法（可信度说明）

| 项目 | 内容 |
|---|---|
| 版本 | `descriptor.mod`：`version="1.10.0c"`，`supported_version="1.20.*"` |
| 来源 | Release v1.0.0 的 `core.zip`（63 MB，8,096 个文件）与 `TNO.zip`（207 MB 汉化包） |
| 国策 | `common/national_focus/tno_burgundy*.txt` 共 5 个文件，**178 个 `shared_focus` 节点**（46+46+34+27+25，已逐一核对） |
| 事件 | `events/TNO_BurgundyDomesticEvents.txt`（7,207 行，14 个 namespace，**288 个唯一事件 ID**）+ `TNO_BurgundyForeignEvents.txt`（`BRG_gcw`，8 个） |
| 决议 | `common/decisions/TNO_BRG.txt` 共 **154 项**（含 23 项 debug），9 个分类 + 1 组 `pulse_actions` |
| 精神 | `common/ideas/tno_burgundy.txt` 共 **24 个 idea** |
| 文本 | 英文 2,690 键；汉化 2,692 键（覆盖完整，但仍有 **75 条长文本是英文原文**，集中在 GCW／德国干预／崩溃线） |
| 判定依据 | 只依据脚本中的 `trigger`／`effect`／`loc`；凡属推断，文中标「推断」 |

**给后续同学的用法**：第 4、5 章当「剧情地图」查，第 6 章当「写作检查表」用，第 7、8 章当「能不能动手」的红绿灯。

---

## 1. 时间线与主线阶段（1962 → 终局）

勃艮第没有「外交博弈期」，它的整条线是**一台定时器**：开场树 → 刺杀失败 → 转向 → 对法战争 → 三棵内政树按天数解锁 → 社会总崩溃 → 内战／被德国吞并。玩家能选的只是「先做哪块」，不是「做不做」。

### 1.1 主线阶段表

| # | 阶段 | 时间（近似） | 触发方式 | 关键 flag | 关键事件 / 国策 |
|---|---|---|---|---|---|
| 0 | 序章：黑太阳之下 | 1962.1.1 | 开局即点 | `BRG_start_tree_complete`（尚未） | `BRG_unter_der_schwarzen_sonne`（黑太阳的照耀下）→ `BRG_opening.1` |
| 1 | 树立领袖／整军／种族 | 1962 | 开场树链 | — | `BRG_a_wise_leader`→`BRG_opening.2`；`BRG_a_loyal_army`→`.3`；`BRG_a_pure_race`→`.4` |
| 2 | 刺杀希特勒 | 1962–1963 | `BRG_the_last_hope_for_germania` | `BRG_assassination_failed` | `BRG_opening.5`（月面登陆夜行刺）→ 德国 `reich.5` → `BRG_opening.8`「Der Fehlschlag」（失败） |
| 3 | 改计划 | 失败后 | `BRG_a_change_in_plan`（`allow_branch` 需 `BRG_assassination_failed`） | — | 加 `BRG_idea_changed_plans`，`-25 PP` |
| 4 | 三线并进 | 1963–1965 | `BRG_admit_no_fault` / `BRG_admit_no_loyalty` / `BRG_expand_project_gjallarhorn` | — | 集中营（`expand_the_camps`）、再教育（`redouble_re_education_efforts`）、核计划（`gjallarhorn`→`the_ultimate_deterrent`） |
| 5 | 首次核试 | 1963–1965 | `BRG_the_ultimate_salvation` | `nuclear_stockpile = 3`，`nuclear_global_coverage = 0.1` | `BRG_opening.7`「The Test」，全球 `WORLD_REICH.2300`；选项台词只有一句：**"Himmler smiled."** |
| 6 | 清洗经济官僚 | 1965 前后 | `BRG_die_enzig_hoffnung`（需三条前置） | `BRG_Econ_Off`、`can_not_use_econ_system` | `BRG_unlock.1`＋`BRG_opening.16/17/18`：波尔被处决、诺瓦克接任，**勃艮第退出 TNO 经济系统** |
| 7 | 德国崩解／内战 | 由德国内容推进 | 德国事件链 | `BRG_fall_ragnarchar_allowed`、`german_civil_war` | 解锁 `BRG_fall_ragnachar`（拉格纳查尔方案）与三棵内政树 |
| 8 | 对法战争 | 同上 | `BRG_fall_ragnachar` | `franco_burgundian_war`、`france_invaded` | `BRG_huntdegrelle.1`（德格雷尔失踪）、`FRA_SKELETON.1`；胜利后 `BRG_opening.6` → `franco_burgundian_war_over` |
| 9 | 工业树第一阶 | day 730（约 1964 初）或对法胜利 | `BRG_unlock.4` | `BRG_infrastructure_phase_1` | `BRG_lebenskultur`／`BRG_arbeiterkultur`／`BRG_das_landwirtschaftsamt` 可见 |
| 10 | 政治树第二阶 | day 1103（约 1965 初） | `BRG_unlock.2` | `BRG_political_phase_2` | `BRG_the_stench_of_deceit`（谎言的恶臭） |
| 11 | 教育树 | day 1481（约 1966 初） | `BRG_unlock.7` | `BRG_education_debug_waiting_on_you_tex` | `BRG_education_waiting_for_text`（教育方案） |
| 12 | 饥荒 | day 1825（约 1967 初） | `BRG_unlock.100` → 8 天或 373 天后 `BRG_unlock.8` | `BRG_Famine_Begun`、`BRG_agriculture_phase_1` | `BRG_das_landwirtschaftsamt` 分支全面开打 |
| 13 | 工业树第二阶 | day 2559（约 1969 初） | `BRG_unlock.5` | `BRG_infrastructure_phase_2` | `BRG_fuel_of_progress`（原油之路） |
| 14 | 政治树第三阶 | day 2931（约 1970 初） | `BRG_unlock.3` | `BRG_political_phase_3` | `BRG_setting_the_trap`（设下陷阱） |
| 15 | AI 崩溃保险 | day 2920（约 1970 初） | `on_startup` 写死 | — | `BRG_ai_collapse.100`：**仅 AI**，且德国内战以鲍曼／施佩尔胜利结束时，掷一次基础 48% 的崩溃判定（受 `burgundy_collapse_status` 规则影响） |
| 16 | 全清 | 第三阶后 | `BRG_a_thousand_years_secured`（需三条「已死」flag） | `BRG_resistance_dead`、`BRG_charlemagne_dead`、`BRG_walloon_dead` | `BRG_political.40`「Order in Totality」 |
| 17 | 诺瓦克／巴比终局 | 全清后 | `BRG_A_New_Dawn`（需 `BRG_Start_Novak_Barbie`） | `BRG_Post_Anarchy` | `BRG_novak_barbie.1`–`.15`，终点 `BRG_Clouds_Over_The_Black_Sun` |
| 18 | 崩溃／革命 | 任意时点 | `BRG_Revolt_Calculation`：失控州数 > 控制州数的一半（玩家）；AI 则 1970.1.1 后 | `BRG_Revolt_Happened`、`BRG_collapsed` | `BRG_collapse.101`（30 天预警）→ `.100`（野兽的革命） |
| 19 | 内战分岔 | 崩溃后 | 对 PIC／BEL／FLR／RPY 开战 | `BRG_used_nukes_on_baddies` | `BRG_collapse.1`–`.4`；法／弗兰德／瓦隆三方核威胁 `.11`–`.14` |
| 20 | 德国干预／收尾 | 崩溃后 | `BRG_ai_collapse.1` 起 | `france_invaded` 等 | `ai_collapse.3`（希姆莱自杀）、`.14`（法国还都）、`.101`（格鲁埃凯旋） |

### 1.2 三条「时间闸门」要记住

1. **`BRG_fall_ragnarchar_allowed`**：由德国侧事件设置，是工业／农业／教育三棵树 `allow_branch` 的共同前提。它等于「德国已经烂到管不了你了」。
2. **`BRG_start_tree_complete`**：由 `BRG_unlock.1` 设置，是政治树第一阶的开关。开场树不清完，内政树不出现。
3. **`BRG_collapsed` / `BRG_Revolt_Happened`**：一旦置位，几乎所有内政决议分类都会 `NOT = { has_country_flag = BRG_collapsed }` 关掉。**崩溃不是失败画面，是一条正式的剧情分支。**

### 1.3 玩家实际体验的节奏

- 1962–1964：**只有开场树**。18 个节点、每个 0.7–5 成本，主题是「等」。大量文本写的是「等待」「准备」「还没到时候」。
- 1964–1967：工业、政治、教育依次开闸。玩家第一次感到「我在建设国家」——而这正是原作想让你误以为的。
- 1967–1970：饥荒线与第三阶政治线同时压上。所有数字开始互相拆台：工厂产出上去，口粮下来；镇压效率上去，可用人力下来。
- 1970 之后：要么全清进入诺瓦克／巴比线（越清越空），要么直接崩。**没有「赢」的出口，只有「晚一点输」和「换一种输法」。**

---

## 2. 人物表

> 原作的人物写法有一个统一规律：**每个人都有「公开身份 + 私下算盘 + 一个身体细节」**。写新人时照这个三件套配。

| 人物 | 身份 / 位置 | 公开立场 | 真实盘算 | 剧情作用 | 结局 |
|---|---|---|---|---|---|
| **海因里希·希姆莱**（Heinrich Himmler） | 党卫队全国领袖、骑士团国元首 | 「民族社会主义唯一纯正继承者」 | 用整个国家证明自己正确；痴迷亚瑟王／北欧神话式救赎 | 唯一的视角中心；所有恐怖都以「他签了字」的形式出现 | 三种：被革命者打死（`collapse.103`）、自杀（德国干预 `ai_collapse.3`）、病弱中被架空（`novak_barbie`） |
| **莱昂·德格雷尔**（Léon Degrelle） | 瓦隆军团领袖，后为逃犯 | 瓦隆民族主义者、党卫军忠犬 | 保存瓦隆人实力，等待翻盘 | 政治树第一、二阶段的总目标；「叛徒中的叛徒」 | 假死（尸体的牙科记录对不上）→ 崩溃时以 BEL 领袖身份回归 |
| **克里斯蒂安·德拉马齐耶尔**（Christian de la Mazière） | 查理曼军团（法籍）领袖 | 法兰西民族社会主义 | 用「雅利安」话语替法国争地位 | 法籍军团线的核心；后期持核要挟 | 内战中被清剿或被核打击 |
| **贝尔特·埃里克松**（Bert Eriksson） | 兰格马克军团（佛兰德籍）领袖 | 最恭顺的「劣等民族」 | 借希姆莱之手除掉瓦隆，等勃艮第自爆后建国 | 唯一「活到最后」的外族；《坚盾》 | 与艾希曼共治残局（`novak_barbie.15`） |
| **让-弗朗索瓦·蒂里亚尔**（Jean-François Thiriart） | 德格雷尔失踪后的瓦隆军团代理 | 忠诚、渴望被看见 | 用猎杀旧主换晋升 | 德格雷尔猎杀线的执行者；三次过境、一次强攻 | 被清洗或在内战中消失 |
| **莱因哈德·海德里希**（Reinhard Heydrich） | 德意志党卫队（HGR）领袖 | 元首继承候选人 | 借勃艮第资源打赢德国内战 | 外部支线：勃艮第可输血、派顾问、暗杀军官 | 输 → `BRG_a_predictable_failure`；赢 → 勃艮第可继续寄生 |
| **奥斯瓦尔德·波尔**（Oswald Pohl） | 经济部长 | 技术官僚 | 只想让账目成立 | 第一个因「说真话」被处决的人 | `BRG_opening.17` 被拖走 |
| **弗朗茨·诺瓦克**（Franz Novak） | 波尔继任者 | 「你怎么改进完美？」 | 靠不质疑换取生存 | 把经济系统整个作废；终局名义上的管家 | `novak_barbie.14` 与其他部长一起被处决 |
| **克劳斯·巴比**（Klaus Barbie） | 安全部长，「屠夫」 | 高效、寡言 | 以恐惧换秩序 | 第三阶「清洗城市」的执行者 | 被处决，但名字成为城市里的禁忌 |
| **阿道夫·艾希曼**（Adolf Eichmann） | 上校 → 副手 | 调查专家、忠于职守 | 冷静地判断「希姆莱已经不行了」 | 调查板的主持者；《利剑》 | 与埃里克松共治残局 |
| **瓦尔特·舍伦贝格**（Walter Schellenberg） | 外交部长（里宾特洛甫之后） | 务实 | 随局势转向 | 外交线的「换人」象征 | 被处决 |
| **约阿希姆·冯·里宾特洛甫** | 首任外交部长 | 老派忠臣 | 反对入侵法国 | 唯一敢当面递《谴责书》（A CONDEMNATION）的人 | 递书后被排挤出局，外交部长由舍伦贝格接任（`BRG_opening.12/13`） |
| **泽普·迪特里希**（Sepp Dietrich） | 首任安全部长 | 老战士 | 已无力管事 | 被巴比取代的「老废物」 | 退场 |
| **亨利·格鲁埃**（Henri Grouès） | 「虞美人」（Red Poppy）领袖 | 抵抗者、救人者 | 把工厂里的人「抽干」而不是炸掉 | 全篇唯一的正面视角；抵抗的脊梁 | 被希姆莱亲手处决（`political.39`）；若德国干预则凯旋（`ai_collapse.101`） |
| **汉斯·胡蒂希**（Hans Hüttig） | 东非总督 | 忠诚但正在发疯 | 被勃艮第当耗材 | 「大象计划」的支点 | 被拖入全面战争 |
| **格特洛布·贝格尔**（Gottlob Berger） | 政府首脑 | 组织者 | 维持机器运转 | 官僚系统的门面 | 随体系存亡 |

### 2.1 三方军团的态度差（写对话必须区分）

- **查理曼（法）**：话多、情绪化、爱引用「民族」「文明」，用药（de la Mazière 的甲基苯丙胺是明写的）。
- **兰格马克（佛兰德）**：冷淡、算计、用敬语包裹轻蔑；埃里克松全程「完美的下属表演」。
- **瓦隆（比利时法语区）**：骄傲、易怒、黑话多（"kaaskoppen"、"gatlikker"、"kankerlijer" 这类荷语／法语侮辱词是原作刻意保留的质感）。

---

## 3. 主题与基调

### 3.1 原作到底在讲什么

一句话：**「一个把国家当成自我证明的人，如何用正确的方法做出必然的灾难。」**

三条主题线：

1. **纯洁的代价**：所有「净化」动作都能在短期报表上看到收益，长期全部变成负数（人口、口粮、技术、行政能力）。原作从不写「邪恶必败」，只写「这套算法算不出人」。
2. **官僚的平庸之恶**：真正杀人的不是希姆莱的怒吼，是表格、配额、观察报告、建议栏里的「清除」二字。恐怖被拆成流程，才显得更恐怖。
3. **不可靠叙述**：绝大多数文本是「勃艮第官方口吻」。读者必须自己从字缝里读出真相（报告说「超额完成」，下一段写「尸体需要处理」）。

### 3.2 四种味道的配比（按幕）

| 幕 | 恐怖 | 官僚／程序 | 黑色幽默 | 宿命／悲剧 |
|---|---|---|---|---|
| 开场树（1962–64） | 40% | 20% | 10% | 30% |
| 内政树（64–69） | 25% | 40% | 25% | 10% |
| 第三阶清洗（69–70） | 45% | 20% | 5% | 30% |
| 崩溃／终局 | 30% | 10% | 5% | 55% |

**用法**：写开场事件，多用「仪式 + 家庭 + 身体」；写内政决议，多用「报告 + 数字 + 荒谬因果」；写终局，克制形容词，只写动作和物品。

### 3.3 与原版 TNO 其他国家的区别

- 德国线是**政治博弈**（谁当元首、哪派赢）。
- 勃艮第线是**行政恐怖**：没有选举、没有派系界面，只有「忠诚度变量」和「调查进度」。玩家的操作对象不是政党，而是**人口统计**。
- 所以勃艮第文本里几乎没有「演讲」，只有**备忘录、报告、审讯记录、日记、报纸**。这是它文风的骨架。

---

## 4. 国策树逐支线的剧情节拍（178 节点）

> 说明：`共享树` 46 节点里有 18 个是开场树，其余 28 个是对外／德国线。名称格式为 `ID（中文名）`，★ 为关键节点。

### 4.1 开场树（18 节点，shared 前半）

节拍：**立誓 → 立人 → 立军 → 立种 → 行刺 → 失败 → 转向**。

1. ★`BRG_unter_der_schwarzen_sonne`（黑太阳的照耀下）：骑士团国不是国家，是希特勒用来把希姆莱支开的「消遣品」。→ `BRG_opening.1`（老将军的告别：施蒂尔普纳格尔离任，全文最后一句是「没有人在看着他们了」的恐惧）。
2. `BRG_a_wise_leader`（英明领袖）→ `.2`「Framing and Context」：全篇最好的「物件政治」示范——肖像画的尺寸与挂高。
3. `BRG_a_loyal_army`（忠诚军队）→ `.3` 入党誓词场景；`BRG_a_pure_race`（纯洁种族）→ `.4`「From Cradle to Grave」：一个母亲给被安乐死的婴儿取名，只因为「西格弗里德太长，她怕自己写不完」。
4. `BRG_the_last_hope_for_germania`（日耳曼尼亚最后的希望）→ `.5`：行刺安排在月面登陆直播夜；刺客家人被扣，氰化物与南部手枪。
5. `BRG_a_change_in_plan`（计划有变）：刺杀失败，加「调整目标」精神。
6. 三分支：
   - `BRG_admit_no_fault`（拒不认错）→ `BRG_expand_the_camps`（扩建营地）／`BRG_redouble_re_education_efforts`（再教育加倍）
   - ★`BRG_sonnenfinsternis`（日蚀）：需「营地＋再教育＋终极威慑」三者齐备，用熟练工人换工厂产出
   - `BRG_expand_project_gjallarhorn`（加拉尔号角工程）→ `BRG_the_ultimate_deterrent`（终极威慑）→ ★`BRG_the_ultimate_salvation`（终极救赎）→ `BRG_opening.7`
   - `BRG_admit_no_loyalty`（拒不效忠）→ `BRG_drill_the_waffen`（操练党卫军）／`BRG_call_upon_the_butcher`（召唤屠夫，给海德里希写信）
7. `BRG_await_the_wanenkrieg`（等待华纳之战）：用北欧神话「华纳神族与阿萨神族合流」比喻海德里希接管德国。
8. ★`BRG_die_enzig_hoffnung`（唯一的希望）：收束三条线，`BRG_unlock.1` 开政治树；`BRG_opening.16/17/18` 完成波尔—诺瓦克换人。描述末尾有一句红字：**「而这是一个在全球热核战争中锻造的世界。」**

### 4.2 政治树（46 节点，三阶段）

**第一阶段：路德维希行动（调查德格雷尔）**

`BRG_unternehmen_ludwig`（路德维希行动）→ `BRG_the_loyal_dogs`（忠诚的家犬；**汉化把这两个名字译反了**）→ `BRG_dangle_the_carrot`（挂好诱饵；汉化误作「忠诚的家犬」）→ 两条并行：
- `BRG_expand_the_pipeline`（帷幕之下，走私线／布列塔尼军火）
- `BRG_looking_over_walls`（审视边防，`BRG_idea_grenzeschild`）

另一支：`BRG_the_troublesome_snake`（烦人的毒蛇）→ `BRG_keep_our_enemies_close`（亲近敌人）→ **互斥**：
- `BRG_bide_our_time`（等待时机，降德格雷尔疑心、升希姆莱支持）
- `BRG_enhance_surveillance_techniques`（精进监控技术，开「降疑心」决议）

汇合：`BRG_begin_phase_two`（开始第二阶段，+20 情报）→ ★`BRG_the_stench_of_deceit`（谎言的恶臭）→ `BRG_political.10`「A Sneaking Suspicion」（一丝怀疑），解锁「反抗可能」。

**第二阶段：处理三支军团**

`BRG_the_stench_of_deceit` 后三条：
- `BRG_a_veil_over_every_eye`（蒙蔽双眼，反间谍）
- `BRG_extend_our_logistics`（提升后勤能力，警察系统）
- `BRG_a_mole_in_every_hq`（无处不在的线人）

→ **互斥**：`BRG_a_temporary_solution`（临时解决方案，扶查理曼）／`BRG_the_only_way_forward`（唯一前进之路，直接管制）
→ `BRG_dealing_with_chicken`（处理无头之鸡，德格雷尔失踪后的瓦隆）
→ **互斥**：`BRG_ready_the_cleaver`（准备刀俎，武力）／`BRG_ready_the_strings`（收紧狗链，渗透）
→ `BRG_encourage_eriksson`（怂恿埃里克松）→ `BRG_under_our_thumb`（由我们支配）
／`BRG_a_few_key_positions`（擒贼擒王）→ `BRG_in_our_palm`（由我们掌控）
→ ★`BRG_the_taste_of_victory`（胜利的滋味）→ ★`BRG_fighting_a_ghost`（除魔祛魅）→ `BRG_political.12`「Siring SiPo」

**第三阶段：设局与清洗**

★`BRG_setting_the_trap`（设下陷阱，`BRG_political.13` 破门）
→ `BRG_expand_concealment_operations`（扩大隐蔽行动）／`BRG_accelerate_the_wait`（加速等待）
→ ★`BRG_the_final_moves`（最后一幕）
→ `BRG_our_top_priority`（首要任务，降行动成本）／`BRG_find_the_loyal_troops`（找出忠诚部队）／`BRG_fake_our_movements`（伪造行踪，解锁降疑心与查理曼拆解）
→ 三条「已死」收尾：
- `BRG_the_silenced_rooster`（狂徒噤声，瓦隆）
- `BRG_the_slaughtered_lion`（待宰的雄狮，查理曼）
- `BRG_strangle_their_last_hope`（扼杀最后的希望，虞美人）
→ ★`BRG_a_thousand_years_secured`（千年大计，`BRG_political.40`「Order in Totality」）

**终局附录：诺瓦克／巴比线**

`BRG_A_New_Dawn`（新曙光，换掉迪特里希、启用巴比）→ `BRG_Raise_The_Cleaver`（高举屠刀）→ `BRG_There_Is_No_End`（永无尽头，工厂）／`BRG_There_Is_No_Relief`（没有宽恕，田野）→ `BRG_There_Is_Only_Himmler`（唯勃艮第永存）→ `BRG_Die_Erweckung`（觉醒）→ `BRG_The_Sword`（利剑，艾希曼）／`BRG_The_Shield`（坚盾，埃里克松）→ `BRG_A_Regretful_Decision`（一个遗憾的决定）→ ★`BRG_Clouds_Over_The_Black_Sun`（乌云遮蔽黑日）。

### 4.3 工业树（34 节点）

两条并行主线，加一条后期石油线。

**A. 生活型态／野兽派城市（6）**
`BRG_lebenskultur`（生活型态）→ `BRG_expand_autobahns`（扩张高速公路）→ ★`BRG_grand_plans`（宏伟蓝图）→ `BRG_raze_neighbourhoods`（夷平街区）／`BRG_new_era_surveillance`（新时代监控）→ `BRG_true_brutalist_design`（真正的野兽派设计，`BRG_infra.2`「北巴黎的重生」）。

**B. 劳动文化／鲁多莫（8）**
`BRG_arbeiterkultur`（劳动文化）→ ★`BRG_industrialbezirk_rodomo`（鲁多莫工业区，`BRG_infra.4` 艾希曼报告：奖励惩罚亲属、安非他命、假救援承诺）→ `BRG_expand_mines`（扩张矿场）→ `BRG_forced_relocation`（强制迁移）／`BRG_factories_of_their_destruction`（毁灭他们的工厂）→ `BRG_work_is_freedom`（劳动即自由，`BRG_infra.5` 马克龙日记）→ ★`BRG_expanding_our_reach`（扩张触角）→ `BRG_fuel_of_progress`（原油之路）。

**C. 石油（20）**
`BRG_found_olberschaffungsburo`（石油采购局）→ **互斥**：
- `BRG_going_under_curtain`（帷幕之下，走私）→ `BRG_small_opening_of_border`（小开国门）→ `BRG_funnel_through_brettons`（借布列塔尼转运）／`BRG_pressure_nordsee`（施压北海）→ `BRG_burgundian_oil_rigs`（勃艮第油井）→ `BRG_norman_pipeline`（诺曼管道）→ `BRG_blackest_of_markets`（最黑的市场）
- `BRG_synthethische_kraffstoffproduktion`（合成燃料）→ `BRG_study_bergius_production`（研究贝吉乌斯法）／`BRG_look_into_rubber`（橡胶问题）→ `BRG_integrate_rodomo_facilities`（整合鲁多莫）→ `BRG_expand_operations`（扩大业务）→ `BRG_ration_usage`（配给使用）／`BRG_no_more_generosity`（不再慷慨）
- `BRG_survey_campaigns`（勘探运动）→ `BRG_oil_wells_of_paris_basin`（巴黎盆地油井）／`BRG_produce_liquefied_coal`（煤液化）→ `BRG_prime_pumps`（启动油泵）→ `BRG_worth_its_weight_in_gold`（值回票价）

### 4.4 农业树（27 节点）

`BRG_das_landwirtschaftsamt`（农业部）→ 三条按「给谁吃」分岔：

- **给工厂**（`BRG_cop_priority_flag`）：`BRG_food_for_factories`（给工人的残渣）→ `BRG_a_simple_ration`（简单配给）→ `BRG_industrial_aids`（工业补助）／`BRG_expand_rodomo_sillos`（扩建筒仓）→ `BRG_fields_of_grain`（粮田）
- **给要紧的人**（`BRG_worker_priority_flag`）：`BRG_food_for_those_who_matter`（要紧之人的面包）→ `BRG_establish_priority_lists`（生命清单）→ `BRG_forget_outer_circle`（放弃外围）／`BRG_crack_the_whip`（挥鞭）→ `BRG_waste_not_or_want_not`（不浪费不短缺）
- **应急**：`BRG_emergency_stockpile_measures`（紧急储备）→ `BRG_develop_new_fertilizers`（新肥料）／`BRG_specialized_assistance`（专项援助）→ `BRG_industriebauernhof_projekte`（工业农场计划）

汇合：`BRG_the_final_measures`（最终措施）→ `BRG_a_second_try`（再试一次，`BRG_agriculture_phase_2`）→
- `BRG_raze_the_cities`（焚城）→ `BRG_survival_of_the_fittest`（适者生存）
- `BRG_tighten_the_belts`（勒紧裤带）→ `BRG_grab_it_all`（全拿走）
→ `BRG_burgundian_diet`（勃艮第餐点）→ **互斥**：
- `BRG_nothing_shall_remain`（不留一物）→ `BRG_root_of_indulgence`（放纵之源）
- `BRG_some_can_stay`（有些人可以留下）→ `BRG_needs_of_the_few_outwiegh_the_many`（少数人的需要重于多数人）
→ ★`BRG_a_solved_problem`（问题解决，`BRG_agri.8`：粮荒「解决」了，同时有人举报统计造假）。

### 4.5 教育树（25 节点）

`BRG_education_waiting_for_text`（教育方案）→ 两条：

- **改写历史**：`BRG_new_history`（新历史）→ `BRG_erase_degeneracy`（抹除堕落）／`BRG_cleanse_mistakes`（清洗谬误）→ `BRG_burgundian_irredentism`（勃艮第收复主义）→ `BRG_deal_with_the_legions`（处理军团）
- **换掉课本与老师**：`BRG_new_program`（新课程）→ `BRG_search_for_professors`（寻找教授，绑架/诱骗）／`BRG_burn_the_old_books`（焚书）→ `BRG_jean_mabire_in_every_school`（每所学校都要有让·马比尔的教材）→ `BRG_authenitiziat`（本真化）→ `BRG_our_germanic_hertiage`（我们的日耳曼遗产）→ **互斥**：`BRG_french_are_not_german`（法国人不是日耳曼人）／`BRG_our_brothers_the_french`（法国人是我们的兄弟）→ `BRG_our_lineage_secured`（血统稳固）

→ ★`BRG_a_second_attempt`（再试一次，`BRG_EDUCATION_FAILURE` 时开）→
- `BRG_atompshere_of_degeneracy`（堕落氛围）→ `BRG_our_ideals_are_forever`（理想永存）／`BRG_no_more_second_chances`（不再有第二次机会）→ `BRG_destroy_it_all`（全部毁掉）→ `BRG_salt_the_earth`（盐碱大地）
- `BRG_a_culture_of_weakness`（软弱文化）→ `BRG_keep_them_in_our_grasp`（握在掌心）→ `BRG_make_an_example`（杀一儆百）／`BRG_get_inside_their_heads`（钻进他们脑子）

### 4.6 对外树（shared 后 28 节点）

**A. 拉格纳查尔方案（对法）**
`BRG_fall_ragnachar`（拉格纳查尔方案，宣战 FRA、德格雷尔失踪）→ `BRG_penal_repair_battalions`（惩戒维修营）→ `BRG_confiscate_all_decadence`（扫除颓废，抢钱）。

**B. 大象计划（南非战争）**
`BRG_globalplan_elefant`（大象计划）→ `BRG_sowing_the_seeds_of_discontent`（播撒不满）→ `BRG_growing_the_chaos`（制造混乱）／`BRG_cutting_the_cords`（切断补给线）→ `BRG_schencks_empty_tanks`（申克的空油箱）／`BRG_mullers_broken_supply`（穆勒的断供）→ `BRG_elefant_the_final_moves`（大象计划最后一步）→ **互斥**：`BRG_out_of_the_shadows`（走出阴影，派志愿军）／`BRG_hiding_in_plain_sight`（藏于明处，只给物资）→ `BRG_igniting_huttigs_rage`（点燃胡蒂希之怒）。

**C. 德国：海德里希支线**
`BRG_the_call_to_arms`（号召参战）→ `BRG_in_heydrichs_wake`（在海德里希身后）／`BRG_flood_the_border`（淹没边境）→ `BRG_death_from_a_mile_away`（一英里外的死亡）→ `BRG_terrorkampagne`（恐怖战役）／`BRG_leading_the_charge`（领冲锋）→ `BRG_the_spartan_phalanx`（斯巴达方阵）／`BRG_blot_out_the_sun`（遮蔽太阳）→ `BRG_fire_and_brimstone`（硫磺烈火）。

**D. 德国：海德里希失败后**
`BRG_a_predictable_failure`（可预见的失败）→ `BRG_evacuate_loyal_officers`（撤走忠诚军官）→ `BRG_nuclear_keepsakes`（核遗产）／`BRG_withdraw_the_elites`（撤走精锐）→ `BRG_blow_the_passes`（炸毁隘口）／`BRG_a_learning_opportunity`（学习机会）。

> **设计提示**：这 28 个节点是「勃艮第唯一向外伸手的地方」。1.10 把旧版庞大的「全球计划」压缩成 **南非一场代理人战争 + 德国内战输血**，没有「黑色国际」这个系统（见 5.6）。

---

## 5. 关键事件链与名场面

### 5.1 调查板（Investigations GUI）

- 入口：`BRG_unternehmen_ludwig` 设 `BRG_Investigating_DeGrelle`，并有 `gui_alert_visible`。
- 玩法：`BRG_Investigations_Decisions_Category` 下 23 项决议——「授权调查」（`BRG_Open_GUI`）、降疑心（Little／High／Massive）、加情报（`BRG_Get_Little_Intel`／`BRG_Get_Lots_Intel`）、加警察、扶兰格马克、要挟查理曼／瓦隆。
- 叙事载体：`BRG_political.2/3/4/7/9` 全部是**艾希曼写给希姆莱的短笺**（「Reichsführer-SS, …Sincerely yours, Oberführer Adolf Eichmann」）。成功／失败／线索冷掉，各有一封。
- 证据条目：`BRG_WLN_Evidence_Desc_1..15`、`BRG_CHR_Evidence_Desc_1..22`、`BRG_RPY_Evidence_Desc_1..9`、`BRG_DeGrelle_Evidence_Desc_1..5`——**这是原作最重要的「可复用文本资产」**，全是碎片化罪证，写法可以直接学。

### 5.2 工人分配（鲁多莫与「工人储备」）

- 工业树 `BRG_industrialbezirk_rodomo` 设 `BRG_Rodomo_Workers/Effeciency/Output/Cost` 四个变量，挂 `BRG_infra_tree_rodomo_dynamic_modifier`。
- 决议 `BRG_domestic_industry_category`（11 项）：提高效率／产出／建造／容量，各有「普通版」与「任务版」；`BRG_precious_minerals`、`BRG_shipyard_construction`。
- 关键机制：`BRG_expand_the_camps` 解锁「以熟练工人换建造速度」，`BRG_sonnenfinsternis` 解锁「以熟练工人换工厂产出」。**每一次加速都在扣 `BRG_Skilled_Worker_Pop_Monthly_Change`。**
- 名场面：`BRG_infra.4` 艾希曼的报告——把「激励手段」写成技术清单（惩罚亲属、公开羞辱、非致残切割、过期安非他命、假救援承诺），最后一段平静地说「唯一的失败是劣等人死亡数高于预期，我们不得不停工处理尸体」。

### 5.3 「黑色国际」：1.10 里不存在

- 全库检索 `Internationale`／`Schwarze International`／「黑色国际」：勃艮第内容中**没有任何对应系统**。
- 现在替代它的是三样东西：`BRG_globalplan_elefant`（南非）、`BRG_gcw_*`（德国内战）、`BRG_expand_the_pipeline`＋布列塔尼走私（军火换金牙）。
- **结论**：如果我们的设计里出现「勃艮第资助全球法西斯网络」的大系统，那是**新增设定**，不是还原。要做，必须放在自建子模组里并明确标注。

### 5.4 「全球计划」的现状

- 旧版的「Globalplan」在 1.10 只剩一个焦点名 `BRG_globalplan_elefant`（大象计划），内容是：给南非战争双方添柴、炸油轮、断桥梁、逼胡蒂希发疯。
- 描述里仍保留「如果推倒正确的多米诺，这场冲突可以升级成远超代理人战争的东西」——**这是留给扩展的钩子，也是原作唯一还开着的「全球升级」口子。**

### 5.5 Ragnarök：被留下的空壳（重要）

- 名称：`BRG_idea_project_gjallarhorn`（加拉尔号角工程）描述整段是「雷神之锤砸碎尘世巨蟒，世界将在自己的诸神黄昏中净化」。
- 实体：`BRG_nuclear.1`–`.30` 共 28 个事件仍在文件里（地堡工程 Hoddmimisholt／Lifthrasir、瑞士曝光、铀危机、导弹井、兰格马克偷核、查理曼持核），**但 `BRG_nuclear.30`（「the tree starts」）没有任何触发者**；核分支已从国策树移除。同类孤儿还有 `BRG_political.11`「Rodomo」。
- 遗留 loc：`BRG_Nuclear_War_Ending_TT`（「All it takes is one man to change the world forever...」）与 `BRG_Novak_Barbie_Ending_TT` 都没有被引用。
- **判断**：1.10 把「勃艮第主动引发全球核战」的旧结局整段下线，改由「崩溃 → 内战 → 德国干预」收束。核武器只作为**崩溃时的同归于尽选项**（`BRG_collapse.13/14`、`BRG_used_nukes_on_baddies`）保留。

### 5.6 1.10.0c 删了什么、留了什么（清单）

**删／停用（脚本仍在但不可达）**

| 内容 | 证据 |
|---|---|
| 核战／地堡／诸神黄昏整条线 | `BRG_nuclear.30` 无触发者；国策树无核节点；`BRG_Nuclear_War_Ending_TT` 未被引用 |
| 旧版「全球计划」大盘 | 仅剩 `BRG_globalplan_elefant` 南非支线；无全球网络系统 |
| 旧版多阶段巨型政治树 | 被「新开场树 + 政治三阶 + 三棵内政树」替换；文件头注释写着 "New Starting Tree"、"NEW OPENING TREE" |
| 「经济系统」 | `BRG_opening.17` 直接 `BRG_Econ_Off`＋`can_not_use_econ_system`，移除全部 TNO 经济 dynamic modifier，换成自建变量表 |
| 调试残留 | `BRG_political.50`「Debug Event」、`BRG_Debug` 命名空间下若干事件仍在 |

**留下并在用（必须尊重）**

| 内容 | 说明 |
|---|---|
| Domestic GUI（`BRG_domestic_gui`，12 项决议） | 建造速度、工厂产出、核拨款、PUS、操练、军备加速、卖枪给查理曼／兰格马克、从布列塔尼买枪 |
| 调查板 GUI + 证据库 | 上节所述 |
| 军团支持度变量体系 | `HimmlerSupport`／`CharlemagneSupport`／`LangemarckSupport`／`WalloonSupport`，按州存储 |
| 鲁多莫动态修正 | `BRG_infra_tree_rodomo_dynamic_modifier` |
| 崩溃机制 + 游戏规则 | `burgundy_collapse_status`（DEFAULT／DISABLED；**`FIFTYFIFTY` 选项有定义但无人处理**） |
| 诺瓦克／巴比终局 | `BRG_novak_barbie.1`–`.15` |
| 虞美人／格鲁埃 | `BRG_political.35`–`.39`、`.59`–`.60` |
| 德格雷尔猎杀 + 尸检反转 | `BRG_huntdegrelle.1`–`.13`（没有 `.5`，共 12 个） |
| 德国干预收尾 | `BRG_ai_collapse.1`–`.17`、`.101` |

### 5.7 十个「名场面」（写作时当标杆）

1. **肖像画**（`BRG_opening.2`）：新肖像与元首同尺寸、同挂高；SS 照做，外交官「tut-tut」；结尾一句「谁会为几张石版画打一场内战？」
2. **取名**（`BRG_opening.4`）：母亲在死亡通知上写「拉尔斯」，因为「西格弗里德」太长，她怕自己撑不到写完。
3. **蘑菇云**（`BRG_opening.7`）：全篇最克制的胜利描写，最后落在「希姆莱笑了」。
4. **失败**（`BRG_opening.8`）：报纸头版「ATTEMPT ON THE FÜHRER'S LIFE」，他先怒骂，再「多年来第一次感到彻底的迷茫」。
5. **波尔之死**（`BRG_opening.17`）：希姆莱把经济崩溃的证据当成「伪造的叛国材料」，一句「Take him away」。
6. **诺瓦克面试**（`BRG_opening.18`）：「你怎么改进完美？」
7. **牙科记录**（`BRG_huntdegrelle.8`）：尸体不是德格雷尔——因为 1941 年的体检记录对不上补牙位置。
8. **处决法兰西**（`BRG_political.39`）：希姆莱不看尸体、只感受后坐力，擦手，回头确认卫兵敬礼是否标准。
9. **鲁多莫日记**（`BRG_infra.5`）：夏尔·马克龙用偷来的纸笔写「我的死期快到了」，最后一句是希望孩子活到骑士团国崩溃。
10. **停电**（`BRG_novak_barbie.6`）：电网崩溃 → 电围栏失效 → 瘦骨嶙峋的工人拿着扳手冲进控制室。

---

## 6. 文风拆解：14 条可执行规则

> 每条给：**规则 → 英文原文 → 汉化对照 → 拆解 → 我们怎么写**。
> 所有例句均出自 1.10.0c 原文件。

### 规则 1｜用「一个人 + 一个具体地点」开场，不要用国名和时代

> **EN**：*"General Carl-Heinrich von Stülpnagel stared out the window of his limousine, watching Nanzig shrink further and further into the distance."*
> **中**：*「卡尔-海因里希·冯·施蒂尔普纳格尔将军凝视着豪华轿车的窗外，看着南齐锡在视野中渐渐远去。」*

**拆解**：第一句就给「谁、在哪、正在失去什么」。国家命运完全藏在「南齐锡在变小」这个视觉里。
**我们怎么写**：事件开头禁止「随着……」「在……的背景下」。先写一个人正在做的一件小事（等电话、签字、擦手、找眼镜）。

### 规则 2｜让「物件」承载政治，而不是让旁白解释政治

> **EN**：*"It was the exact same size, and even more shockingly, was ordered to be hung at the exact same height as the portrait of Hitler."*
> **中**：*「而且尺寸还相同，更令人震惊的是，这些画被要求挂在和元首肖像画同一个高度。」*

**拆解**：僭越不需要写「希姆莱野心膨胀」，只需要写画框尺寸和钉子高度。
**我们怎么写**：每个国策/事件至少找一个可测量的物件（几厘米、几号字、几分钟、几克口粮）。

### 规则 3｜用官僚文书体写恐怖，让「建议」二字完成杀戮

> **EN**：*"2. Aryan Factory Manager FALCO VON COCCEJI … RECOMMENDATION: Liquidation of Von Cocceji and identified slaves."*
> **中**：*「2.雅利安男性工厂经理法尔科·冯·科克采伊……建议：清除冯·科克采伊及身份确认的奴隶。」*

**拆解**：全篇没有一个形容词，恐怖来自「编号 + 罪名 + 建议」的格式。
**我们怎么写**：凡是群体性暴行，优先用报告／备忘录／审讯记录；标题用「REPORT:」「MEMO:」「SUB:」；结尾固定一句「HEIL HIMMLER」。

### 规则 4｜数字代替形容词

> **EN**：*"723 incidents of malicious destruction of property, 6287 arrests for rioting, 39 murders and 12 grievous injuries were reported …"*
> **中**：*「723 起恶意破坏财物事件，6287 人因骚乱被捕，39 起谋杀，12 起重伤。」*

**拆解**：数字的「精确」本身就是冷酷；而 6287 与 39 的并置又暗示了统计口径的荒谬。
**我们怎么写**：写镇压、生产、死亡时给具体数字；不要写「大量」「无数」。数字之间要留一个不协调的比例。

### 规则 5｜反讽：让受害者用加害者的话术说服自己

> **EN**：*"O-of course, all f-f-for our race…" She picked up the pen and shakily scrawled "Lars" … because she didn't know if she could stay composed long enough to write all nine letters of the name Siegfried.*
> **中**：*「好……好吧，一切……为……为了我们的种族……」……在死者姓名一栏潦草地写下了「拉尔斯」——西格弗里德这个名字太长了，她不知道自己是否能坚持到写完。*

**拆解**：口号、结巴、九个字母，三层同时起作用；最痛的一刀藏在「写不完名字」这个非常具体的小事上。
**我们怎么写**：让普通人复述官方话术，然后在某个细节上崩掉（写不完、说不全、数不清）。

### 规则 6｜把最大的暴力放在句末或直接省略

> **EN**：*"…for what felt like the first time in years…"* → 选项：**"Himmler smiled."**
> **中**：*「这样的表情好像是数年间第一次出现在他的脸上。」* → 选项：**「希姆莱笑了。」**

**拆解**：核爆的震撼不写，写「笑」；读者自己补完那层恐怖。
**我们怎么写**：事件描述的最后一个句子不要总结意义；用一个动作、一个表情、一个未完成的句子收尾。

### 规则 7｜视角轮换：同一件事至少给两种「文件」

> **EN**：官方报告（`BRG_political.21`："TO THE REICHSFÜHRER-SS | FOR IMMEDIATE DELIVERY… HEIL HIMMLER"）；囚犯日记（`BRG_infra.5`："My name is Charles Macron. I am a citizen of the French Republic…"）；报纸（`BRG_nuclear.15`："The Antwerp Beobachter"）。

**拆解**：同一事件，官方版说「大获全胜」，日记版说「我一周被打五次」，报纸版说「椰子失窃暴露恐怖分子」。
**我们怎么写**：一条事件链里至少安排一次视角切换；不要整条链都用「我们」的宣传部口吻。

### 规则 8｜黑色幽默＝错位的日常逻辑，不是讲笑话

> **EN**：*"…the theft of the coconuts which really exposed the heinous crimes of the terrorists…"*
> **中**：*「正是椰子失窃案真正揭露了恐怖分子的滔天罪行。」*

**拆解**：荒谬来自「用最严肃的语调讨论最琐碎的失物」。华夫饼（`BRG_nuclear.20`）、香肠节（`BRG_education.4`）同理。
**我们怎么写**：让官僚把一件小事（甜点、椰子、地毯）当成重大政治案件来办，全程不许笑。

### 规则 9｜让制度说自己的话：宣传腔 + 具体后果并置

> **EN**：*"…our brilliant Aryan scientists have developed new methods to calculate the exact caloric intake that each individual worker requires … exactly the minimum to continue working -- but no more."*
> **中**：*「幸好我们这里有最杰出的雅利安科学家，他们已经开发出了新的模式，可以精确计算出每个工人需要的卡路里摄入量。我们必须确保只供给他们继续工作所需的最低水平的食物，一点不多。」*

**拆解**：「精确」「最低」「一点不多」三个词把「科学」变成了死刑判决。
**我们怎么写**：正面词汇（效率、节约、科学、秩序）后面必须紧跟一个可量化的残酷结果，不加评论。

### 规则 10｜时间戳与流水账制造宿命感

> **EN/中**（`BRG_political.12`）：*"At 0630 … At 0700 … At 0900 … At 1200 … At 1500 … At 1837 … At 1838 … At 1911 … Just after 2300 hours, the man fell asleep, crying into his pillow."*
> *「中欧时间6:30……7:00……9:00……12:00……15:00……18:37……18:38……19:11……23:00，男人哭湿了枕头，睡着了。」*

**拆解**：从「男孩」到「男人」的称呼变化 + 精确到分钟的时间，一天之内完成一个人的崩坏。
**我们怎么写**：写「体制如何塑造人」时用日程表结构；结尾回到一个私人的、羞耻的动作。

### 规则 11｜反派要有身体：胃、汗、酒、手抖

> **EN**：*"Himmler's hand trembled; the whiskey in the glass threatening to spill. … It debased him. It sullied him."*
> **中**：*「希姆莱的手止不住地颤抖，杯中的威士忌几乎要撒出来……这杯中物腐化了希姆莱，让他陷入堕落。」*

**拆解**：他的意识形态是「斯巴达式节制」，身体却在发抖、出汗、喝酒——理念与肉体的落差就是人物。
**我们怎么写**：给每个核心人物固定一个身体毛病（胃、牙、失眠、耳背），在压力场景复用它。

### 规则 12｜用编号与地名替代人名，制造「被处理过」的世界

> **EN**：*"Subject 1"*、*"KZ-Lager Reimen"*、*"Report 205"*、*"Apartment Block 18B"*、*"Departmental Note"*
> **中**：*「对象1」「赖门集中营」「报告205」「公寓楼18B」「部门注」*

**拆解**：人被编号，地点被德语化（Neu-Burgund、Sankt Franz、Luterzia），世界先被语言改造，再被物理改造。
**我们怎么写**：新占区一律用「改名后的地名 + 旧名括注」；文件里的人物用编号，只有私人场景才给名字。

### 规则 13｜结局用「仪式性的收尾动作」，不用总结陈词

> **EN**：*"Himmler withdrew a cloth to clean his hands, and departed the room again. … This time he stopped for a moment, halfway down the path, and looked back to make sure the guards had addressed him correctly."*
> **中**：*「他掏出手帕擦了擦手，走出了房间……希姆莱这次在半路上停了下来，回头看了看，确认警卫是不是在好好地向自己行送别礼。」*

**拆解**：杀人之后擦手、检查敬礼——权力的空虚全部在这两个动作里。
**我们怎么写**：事件结尾写「他接下来做了什么小事」，不要写「这标志着……」。

### 规则 14｜不可靠叙述：让官方文本自己露馅

> **EN**：*"Despite our best efforts, it seems that the famine in Burgundy has only gotten worse. This should not in any way be attributed to failures of planning amongst the State or SS, but instead by the sheer weight of degeneracy among the native population."*
> **中**：*「尽管我们竭尽全力，勃艮第的饥荒似乎只是愈演愈烈。这绝不该归咎于国家或党卫队的计划失误，而应归咎于原住民纯粹的堕落。」*

**拆解**：前一句承认失败，后一句立刻甩锅；读者一眼看穿，说话人却深信不疑。
**我们怎么写**：官方口吻永远「先承认现象、再否认原因、最后归罪受害者」；不要替它加旁白纠正。

### 6.1 「故事性」到底从哪来（六件套）

| 要素 | 原作做法 | 反例（不要写） |
|---|---|---|
| **视角** | 具体人（将军、母亲、囚犯、警卫、记者） | 「勃艮第决定……」 |
| **时间地点** | 精确到分钟／街道／房间号 | 「多年以后」 |
| **人物** | 公开身份 + 私下算盘 + 身体毛病 | 只有头衔 |
| **物件** | 画框、牙科记录、口粮克数、扳手 | 抽象名词 |
| **冲突** | 同一件事的两种解释互相打架 | 单声道宣传 |
| **反讽／留白** | 说一半、做一半、笑一下 | 把意义讲透 |

---

## 7. 对我们 34 个国策的定位建议

> 前提：我们的 34 个节点**不得改动原作 178 节点**，只能在自建子模组里以新 ID 追加，并挂在原作已有的 flag／树上。以下按「能不能接」分类。

### 7.1 可以安全接入的六个「接口位」

| 接口 | 原作锚点 | 可挂什么 | 风险 |
|---|---|---|---|
| A. 开场树侧枝 | `BRG_start_tree_complete` 之前 | 1962–64 的「等待期」小分支（情报、走私、军团人事） | 低。原作这段本来就空，只有 18 个节点 |
| B. 政治树第一阶侧枝 | `BRG_Investigating_DeGrelle` | 具体调查手段、证据链小分支 | 低。不要改 `BRG_Degrelle_Sus` 的初始值 |
| C. 鲁多莫／工业侧枝 | `BRG_infra_tree_rodomo_dynamic_modifier` | 工人管理、事故、破坏小分支 | 中。会碰 `BRG_Rodomo_*` 变量，必须只读或小幅加减 |
| D. 教育树侧枝 | `BRG_education_debug_waiting_on_you_tex` | 学校、教材、教师线 | 低。原作教育线最像「半成品」，留白多 |
| E. 虞美人／抵抗侧枝 | `BRG_resistance_dead`、`BRG_political.35`–`.39` | 抵抗组织内部视角、格鲁埃前史 | 中。不能改写 `BRG_political.39` 的结果 |
| F. 崩溃后残局 | `BRG_Revolt_Happened`、`BRG_Post_Anarchy` | 内战中的第三方势力、地方政权 | 高。会与 `BRG_collapse.*`、`BRG_ai_collapse.*` 抢状态 |

### 7.2 会直接冲突、不要碰的节点

| 冲突点 | 原因 |
|---|---|
| `BRG_a_thousand_years_secured` 的「三死」条件 | 它要求 `BRG_walloon_dead`／`BRG_charlemagne_dead`／`BRG_resistance_dead` 同时成立；任何新增「救下某军团」的分支都会让主线永远卡死 |
| `BRG_collapse.100` 的失控州判定 | `BRG_Revolt_Calculation` 用「失控州数 > 控制州数一半」；新增割地/独立会提前引爆 |
| `BRG_Econ_Off`／`can_not_use_econ_system` | 勃艮第已退出 TNO 经济系统；不要试图「恢复经济 GUI」 |
| `HimmlerSupport` 等四组支持度 | 全树共用，随意加减会让 `allow_branch` 与 AI 权重失真 |
| `BRG_fall_ragnarchar_allowed` | 德国侧设置；不要在自建内容里提前 set，否则三棵内政树会早开 |
| 诺瓦克／巴比 15 个事件 | 结局已写死人物命运（巴比、诺瓦克、舍伦贝格被处决；艾希曼、埃里克松存活） |

### 7.3 34 个节点的推荐配比（结构模板）

如果我们的 34 个是「一条支线」，建议按「一小三中」拆，避免一次铺太大：

| 模块 | 节点数 | 挂点 | 作用 |
|---|---|---|---|
| 引子（2–3） | 3 | A | 给玩家一个「为什么现在要做这件事」的具体理由（一个人、一份报告） |
| 调查／人事（8–10） | 9 | B | 可重复的小决议 + 3–4 个一次性事件，产出「证据」类变量 |
| 经济／生产（8–10） | 9 | C | 与鲁多莫变量挂钩，必须自带代价（熟练工人、口粮、稳定） |
| 意识形态／教育（6–8） | 7 | D | 教材、改名、教师，配 2 个「反噬」事件 |
| 收束（4–6） | 6 | 自建终点 | 一个明确的「阶段完成」flag，供后续扩展或结局调用 |

**硬性要求**：
- 新 ID 一律加我们自己的前缀（如 `TNOXXX_`），不复用 `BRG_`。
- 新文件放 `common/national_focus/`、`events/`、`localisation/simp_chinese/`，用 `shared_focus` 追加，不改 `tno_burgundy_main` 本身。
- 任何新 flag 都要在 `on_startup` 或首个事件里显式初始化，避免读档脏数据。

### 7.4 「成功结局」怎么写才不像外挂

原作的成功只有两种：**「全清但国家空心化」**（诺瓦克／巴比线）与**「暂时没崩」**。我们的结局若想「更好」，必须付三种代价中的至少两种：

1. **物质代价**：明确扣掉人力、工厂、口粮、稳定中的两项，并在 loc 里写出来（不要藏在 modifier 里）。
2. **叙事代价**：必须失去一个原作人物（死、叛、被架空），且这个人的死在事件里有名字、有场景。
3. **结构代价**：不能取消 `BRG_collapse` 机制。可以「延后」「缩小范围」「换一种崩法」，但不能 `clr_country_flag = BRG_collapsed` 之后当无事发生。

**推荐写法（四段式）**：
1. **胜利的错觉**：一份超额完成的报告 + 一个具体的好消息（粮食回来了／城市安静了）。
2. **代价显形**：同一份报告的第二页，或者另一个人的视角，出现对不上的数字。
3. **人物的选择**：希姆莱（或继任者）明知不对仍然签字；给出 2–3 个选项，全部有代价，没有「正确选项」。
4. **收尾动作**：擦手、关灯、把报告放到一边；最后一句不解释意义。

**反例（一眼外挂）**：
- 「勃艮第完成了自我革新，成为一个高效的国家」——违反主题 1。
- 新增一个「善良派系」一夜掌权——违反 `BRG_a_thousand_years_secured` 的人物命运。
- 用决议直接把 `BRG_collapsed` 清掉——等于删掉原作结局。
- 让格鲁埃／虞美人主动与党卫队合作——违反 `BRG_political.39` 的处决事实。

---

## 8. 不能碰 / 可以扩展

### 8.1 不能碰、不能改（红线）

| 类别 | 具体内容 | 原因 |
|---|---|---|
| 国家与树 ID | `BRG`、`tno_burgundy_main`、178 个 focus ID | 上游存档、AI 权重、其他子模组都依赖 |
| 核心 flag | `BRG_start_tree_complete`、`BRG_fall_ragnarchar_allowed`、`BRG_political_phase_2/3`、`BRG_infrastructure_phase_1/2`、`BRG_agriculture_phase_1/2`、`BRG_Famine_Begun`、`BRG_Education_Crisis_Begun`、`BRG_Revolt_Happened`、`BRG_collapsed` | 任一被提前 set／清除都会让主线错位 |
| 人物命运 | 希姆莱（三种死法）、波尔被处决、诺瓦克／巴比／舍伦贝格被处决、格鲁埃被处决、德格雷尔假死、艾希曼与埃里克松存活 | 终局 15 个事件已写死 |
| 经济系统 | `BRG_Econ_Off`、`can_not_use_econ_system` | 勃艮第不用 TNO 经济 GUI |
| 崩溃机制 | `BRG_Revolt_Calculation`、`BRG_collapse.100/101/102/103`、`burgundy_collapse_status` | 这是 1.10 的骨架，不是可选内容 |
| 上游文件 | `TNO_Germany_Base.txt`、`TNO_GER_Germany_GCW_scripted_effects.txt` | 只读；不要为了配合我们而改德国侧 |
| 资源 | `gfx/`、`sound/`、`interface/Burgundy/*` | 只引用，不覆盖 |

### 8.2 可以扩展的空白（按优先级）

| 优先级 | 空白 | 理由 | 建议形态 |
|---|---|---|---|
| ★★★ | 1962–64「等待期」 | 开场树只有 18 节点，节奏极慢，玩家无事可做 | 3–5 节点的情报／人事侧枝 |
| ★★★ | 教育树的「学校现场」 | 原作多为政策层，缺一间教室的具体故事 | 2–3 个校园视角事件 |
| ★★☆ | 鲁多莫的「工人个体」 | 有日记（`BRG_infra.5`），但没有反复出现的人物 | 一个贯穿的囚犯角色 + 3 个节点 |
| ★★☆ | 虞美人的组织内部 | 只有行动报告，没有会议、分歧、失败 | 2–3 个抵抗者视角事件 |
| ★★☆ | 崩溃后的地方政权 | `collapse` 只写了大势，地方空白 | 1 条 4–6 节点的小支线 |
| ★☆☆ | 「大象计划」的非洲现场 | 全是勃艮第视角，缺当地视角 | 1–2 个胡蒂希或南非视角事件 |
| ✗ | 核战／诸神黄昏结局 | 1.10 已下线，`BRG_nuclear.30` 无触发 | 不建议复活；如要做，必须独立子模组并明确「非官方」 |

### 8.3 术语与本地化对照（写作必查）

| 英文 | 汉化用词 | 备注 |
|---|---|---|
| Ordensstaat | 骑士团国 | 全篇最高频，不要写成「骑士团国家」 |
| Reichsführer-SS | 党卫队全国领袖 | 不要简称「领袖」（那是元首） |
| Burgundian System | 勃艮第体制 | — |
| Nanzig | 南齐锡 | 首都 |
| Germania | 日耳曼尼亚 | 德国首都 |
| Rodomo | 鲁多莫 | 工业区 |
| SS-Charlemagne | 查理曼军团 | 汉化全篇用「查理曼」，不要写「夏洛曼」 |
| SS-Langemarck | 兰格马克军团 | 注意不是「兰格马克」 |
| SS-Walloon | 瓦隆军团 | — |
| Léon Degrelle | 莱昂·德格雷尔 | — |
| Bert Eriksson | 贝尔特·埃里克松 | — |
| Red Poppy | 虞美人 | **不是「红罂粟」**；这是汉化组定名 |
| Henri Grouès | 亨利·格鲁埃 | — |
| Untermensch | 劣等人 | — |
| Aryan | 雅利安 | — |
| Black Sun | 黑太阳 | — |
| National Socialism | 民族社会主义 | 汉化用「民族社会主义」，不是「国家社会主义」 |

> **注意**：英文仍有 75 条长文本未汉化（`BRG_gcw` 6、`BRG_ai_collapse` 5、`BRG_collapse` 4 等）。我们若引用这些段落，需自行翻译并在自建 loc 里补齐，不能假设汉化包已有。

---

## 附录 A：关键 flag 速查

| flag | 设置者 | 作用 |
|---|---|---|
| `BRG_assassination_failed` | `BRG_opening.8` | 解锁「计划有变」 |
| `BRG_start_tree_complete` | `BRG_unlock.1` | 开政治树第一阶；关闭开场树 |
| `BRG_fall_ragnarchar_allowed` | 德国事件 | 开对法焦点 + 三棵内政树 |
| `german_civil_war` | 德国 | 海德里希支线前提 |
| `BRG_political_phase_2/3` | `BRG_unlock.2/3` | 政治树阶段闸门 |
| `BRG_infrastructure_phase_1/2` | `BRG_unlock.4/5` | 工业树阶段闸门 |
| `BRG_agriculture_phase_1/2` | `BRG_unlock.8/9` | 农业树阶段闸门 |
| `BRG_Famine_Begun` | `BRG_unlock.8` | 开饥荒决议分类 |
| `BRG_Education_Crisis_Begun` | 教育事件 | 教育危机 |
| `BRG_EDUCATION_FAILURE` | 教育事件 | 开「再试一次」 |
| `BRG_walloon_dead` / `BRG_charlemagne_dead` / `BRG_resistance_dead` | 三条清洗线 | 「千年大计」前置 |
| `BRG_Operations_Begun` | `BRG_setting_the_trap` | 开行动决议分类 |
| `BRG_Start_Novak_Barbie` | 终局前置 | 开「新曙光」 |
| `BRG_Post_Anarchy` | 崩溃后 | 开「觉醒」 |
| `BRG_Revolt_Happened` / `BRG_collapsed` | `BRG_Fire_Revolt` | 崩溃状态 |
| `BRG_used_nukes_on_baddies` | 崩溃核选项 | 战后惩罚 |
| `BRG_Econ_Off` / `can_not_use_econ_system` | `BRG_opening.17` | 关闭经济系统 |

## 附录 B：本次核对过的文件

```
core/common/national_focus/tno_burgundy.txt
core/common/national_focus/tno_burgundy_shared.txt
core/common/national_focus/tno_burgundy_domestic_political.txt
core/common/national_focus/tno_burgundy_domestic_industry.txt
core/common/national_focus/tno_burgundy_domestic_agriculture.txt
core/common/national_focus/tno_burgundy_domestic_education.txt
core/events/TNO_BurgundyDomesticEvents.txt
core/events/TNO_BurgundyForeignEvents.txt
core/common/decisions/TNO_BRG.txt
core/common/decisions/categories/TNO_burgundy_categories.txt
core/common/ideas/tno_burgundy.txt
core/common/characters/Reich - Burgundy.txt
core/common/on_actions/TNO_Burgundy_on_actions.txt
core/common/scripted_effects/TNO_Burgundy_scripted_effects.txt
core/common/game_rules/TNO_game_rules.txt
core/history/countries/BRG - Burgundy.txt
core/localisation/english/TNO_Burgundy_l_english.yml
tno_cn/localisation/simp_chinese/TNO_Burgundy_l_simp_chinese.yml
core/events/TNO_Germany_Base.txt（仅取触发段）
core/common/scripted_effects/TNO_GER_Germany_GCW_scripted_effects.txt（仅取 flag 段）
```

---

*本报告只做原作分析，未改动任何模组文件、未撰写我方新文本、未打包。*
