| 组 | 检查项 | 结果 | 证据 |
| --- | --- | --- | --- |
| 1 国策树 | focus BRGX_oe_converge_1 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:537 |
| 1 国策树 | focus BRGX_oe_converge_2 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:583 |
| 1 国策树 | focus BRGX_oe_converge_3 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:607 |
| 1 国策树 | focus BRGX_oe_charter 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:641 |
| 1 国策树 | focus BRGX_oe_recognition 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:659 |
| 1 国策树 | focus BRGX_oe_amnesty 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:677 |
| 1 国策树 | focus BRGX_oe_archive 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:695 |
| 1 国策树 | focus BRGX_oe_endgame_archive 存在 | PASS | tno_ordensstaat_ext/common/national_focus/tno_burgundy.txt:712 |
| 1 国策树 | converge_1 读 4 个 BRGX_plan_*_done | PASS | 命中 4/4 |
| 1 国策树 | converge_3 读 BRGX_plan_*_done（3/4 组合） | PASS | 命中 4/4，3/4 组合 9 组 |
| 1 国策树 | converge_2 读 BRGX_oc_crisis_resolved | PASS | 命中 |
| 1 国策树 | converge 的 6 个内部分支门槛仍保留（双通道） | PASS | 缺失 [] |
| 1 国策树 | 34 个 focus 全部带 visible | PASS | 实际 34 处 |
| 1 国策树 | 4 个 plan flag + crisis flag 都由兄弟模块 set_country_flag 写入 | PASS | 写入点 5/5，global 误用 [] |
| 1 国策树 | 根节点 visible = { tag = BRG } | PASS |  |
| 1 国策树 | 根节点 available 保留三条件 | PASS |  |
| 1 国策树 | 根节点绝对坐标 x=2, y=4 | PASS |  |
| 1 国策树 | 34 个 focus 全部用绝对 x/y，0 个 relative_position_id / offset | PASS | relative=0 offset=0 绝对=34 |
| 1 国策树 | 34 个 focus 坐标全部可解析 | PASS | 解析 34/34 |
| 1 国策树 | 坐标落在 x 2..30 / y 4..10（与 TNO 原树 y -5..3 不重叠） | PASS | x 2..30  y 4..10 |
| 1 国策树 | 34 个 focus 无坐标重叠 | PASS | 重叠 [] |
| 1 国策树 | tno_burgundy.txt 无 BOM、无 CRLF | PASS | bom=False crlf=0 |
| 1 国策树 | BRGX_archive_sealed 被 endgame_archive 设置 | PASS |  |
| 2 全球计划 | BRGX_plan_elefant_done 由 final 决议设置 | PASS | BRGX_Global_Plan/common/decisions/zz_brgx_gp_elefant.txt:174 |
| 2 全球计划 | BRGX_plan_kondor_done 由 final 决议设置 | PASS | BRGX_Global_Plan/common/decisions/zz_brgx_gp_kondor.txt:178 |
| 2 全球计划 | BRGX_plan_baer_done 由 final 决议设置 | PASS | BRGX_Global_Plan/common/decisions/zz_brgx_gp_bar.txt:177 |
| 2 全球计划 | BRGX_plan_wolf_done 由 final 决议设置 | PASS | BRGX_Global_Plan/common/decisions/zz_brgx_gp_wolf.txt:179 |
| 2 全球计划 | BRGX_plan_converged 由 900 设置 | PASS |  |
| 2 全球计划 | BRGX_gp_conference_open 由 900 设置 | PASS | 临时 flag：带 days |
| 2 全球计划 | 900 不含 declare_war_on | PASS |  |
| 2 全球计划 | 900 不含 nuclearwar | PASS |  |
| 2 全球计划 | 900 不含 end_game | PASS |  |
| 2 全球计划 | 900 不含 annex | PASS |  |
| 2 全球计划 | 900 不含 create_wargoal | PASS |  |
| 3 秩序委员会 | BRGX_oc_crisis_resolved 存在（被设置） | PASS | brg_ordnung/events/brg_ordnung_events.txt:374 |
| 3 秩序委员会 | BRGX_oc_permanent_emergency 存在（被设置） | PASS | brg_ordnung/events/brg_ordnung_events.txt:405 |
| 3 秩序委员会 | 变量 BRG_ord_ordnung 存在 | PASS | brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt:13 |
| 3 秩序委员会 | 变量 BRG_ord_treue 存在 | PASS | brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt:14 |
| 3 秩序委员会 | 变量 BRG_ord_arbeit 存在 | PASS | brg_ordnung/common/scripted_effects/brg_ordnung_effects.txt:15 |
| 3 秩序委员会 | 事件 BRGX_oc.500 存在 | PASS | brg_ordnung/events/brg_ordnung_events.txt |
| 3 秩序委员会 | 事件 BRGX_oc.501 存在 | PASS | brg_ordnung/events/brg_ordnung_events.txt |
| 3 秩序委员会 | 事件 BRGX_oc.510 存在 | PASS | brg_ordnung/events/brg_ordnung_events.txt |
| 3 秩序委员会 | .7 转交 .500/.510 | PASS |  |
| 3 秩序委员会 | .501 设置 BRGX_oc_crisis_resolved | PASS |  |
| 3 秩序委员会 | 兼容层使用 TNO 真实变量 BRG_Skilled_Worker_Pop | PASS | 31 处 |
| 3 秩序委员会 | 兼容层使用 TNO 真实变量 BRG_Cops_Pop_State_Counter | PASS | 8 处 |
| 3 秩序委员会 | 兼容层使用 TNO 真实变量 BRG_Cops_National_Reserve | PASS | 13 处 |
| 3 秩序委员会 | 兼容层使用 TNO 真实变量 BRG_Monthly_Intel_Gain | PASS | 5 处 |
| 4 结局层 | BRGX_epilogue_loaded 由 on_startup 设置 | PASS |  |
| 4 结局层 | 事件 BRGX_ep.90 存在 | PASS | BRGX_Epilogue/events/BRGX_ep_events.txt |
| 4 结局层 | 事件 BRGX_ep.10 存在 | PASS | BRGX_Epilogue/events/BRGX_ep_events.txt |
| 4 结局层 | 事件 BRGX_ep.11 存在 | PASS | BRGX_Epilogue/events/BRGX_ep_events.txt |
| 4 结局层 | 事件 BRGX_ep.12 存在 | PASS | BRGX_Epilogue/events/BRGX_ep_events.txt |
| 4 结局层 | BRGX_success_ready 有计算点 | PASS |  |
| 4 结局层 | BRGX_convene_conclave 读 conference_open + success_ready | PASS |  |
| 5 开挂 | 引用 BRGX_ep.90 | PASS |  |
| 5 开挂 | BRGX_epilogue_loaded 作为可见条件 | PASS |  |
| 5 开挂 | 7 个按钮 | PASS | 实际 7：['jump_tree', 'unlock_plans', 'complete_plans', 'unlock_success', 'epilogue', 'supply', 'all'] |
| 5 开挂 | 按钮写入 BRGX_plan_elefant_done 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_plan_kondor_done 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_plan_baer_done 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_plan_converged 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_gp_conference_open 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_oc_crisis_resolved 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_success_ready 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_oe_converge_1 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_oe_converge_2 与上游一致 | PASS |  |
| 5 开挂 | 按钮写入 BRGX_oe_converge_3 与上游一致 | PASS |  |
| 5 开挂 | 无旧 .10/.11/.12 残留引用（cheat 内） | PASS | cheat 内命中 0 |
| 6 TNO 引用 | BRG_unter_der_schwarzen_sonne 的读取点均有 has_country_flag/has_completed_focus 保护 | PASS | 读取 6 处 / 受保护 6 处 / 写操作 1 处 |
| 6 TNO 引用 | BRG_start_tree_complete 的读取点均有 has_country_flag/has_completed_focus 保护 | PASS | 读取 5 处 / 受保护 5 处 / 写操作 6 处 |
| 6 TNO 引用 | BRG_the_final_moves 的读取点均有 has_country_flag/has_completed_focus 保护 | PASS | 读取 6 处 / 受保护 6 处 / 写操作 2 处 |
| 7 违禁扫描 | end_game = 0 | PASS | 0 命中 |
| 7 违禁扫描 | declare_war_on = 0 | **FAIL** | BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:362; BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:370; BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:378 |
| 7 违禁扫描 | nuclearwar = 0 | PASS | 0 命中 |
| 7 违禁扫描 | ragnarok = 0 | **FAIL** | BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:461; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:462; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:463; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:465; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:466; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:469 |
| 7 违禁扫描 | type = annex = 0 | **FAIL** | tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48 |
| 7 违禁扫描 | annex_everything = 0 | **FAIL** | tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48 |
| 8 修复1 永久紧急 | 委员会 .510 同时写 BRG_ord_ / BRGX_oc_ 两个 flag | PASS |  |
| 8 修复1 永久紧急 | 委员会 init 同时清两个 flag | PASS |  |
| 8 修复1 永久紧急 | 结局层 trigger 读两个 flag | PASS |  |
| 8 修复1 永久紧急 | 结局层 effects 读两个 flag | PASS |  |
| 8 修复2 会议死锁 | 900 写永久 BRGX_gp_conference_ready | PASS |  |
| 8 修复2 会议死锁 | conference_open 仍是 180 天临时窗口 | PASS |  |
| 8 修复2 会议死锁 | 会议决议 visible 用 ready OR open | PASS |  |
| 8 修复3 委员会权威 | 结局层有权威判定分支 | PASS |  |
| 8 修复3 委员会权威 | 权威分支内不写 BRGX_axis_council_* 档位旗标 | PASS | 权威分支长度 294 字符 |
| 8 修复3 委员会权威 | 兜底分支内仍保留档位旗标写入 | PASS |  |
| 8 修复3 委员会权威 | 委员会侧仍是唯一写 BRGX_axis_council 变量的地方 | PASS |  |
| 9 德国干涉 | 13 条决议全部存在 | PASS | 实际 13：['BRGX_gcw_back_hgr_1', 'BRGX_gcw_back_hgr_2', 'BRGX_gcw_back_hgr_3'] |
| 9 德国干涉 | 分类 id 与决议文件块名一致 | PASS |  |
| 9 德国干涉 | 分类只在德国内战期间可见 | PASS |  |
| 9 德国干涉 | 19 个事件全部存在 | PASS | 实际 19：['BRGX_gcw.10', 'BRGX_gcw.11', 'BRGX_gcw.12', 'BRGX_gcw.13', 'BRGX_gcw.14', 'BRGX_gcw.15'] |
| 9 德国干涉 | 事件全部 is_triggered_only | PASS |  |
| 9 德国干涉 | german_civil_war* 只读（0 处 set/clr_global_flag） | PASS | 0 处 |
| 9 德国干涉 | german_civil_war* 有读取点（含 _end / 4 个 vic） | PASS | 18 处 |
| 9 德国干涉 | BRGX_recognition_germany 由本模块设置 | PASS |  |
| 9 德国干涉 | 所有被设置的 BRGX_recognition_* 都在结局层枚举里 | PASS | 设置 1 个，未枚举：[] |
| 9 德国干涉 | HGR 线排除 TNO 国策 BRG_the_call_to_arms | PASS |  |
| 9 德国干涉 | HGR 线排除 BRG_GCW_advisor_level_1_flag | PASS |  |
| 9 德国干涉 | HGR 线排除 BRG_GCW_advisor_level_2_flag | PASS |  |
| 9 德国干涉 | HGR 线排除 BRG_GCW_advisor_level_3_flag | PASS |  |
| 9 德国干涉 | 未虚构 BRG_gcw_aid_heydrich_category 相关 flag（只读改造前状态） | PASS |  |
| 9 德国干涉 | 只新增自有文件（12 个 .txt/.yml），无 replace_path | PASS | 实际 12 个文件 |
| 10 GCW v1.2.1 | 树 ID 为 BRGX_HGR_civil_war 且全包唯一 | PASS |  |
| 10 GCW v1.2.1 | 80 个 shared_focus（无内部重复） | PASS | 实际 80 条 / 去重 80 |
| 10 GCW v1.2.1 | 全部 shared_focus 以 HGR_ 开头（TNO 命名约定） | PASS | 不符合：[] |
| 10 GCW v1.2.1 | 根焦点 HGR_burgerkrieg 在列表中 | PASS | HGR_burgerkrieg |
| 10 GCW v1.2.1 | 树只在勃艮第支持下分配给 HGR（factor 0 + 带条件 modifier） | PASS |  |
| 10 GCW v1.2.1 | 没有无条件匹配 HGR 的 modifier（不会抢 TNO 原树） | PASS | 无条件块 0 个 |
| 10 GCW v1.2.1 | 换树效果成对出现且带 has_focus_tree 守卫 | PASS |  |
| 10 GCW v1.2.1 | 反同盟 effect 设置 anti_heydrich_pact_chain_begins | PASS |  |
| 10 GCW v1.2.1 | 反同盟 effect 设置 BRGX_hgr_pact_neutralized 幂等标记 | PASS |  |
| 10 GCW v1.2.1 | 反同盟 effect 清除 anti_heydrich_pact_formed | PASS |  |
| 10 GCW v1.2.1 | 反同盟 effect 移除三方 Anti_Heydrich_Pact 精神 | PASS |  |
| 10 GCW v1.2.1 | 反同盟 effect 拆阵营 + 恢复三方互战 | PASS |  |
| 10 GCW v1.2.1 | 反同盟只挂在 HGR 两条路径上（keepalive + 决断支援） | PASS | 调用点 2 处 |
| 10 GCW v1.2.1 | 投降修正 -0.20 / -0.15 都在精神里 | PASS |  |
| 10 GCW v1.2.1 | 瞭望事件用 surrender_progress < 0.5 判定“还顶得住” | PASS | 4 处 |
| 10 GCW v1.2.1 | descriptor 版本 1.2.1 | PASS |  |
| 10 GCW v1.2.1 | 12 个脚本/loc 文件全部就位 | PASS | 实际 12 |
| 10 GCW v1.2.1 | 中英各 123 键 | PASS | en 123 / sc 123 |
| 11 TNO 覆盖 | 覆盖文件存在且 919 行 | PASS | 实际 919 行 |
| 11 TNO 覆盖 | 恰好 4 个 bypass 块 | PASS | 实际 4 |
| 11 TNO 覆盖 | 4 个被 bypass 的 focus 都在文件内 | PASS |  |
| 11 TNO 覆盖 | bypass 只加 ordensstaat_ext 命名空间的东西（不新增 focus / ID / 数值） | PASS |  |
| 11 TNO 覆盖 | 括号平衡 / 无 replace_path | PASS |  |
| 12 最终包 | 焦点事件文件命名空间为 ordensstaat_ext_ev | PASS | ['ordensstaat_ext_ev'] |
| 12 最终包 | 33 个焦点事件，ID 无重复 | PASS | 实际 33 个 / 去重 33 |
| 12 最终包 | 34 处 completion_reward 调用的 34 个事件全部已定义 | PASS | 调用 34，缺失 [] |
| 12 最终包 | 34 个 focus 都有 completion_reward | PASS | 实际 34 |
| 12 最终包 | 焦点事件全部 is_triggered_only | PASS | 实际 33 |
| 12 最终包 | 诊断事件 ordensstaat_ext.930 已定义且被调试决议引用 | PASS |  |
| 12 最终包 | 焦点事件无 option 缺 ai_chance/name | PASS |  |
| 12 最终包 | 模块 loc 中英各 356 键 | PASS |  |

TOTAL 135 FAIL 4
FAIL: 7 违禁扫描 | declare_war_on = 0 | BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:362; BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:370; BRGX_GER_Intervention/common/scripted_effects/BRGX_germany_intervention_effects.txt:378
FAIL: 7 违禁扫描 | ragnarok = 0 | BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:461; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:462; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:463; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:465; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:466; BRGX_Epilogue/common/scripted_effects/BRGX_ep_effects.txt:469
FAIL: 7 违禁扫描 | type = annex = 0 | tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48
FAIL: 7 违禁扫描 | annex_everything = 0 | tno_ordensstaat_ext/events/ordensstaat_ext_events.txt:48
