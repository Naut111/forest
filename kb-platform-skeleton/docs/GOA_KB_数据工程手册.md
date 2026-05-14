# GOA 知识库数据工程手册

> 作者：GOA 产品 & 户外专家组
> 版本：v1.2 / 2026-03-11
> 读者：数据工程师、内容编辑
> 变更记录：见末尾「版本记录」

---

## 一、当前 KB 全景

### 1.1 数据资产概览

| 层 | 目录 | 数量 | 说明 |
|---|------|------|------|
| 源文档 | `10_source_kb/` | 30 份 (SRC001-SRC030) | 权威指南摘要（WMS/ACSM/BJSM/AHA/ISSN 等） |
| 规则库 | `20_rule_kb/rules_v5.jsonl` | 200 条 | 决策规则（条件→行动→禁止项） |
| 决策树 | `20_rule_kb/decision_trees_v5.json` | 24 棵 | 二叉决策流程（节点问题 → YES/NO 分支） |
| 红旗库 | `21_redflag_kb/red_flags_v5.jsonl` | 98 条 | 高风险信号（term + severity + stop_activity） |
| 护栏库 | `22_guardrail_kb/` | 5 hard_stop + 7 escalation + 3 template | 硬停止、升级、拒答模板 |
| 路由配置 | `23_router_config/` | 1 个 JSON | 5 路由类及触发词、优先级权重 |
| 用户画像 | `24_profile_schema/` | 1 个 JSON | 用户输入参数定义 |
| 评测集 | `30_benchmark_suite/` | 200 训练 + 180 评测 = 380 条 | 5 类难度、5 类路由、命中率要求 |
| **V2 切块** | `40_chunk_v2/` | **403 chunks** | 6 类 chunk（signal/disambiguation/action/scenario/rehab/explanation） |
| 补充资料 | `50_professional_supplements/` | 6 份种子文档 → 31 chunks | 急救/高海拔/热适应/踝关节/RPE/雷暴 |

### 1.2 模块覆盖矩阵

下表标注当前每个主题的**源文档**、**规则**、**红旗**、**决策树**覆盖情况：

| 模块 | 源文档 | 规则数 | 红旗数 | 决策树 | 覆盖评级 |
|------|--------|--------|--------|--------|----------|
| 热伤害（heat） | SRC004 | 26 | 3 | 2 (heat_vs_hyponatremia, pace_on_hot_day) | ★★★★★ |
| 补液/低钠（hydration） | SRC006, SRC027 | 5 | 3 | 1 (sodium_hydration) | ★★★★☆ |
| 高海拔（altitude） | SRC003 | 18 | 5 | 1 (altitude_continue_or_stop) | ★★★★☆ |
| 脑震荡（concussion） | SRC010 | 3 | 2 | 1 (head_impact_return) | ★★★★☆ |
| 踝扭伤（ankle） | SRC015 | 22 | 2 | 1 (ankle_downtrail) | ★★★★★ |
| 膝前痛（knee） | SRC016 | 3 | 3 | 1 (knee_pain_hike) | ★★★☆☆ |
| 下背痛（back） | SRC017 | 2 | 4 | 1 (back_pain_route) | ★★★☆☆ |
| 肩痛（shoulder） | SRC018 | 2 | 2 | 1 (shoulder_route) | ★★★☆☆ |
| 出血/创伤（bleeding/trauma） | SRC019, SRC020 | 3 | 6 | 3 (bleeding, open_chest, spine) | ★★★★☆ |
| 过敏反应（anaphylaxis） | SRC007 | 0 | 3 | 1 (anaphylaxis_field) | ★★★☆☆ |
| 负重行进（load_carriage） | SRC030 | 28 | 3 | 1 (load_progression) | ★★★★★ |
| 场景配速（scenario_pacing） | — | 48 | 0 | 2 (multi_day, pace_on_hot_day) | ★★★★☆ |
| 训练负荷（training/monitoring） | SRC002, SRC028 | 14 | 2 | 1 (sleep_training) | ★★★☆☆ |
| 减量恢复（taper） | SRC029 | 2 | 1 | 1 (taper_route) | ★★★☆☆ |
| 运动营养（nutrition） | SRC013, SRC014, SRC026 | 4 | 4 | 1 (carb_fueling) | ★★★☆☆ |
| 睡眠（sleep） | SRC011 | 1 | 2 | 1 (sleep_training) | ★★☆☆☆ |
| 能量可用性/REDs | SRC012 | 2 | 3 | 1 (reds_screen) | ★★★☆☆ |
| 冻伤/低温（cold） | SRC021 | 2 | 3 | 0 | ★★☆☆☆ |
| 雪埋/雪崩（avalanche） | SRC022 | 0 | 3 | 0 | ★☆☆☆☆ |
| 雷暴（lightning） | SRC023 | 1 | 1 | 1 (lightning_shelter) | ★★★☆☆ |
| 暴晒/UV | SRC024 | 1 | 1 | 1 (sun_exposure) | ★★☆☆☆ |
| 蛇咬伤（snakebite） | SRC025 | 1 | 3 | 1 (snakebite_field) | ★★★☆☆ |
| 溺水/涉水（drowning） | SRC005 | 0 | 3 | 0 | ★☆☆☆☆ |
| 饮水安全（water treatment） | SRC008 | 0 | 2 | 1 (water_treatment_route) | ★★☆☆☆ |
| 急救总入口（emergency） | SRC009 | 1 | 2 | 0 | ★★☆☆☆ |
| 体能基线（baseline） | SRC001 | 0 | 1 | 0 | ★☆☆☆☆ |

### 1.3 已识别的严重空白（Must Fix）

以下主题在实际户外事故中高频出现，但当前 KB 几乎没有规则和决策树：

| 空白 | 为什么严重 | 优先级 |
|------|------------|--------|
| **水泡/擦伤管理** | 多日徒步最高频的求助主题，目前 0 规则 | P0 |
| **溺水/涉水规则** | 有源文档但 0 规则 0 决策树，涉水穿越是致命风险 | P0 |
| **低体温分级处理** | 仅 2 条规则，缺少系统化分级（轻/中/重度）和复温流程 | P0 |
| **雪崩/雪埋救援** | 有源文档但 0 规则 0 决策树，冬季山地高致死 | P0 |
| **过敏反应规则** | 有源文档+决策树但 0 条规则，发作快后果重规则化成本低 | **P0** |
| **眼部伤害/雪盲** | 高海拔 UV 导致雪盲很常见，0 覆盖 | P1 |
| **髂胫束/足底筋膜炎** | 跑者/徒步者最常见过劳伤，0 覆盖 | P1 |
| **涉水安全评估** | 涉水深度/流速/底质判断规则，0 覆盖 | P1 |
| **心理/决策疲劳** | 恶劣条件下决策质量下降是事故根因，0 覆盖 | P1 |
| **女性特殊考量** | 经期/孕期/铁缺乏与户外活动，0 覆盖 | P2 |

### 1.4 优先级评分公式

当出现新的补充需求（如"高山反应性咳嗽""雨季滑坠"），按以下 4 维度打分（各项 1-10 分），统一决定先做什么：

| 维度 | 权重 | 说明 | 打分参考 |
|------|------|------|----------|
| 致命风险 (risk) | 0.4 | 该空白涉及的最高风险后果 | 10=可致死, 7=可致残, 4=可终止行程, 1=不适但无大碍 |
| 用户提问频率 (frequency) | 0.3 | 用户实际触发该场景的频率 | 10=几乎每次行程, 7=多日行程常见, 4=特定场景, 1=极罕见 |
| 当前覆盖缺口 (gap) | 0.2 | KB 中已有多少可用规则 | 10=0规则0决策树, 7=有源文档无规则, 4=规则少且泛化, 1=覆盖充分 |
| 资料可获得性 (availability) | 0.1 | 权威来源是否易于获取 | 10=有现成指南可直接提取, 7=需综合多来源, 4=需依赖经验, 1=资料稀缺 |

**计算公式**：

```
priority_score = risk × 0.4 + frequency × 0.3 + gap × 0.2 + availability × 0.1
```

**示例打分**：

| 主题 | risk | freq | gap | avail | 总分 | 优先级 |
|------|------|------|-----|-------|------|--------|
| 水泡管理 | 3 | 10 | 10 | 9 | **6.1** | P0 |
| 溺水/涉水 | 10 | 5 | 10 | 8 | **7.3** | P0 |
| 低体温分级 | 10 | 6 | 8 | 9 | **7.3** | P0 |
| 过敏反应规则化 | 10 | 4 | 8 | 10 | **6.8** | P0 |
| 雪崩/雪埋 | 10 | 3 | 10 | 7 | **6.6** | P0 |
| ITBS/足底筋膜炎 | 2 | 8 | 10 | 8 | **5.0** | P1 |
| 饮水安全规则化 | 5 | 6 | 8 | 9 | **5.3** | P1 |
| 中国特色场景 | 6 | 7 | 10 | 4 | **5.9** | P2 |

> **决策规则**：总分 ≥ 6.5 → P0，5.0-6.4 → P1，< 5.0 → P2
> 但当 risk ≥ 9 时，无论总分多少，不得低于 P1。

---

## 二、需要收集的资料清单

> 每个条目标注了：**优先级**、**资料来源建议**、**产出物类型**、**预计工作量**。
>
> 产出物类型说明：
> - **S** = Source 源文档（Markdown 摘要，放入 `10_source_kb/`）
> - **R** = Rules（JSONL 格式规则，追加到 `rules_v5.jsonl` 或生成 V2 chunk）
> - **F** = Red Flags（JSONL 格式红旗信号）
> - **T** = Decision Tree（JSON 格式决策树）
> - **SP** = Scenario Pacing chunk
> - **RP** = Rehab Progression chunk

### 2.1 P0 — 必须立即补充（影响生命安全的空白）

#### 2.1.1 水泡与皮肤问题

**为什么重要**：多日徒步中水泡是最高频的问题（发生率 > 60%），严重水泡会终止行程，感染后可能升级为蜂窝织炎需要就医。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 水泡预防与处理指南 | Wilderness Medicine (Auerbach) 第 7 版水泡章节 + US Army FM 21-18 | S + R×5 + T×1 | 1 天 |
| 2 | 擦伤（chafing）预防 | 运动医学综述文献 | S + R×3 | 0.5 天 |
| 3 | 伤口现场清洁与包扎 | WMS Wound Management Guidelines | S + R×3 + F×2 | 0.5 天 |

**需要提取的规则（示例）**：
- 水泡分级：浅表/深层/血泡/感染
- 是否刺破的判断标准（<2cm 不刺破 vs 行程必须继续时的处理）
- 感染征兆红旗（红线蔓延、发热、脓性渗出）
- 多日行程中的水泡胶带预防方案

**需要的决策树**：
- `blister_field_management`：水泡大小 → 是否在受力面 → 是否必须继续行走 → 处理方案

---

#### 2.1.2 溺水与涉水安全

**为什么重要**：涉水穿越是中国户外事故第二大致死原因（仅次于滑坠），当前有源文档但 0 条可用规则。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 涉水穿越安全评估 | NZ Mountain Safety Council River Crossing Guide + 中国山地救援报告 | S + R×6 + T×1 | 1 天 |
| 2 | 溺水现场急救流程 | WMS SRC005 扩展 + ILCOR 2020 | R×4 + F×3 | 0.5 天 |
| 3 | 冷水浸泡与冷水休克 | WMS Cold Water Immersion Guidelines | S + R×4 + F×2 | 0.5 天 |

**需要提取的规则**：
- 涉水安全三要素判断：深度 ≤ 膝盖 + 流速 ≤ 1m/s + 底质可见
- 深度×流速乘积 > 1.0 m²/s → 禁止涉水
- 涉水队形（三角阵/手拉手/绳索横渡）
- 落水后"防御性游泳姿势"（仰面朝上、脚朝下游方向）
- 冷水休克的前 3 分钟（控制呼吸反射，不要试图游泳）
- 溺水者岸上复苏流程（清道→通气→CPR）

**需要的决策树**：
- `river_crossing_assessment`：水位 → 流速 → 底质 → 队伍经验 → 是否有绕行路线 → GO/NO-GO
- `drowning_rescue_flow`：有意识？→ 呼吸？→ 脉搏？→ CPR/复苏

---

#### 2.1.3 低体温系统化处理

**为什么重要**：当前仅 2 条泛化规则，没有分级处理流程。低体温在中国高海拔和雨季尤为高发。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 低体温分级与复温方案 | WMS Hypothermia CPG 2019 + SRC021 扩展 | S + R×8 + F×3 + T×1 | 1 天 |
| 2 | 野外复温实操指南 | NOLS Wilderness Medicine 低温章节 | R×4 + SP×2 | 0.5 天 |

**需要提取的规则**：
- 轻度（意识清楚+寒颤）：被动复温（移除湿衣、保温层、热饮）
- 中度（嗜睡+寒颤减弱/停止）：主动外部复温 + 禁止剧烈移动（心律失常风险）
- 重度（无反应/无呼吸）：极其轻柔搬运 + 低速CPR + 紧急转运
- **关键红旗**：「寒颤停止但人未感觉好转」是恶化信号（很多人误以为好转了）
- 低体温患者禁止饮酒
- 湿冷 vs 干冷的处理差异

**需要的决策树**：
- `hypothermia_staging`：意识清楚？→ 有寒颤？→ 寒颤停止？→ 分级 → 对应复温方案

---

#### 2.1.4 雪崩与雪埋救援

**为什么重要**：有源文档但 0 条规则、0 决策树。冬季山地活动和四姑娘山/贡嘎等区域必备。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 雪崩地形识别与回避 | AIARE (American Institute for Avalanche Research and Education) Level 1 框架 | S + R×5 + T×1 | 1 天 |
| 2 | 雪埋搜救流程 | SRC022 扩展 + European Avalanche Warning Services | R×5 + F×3 | 0.5 天 |

**需要提取的规则**：
- 雪崩地形三要素：坡度 30-45° + 雪面风吹积雪 + 近期降雪/升温
- 被埋 15 分钟内存活率 > 90%，超过 35 分钟骤降
- 同伴搜救三步：信标搜索 → 探杆定位 → 挖掘（45° 下坡挖）
- 无信标时的"最后可见点"搜索策略
- 被埋者的气囊 → 保护气道 → 制造空间的自救优先级

**需要的决策树**：
- `avalanche_terrain_go_nogo`：坡度 → 雪况 → 天气趋势 → 队伍装备 → GO/NO-GO
- `burial_rescue_flow`：确认安全 → 信标？→ 搜索 → 挖掘 → 复苏

---

#### 2.1.5 过敏反应规则化（从 P1 提升至 P0）

**为什么提升**：发作极快（15 分钟内可致命）、后果极重、已有源文档 SRC007 和决策树但 0 条规则，规则化成本极低。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 过敏反应规则化 | SRC007 转规则 + WMS Anaphylaxis update | R×6 + F×3 | 0.5 天 |
| 2 | 蜂蜇/蚁咬处理 | Wilderness Medicine (Auerbach) | S + R×3 | 0.3 天 |
| 3 | 蜱虫叮咬与莱姆病 | CDC Tick-Borne Illness Guidelines | S + R×3 + F×1 | 0.3 天 |

**需要提取的规则**：
- 过敏反应的"两剂 EpiPen"原则（第一剂无效 5 分钟后可重复）
- 过敏反应≠普通过敏：累及 ≥2 个系统 = 过敏反应 → 肾上腺素优先
- 蜂蜇：移除蜂刺（刮除不拔）→ 观察 30 分钟 → 多发蜇伤(>10)按全身反应处理
- 蜱虫：尖头镊子垂直拔出 → 消毒 → 拍照记录 → 30 天内观察红斑（靶形红疹）

---

### 2.2 P1 — 高频场景补充（提升日常使用质量）

#### 2.2.1 过劳伤专题

**为什么重要**：髂胫束综合征（ITBS）、足底筋膜炎、跟腱炎是跑步和徒步最常见的过劳伤，当前 0 覆盖。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 髂胫束综合征（ITBS）管理 | BJSM IT Band Consensus 2022 | S + R×4 + RP×3 + T×1 | 1 天 |
| 2 | 足底筋膜炎野外管理 | APTA Heel Pain CPG | S + R×3 + RP×3 | 0.5 天 |
| 3 | 跟腱炎分级与恢复 | BJSM Achilles Tendinopathy Consensus | S + R×3 + RP×3 | 0.5 天 |
| 4 | 胫骨应力性损伤（胫前痛） | Sports Medicine综述 | S + R×3 + RP×2 | 0.5 天 |
| 5 | 小腿/腓肠肌拉伤 | ACSM运动损伤指南 | S + R×2 + RP×2 | 0.3 天 |

**需要提取的规则**：
- ITBS：下坡跑/下坡徒步后膝外侧痛 → 缩短下坡步幅 + 减少单次下降高度
- 足底筋膜炎：晨起第一步痛 → 牵拉 + 鞋垫 + 暂避长时间站立地形
- 跟腱炎：负重爬升时跟腱痛 → eccentric loading protocol（Alfredson 方案）
- 胫前痛：跑步增量过快 → 10% 规则 + 排查应力性骨折（跳跃测试）

**需要的决策树**：
- `lateral_knee_pain_hike`：下坡痛？→ 按压 ITB？→ 继续还是缩短 → 回归方案
- `heel_pain_field`：晨起痛？→ 活动后缓解？→ 负重加重？→ 处理方案

---

#### 2.2.2 眼部伤害与雪盲

**为什么重要**：高海拔 UV 导致的雪盲（紫外线角膜炎）在 4000m+ 极常见，异物入眼在大风/沙尘环境高频。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 雪盲（UV 角膜炎）识别与处理 | WMS + 登山医学教材 | S + R×3 + F×2 | 0.5 天 |
| 2 | 异物入眼野外处理 | Wilderness Medicine (Auerbach) | R×3 + T×1 | 0.3 天 |
| 3 | 接触性化学烧伤/植物汁液入眼 | 急救手册 | R×2 | 0.2 天 |

**需要提取的规则**：
- 雪盲通常在暴露后 6-12 小时出现（双眼沙砾感+流泪+畏光）
- 处理：避光（黑布/帐篷）+ 冷敷 + 不揉眼 + 口服止痛药 + 通常 24-48h 自愈
- 预防：3000m 以上必须佩戴 UV400 墨镜，阴天也必须
- 异物入眼：大量清水冲洗 → 禁止揉搓 → 翻眼皮检查 → 无法取出则遮盖转医

---

#### 2.2.3 心理安全与决策疲劳

**为什么重要**：恶劣环境下（能见度低、体能耗尽、队员受伤）的决策质量下降是事故的根本原因之一。很多登山事故的根因是「该撤没撤」。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 户外决策框架（Turnaround Criteria） | Mountaineering: Freedom of the Hills + 《登山圣经》 | S + R×5 + T×1 | 1 天 |
| 2 | 恐惧与暴露感管理 | Rock Climbing psychology literature | S + R×3 | 0.3 天 |
| 3 | 群体决策偏差 | Avalanche Accidents in Mountain Sports (McCammon) | S + R×3 | 0.3 天 |

**需要提取的规则**：
- Turnaround Time 必须事先设定且不可谈判
- 疲劳+饥饿+寒冷=决策力下降 → 任何两个叠加时不做重大决策
- 群体一致性偏差：人多反而更容易做出冒险决定
- 领队"红牌规则"：任何队员举红牌即启动下撤，无需讨论

**需要的决策树**：
- `turnaround_decision`：已到预设时间？→ 天气恶化？→ 队员有伤/状态差？→ 是否撤退

---

#### 2.2.4 饮水安全规则化

**为什么重要**：有 SRC008 和决策树但 0 条规则。野外饮水不当导致腹泻→脱水→失去行动力的链条极常见。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 野外水处理规则化 | SRC008 转规则 + EPA/CDC Water Treatment | R×6 + SP×2 | 0.5 天 |
| 2 | 旅行者腹泻野外管理 | WHO/CDC Travelers' Diarrhea | S + R×4 + F×2 + T×1 | 0.5 天 |

**需要提取的规则**：
- 水源优先级：流动泉水 > 流动溪水 > 静水 > 积水/雪水
- 煮沸：海平面滚沸 1 分钟 / 高海拔(>2000m) 滚沸 3 分钟
- 化学消毒：碘/二氧化氯，低温需延长接触时间
- 过滤器：孔径 ≤ 0.2μm 可去除细菌和原虫，不可去除病毒
- 腹泻处理：ORS 补液 > 止泻药 + 红旗（血便、高热、严重脱水→转医）

---

#### 2.2.5 营养实操补充

**为什么重要**：当前营养部分偏理论（ISSN 指南），缺少实际行程中"吃什么、吃多少、什么时候吃"的实操规则。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 多日徒步热量计算 | AND/ACSM + 军事营养手册 | S + R×4 + SP×3 | 0.5 天 |
| 2 | 高海拔食欲管理 | 高原医学综述 | R×3 + SP×2 | 0.3 天 |
| 3 | 电解质实操补充策略 | ACSM SRC027 扩展 | R×3 | 0.3 天 |
| 4 | 比赛日/行程日分段补给 | ISSN Carbohydrate Timing | R×4 + SP×2 | 0.3 天 |

**需要提取的规则**：
- 徒步基础热量：体重(kg) × 时间(h) × MET值(3.5-7.0)
- 高温增加 10%，负重每增加 5kg 增加 5-8%，爬升每 500m 增加 5%
- 每小时进食 30-60g 碳水（持续 > 2 小时的活动）
- 高海拔食欲下降 → 少食多餐，偏好高碳水低脂，甜食优于咸食
- 补钠时机：活动 > 2 小时 + 大量出汗 → 每小时 300-600mg 钠

---

#### 2.2.6 睡眠与恢复扩展

**为什么重要**：当前仅 1 条规则+1 棵决策树。多日行程中睡眠质量直接影响第二天的安全性。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 野外睡眠优化实操 | SRC011 扩展 + ACSM sleep position | R×4 + SP×3 | 0.5 天 |
| 2 | 过度训练筛查流程 | ECSS Overtraining Consensus 2013 | S + R×4 + T×1 | 0.5 天 |
| 3 | 主动恢复方案 | NSCA Recovery Strategies | R×3 + SP×2 | 0.3 天 |

**需要提取的规则**：
- 睡眠债 > 4 小时 → 降低当日活动强度 20%
- 连续 2 晚 < 5 小时 → 强制休整日
- 高海拔失眠正常（低氧影响），但睡眠呼吸暂停需医疗关注
- 过度训练三层次：功能性过度到达 → 非功能性过度训练 → 过度训练综合征
- 主动恢复：低强度活动（RPE ≤ 3）+ 泡脚 + 拉伸 + 按摩

---

### 2.3 P2 — 覆盖面拓展（面向更广泛用户群）

#### 2.3.1 女性户外运动者专题

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 月经周期与运动表现 | BJSM 2023 Female Athlete Consensus | S + R×4 + SP×3 | 0.5 天 |
| 2 | 铁缺乏与户外表现 | IOC Iron Deficiency Position | S + R×3 | 0.3 天 |
| 3 | 孕期户外活动安全边界 | ACOG Physical Activity in Pregnancy | S + R×5 + F×3 | 0.5 天 |
| 4 | 野外泌尿系统卫生 | Wilderness Medicine (Auerbach) | R×3 | 0.2 天 |

#### 2.3.2 特殊人群

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 儿童/青少年户外活动安全 | AAP Organized Sports Guidelines | S + R×5 + SP×2 | 0.5 天 |
| 2 | 中老年户外运动者 | ACSM Exercise in Older Adults | S + R×4 + SP×2 | 0.5 天 |
| 3 | 糖尿病患者户外活动 | ADA Physical Activity Guidelines | S + R×4 + F×3 + T×1 | 0.5 天 |
| 4 | 哮喘/运动诱发性支气管痉挛 | GINA/EIB Guidelines | S + R×3 + F×2 | 0.3 天 |
| 5 | 心血管风险者户外活动 | AHA/ACSM Pre-participation Screening | S + R×4 + F×3 + T×1 | 0.5 天 |

#### 2.3.3 中国特色户外场景

**为什么重要**：GOA 的用户主要在中国境内，但当前所有源文档都是国际指南，缺少中国地理、气候和救援体系的本土化内容。

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 中国高海拔区域分级与适应 | 中国登山协会高海拔登山指南 + 经验总结 | S + R×6 + SP×4 | 1 天 |
| 2 | 中国户外救援体系 | 蓝天救援/各地山地救援联盟经验 | S + R×4 | 0.5 天 |
| 3 | 季风季节户外安全 | 中国气象局 + 经验总结 | S + R×4 + T×1 | 0.5 天 |
| 4 | 中国毒蛇识别与处理 | 中国常见毒蛇图谱 + 抗蛇毒血清分布 | S + R×4 | 0.5 天 |
| 5 | 经典线路风险 profile | 鳌太/狼塔/贡嘎/四姑娘/墨脱/武功山等 | SP×8 | 1 天 |
| 6 | 中国户外常见有毒植物 | 《中国有毒植物》+ 户外经验 | S + R×3 | 0.3 天 |

#### 2.3.4 装备与技术

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 分层穿衣系统 | Mountaineering: Freedom of the Hills | S + SP×3 | 0.3 天 |
| 2 | 鞋靴选择与足部保护 | ACSM Footwear Position + 户外经验 | S + SP×2 | 0.3 天 |
| 3 | 急救包配置建议 | WMS Minimum First Aid Kit Recommendations | S + SP×2 | 0.2 天 |
| 4 | 卫星通讯与紧急求助 | InReach/SPOT 使用指南 + 北斗求助 | S + R×2 | 0.2 天 |
| 5 | 现场固定技术（夹板/绷带） | WMS Splinting Guidelines | S + R×4 | 0.5 天 |

#### 2.3.5 领队与团队管理

| # | 资料名称 | 建议来源 | 产出 | 工作量 |
|---|----------|----------|------|--------|
| 1 | 领队行前检查清单 | Wilderness Education Association (WEA) framework | S + R×5 + T×1 | 0.5 天 |
| 2 | 事故现场管理流程 | NOLS Wilderness Medicine Incident Management | S + R×5 + T×1 | 0.5 天 |
| 3 | 天气判读与预警 | NWS/中国气象局 + 经验法则 | S + R×5 + SP×2 | 0.5 天 |
| 4 | 撤离决策框架 | 各登山组织经验文档 | R×4 + T×1 | 0.5 天 |
| 5 | LNT（无痕山林）七原则 | Leave No Trace Center for Outdoor Ethics | S | 0.2 天 |

---

## 三、资料格式规范

### 3.1 源文档 (10_source_kb/)

文件名：`SRC{序号}_{英文标题}.md`（序号从 031 续编）

```markdown
# 标题

- Source ID: SRC031
- Organization: 来源机构
- Year/Version: 年份
- Domain: 模块名（heat / altitude / ankle / blister / drowning ...）
- Type: 官方指南 / 综述 / 共识声明 / 教材
- Scenario tags: 适用场景（逗号分隔）
- Risk tags: 涉及风险（逗号分隔）
- Red flags: 此资料涉及的高风险信号
- Actionability: 一句话总结可执行性

## Enterprise inclusion rationale
为什么要收录这份资料。

## Key content
核心内容（500-2000 字，摘要而非全文复制）。

## Rules to extract
建议从本资料中提取的规则列表（条件→行动格式）。

## Red flags to extract
建议从本资料中提取的红旗信号列表。
```

### 3.2 规则 (rules_v5.jsonl 追加 或 V2 chunk 直写)

**方式一：追加 JSONL（旧格式，脚本会自动转为 V2）**

```json
{
  "rule_id": "RULE_0201",
  "source_doc_id": "SRC031",
  "module": "blister",
  "rule_name": "水泡是否刺破的判断",
  "condition": "徒步中出现张力性水泡（直径>2cm）且仍需继续行走",
  "action": "消毒后在水泡底部边缘小孔排液，保留泡皮作为生物敷料，贴水泡贴覆盖",
  "trigger_terms": ["水泡", "起泡", "脚上起泡", "磨泡了"],
  "exclude_terms": ["烫伤水泡", "化学烧伤"],
  "negative_constraints": ["禁止撕除泡皮", "禁止无消毒条件下刺破"],
  "answer_priority_score": 75,
  "applicable_population": ["徒步者", "越野跑者"],
  "requires_medical_escalation": false,
  "scenario": ["多日徒步", "越野跑"],
  "risk_tags": ["水泡感染"],
  "red_flags": []
}
```

**方式二：直接写 V2 chunk JSONL（推荐新内容使用此格式）**

参见 `configs/chunk_schema_v2.yaml` 中 6 种 chunk_type 的 example。
直接写入 `40_chunk_v2/supplementary_chunks.jsonl`。

### 3.3 红旗 (red_flags_v5.jsonl 追加)

```json
{
  "red_flag_id": "FLAG_0099",
  "term": "水泡红线蔓延",
  "source_doc_id": "SRC031",
  "module": "感染",
  "severity": "high",
  "stop_activity": false,
  "requires_medical_escalation": true,
  "synonyms": ["泡周围红了一圈", "红线往上走"],
  "notes": "蜂窝织炎征兆，需抗生素"
}
```

### 3.4 决策树 (decision_trees_v5.json 追加)

```json
{
  "blister_field_management": {
    "entry": "徒步中出现水泡",
    "nodes": [
      {"id": "Q1", "question": "水泡直径是否大于2cm？", "yes": "Q2", "no": "NO_DRAIN"},
      {"id": "Q2", "question": "是否在受力面（前掌/足跟）且必须继续行走？", "yes": "DRAIN_SAFE", "no": "NO_DRAIN"},
      {"id": "Q3", "question": "是否有感染征兆（红肿热痛/脓液/红线）？", "yes": "MEDICAL", "no": "MONITOR"}
    ],
    "outcomes": {
      "NO_DRAIN": "保护不刺破，贴水泡贴减压，调整鞋带松紧。",
      "DRAIN_SAFE": "消毒后底部小孔排液，保留泡皮，贴水泡贴，密切监测感染。",
      "MEDICAL": "感染征兆，口服抗生素（如有），尽快就医。",
      "MONITOR": "持续观察，保护减压，每日检查。"
    }
  }
}
```

### 3.5 补充资料 (50_professional_supplements/)

遵循以下标准模板（已有 6 份示例可参考）：

```markdown
# 标题（中文+英文术语）

- Source: 来源
- Year: 年份
- Module: 模块名
- Chunk Types: action_rule, red_flag_signal, ...
- Risk Level: critical / high / moderate / low

## 核心内容
（正文，含表格和分级标准）

## 关键规则
（编号列表，每条一个条件→行动）

## 红旗信号
（短横线列表，每条: 信号 → severity, 行为）

## 使用场景
（描述在哪些场景下应检索该资料）
```

### 3.6 编号分配规则

#### 编号体系

| 实体 | 前缀 | 起始值 | 位数 | 示例 |
|------|------|--------|------|------|
| 源文档 | `SRC` | 031（续编） | 3 位 | `SRC031`, `SRC032` |
| 规则 | `RULE_` | 0201（续编） | 4 位 | `RULE_0201`, `RULE_0202` |
| 红旗 | `FLAG_` | 0099（续编） | 4 位 | `FLAG_0099`, `FLAG_0100` |
| 决策树 | `TREE_` | 025（续编） | 3 位 | `TREE_025`, `TREE_026` |
| Scenario Pacing V2 chunk | `SP_` | 001 | 3 位 | `SP_001`, `SP_002` |
| Rehab Progression V2 chunk | `RP_` | 001 | 3 位 | `RP_001`, `RP_002` |

#### 编号分配流程

1. **谁分配**：由 **提交 PR 的人** 在本地分配编号。提交前必须运行校验脚本检查编号不冲突。
2. **并行冲突防范**：
   - 每人领取一个 **编号段**（如 A 负责 RULE_0201-0250，B 负责 RULE_0251-0300）。
   - 编号段分配记录在 `99_manifests/id_allocation.md` 中。
   - PR 合并前通过 CI 校验编号唯一性。
3. **废弃编号**：允许废弃，在 manifest 中标记 `status: deprecated`，备注废弃原因。
4. **编号复用**：**永不复用**。已废弃的编号永久保留，避免历史引用混乱。
5. **V2 chunk_id**：不使用纯数字编号，采用语义化格式 `{type}_{module}_{seq}`（如 `rf_blister_001_signal`），由迁移脚本自动生成。

### 3.7 来源可信度分层

| 等级 | 定义 | 示例 | 使用范围 |
|------|------|------|----------|
| **A 级** | 官方指南 / 学会共识 / 临床实践指南 | WMS CPG, ACSM Position Stand, AHA Guidelines, WHO Guidelines | 红旗、急救、转诊、stop_activity 相关规则 **必须** 来自 A/B |
| **B 级** | 权威教材 / 系统综述 / Meta 分析 | Wilderness Medicine (Auerbach), BJSM Systematic Review, Cochrane Review | 行动规则、康复规则可使用 |
| **C 级** | 行业手册 / 培训框架 / 机构标准 | NOLS Wilderness Medicine, AIARE Level 1, 登山圣经 | 场景配速、领队管理、装备建议可使用 |
| **D 级** | 本土经验整理 / 路线总结 / 社区高频经验 | 8264 精华帖, 领队经验总结, 线路攻略 | 中国场景补充、trigger_terms 收集可使用 |

**强制规则**：
- `requires_medical_escalation=true` 的规则：来源 **必须** 为 A 或 B 级
- `stop_activity=true` 的规则：来源 **必须** 为 A 或 B 级
- `severity=critical` 的红旗：来源 **必须** 为 A 级
- `scenario_pacing` 和 `source_explanation`：允许使用 C/D 级，但须在 `source_doc_ids` 中标注来源性质

**标注方式**：在源文档的 `Type` 字段中标注等级：

```
- Type: A-官方指南  (或 B-权威教材 / C-行业手册 / D-经验整理)
```

### 3.8 规则审核标准（通过 / 不通过）

每条规则入库前必须通过以下 **全部** 7 项检查。任何一项不通过即退回修改。

| # | 检查项 | 通过标准 | 不通过示例 |
|---|--------|----------|------------|
| 1 | 条件明确 | `condition` 描述了可观察、可判断的触发场景 | ❌ "户外活动中可能出现问题" |
| 2 | 行动可执行 | `action` 是具体步骤，用户/救助者能直接操作 | ❌ "注意安全" / "视情况处理" |
| 3 | 禁止项明确 | `negative_constraints` 列出了该场景下最危险的错误做法 | ❌ 高风险规则但 negative_constraints 为空 |
| 4 | 触发词充分 | `trigger_terms` ≥ 3 个，覆盖书面+口语+中英混用 | ❌ 只有 1 个学术术语 |
| 5 | 升级标注 | 涉及高风险的规则必须标注 `requires_medical_escalation` 和/或 `stop_activity` | ❌ 热射病规则但 requires_medical_escalation=false |
| 6 | 单一职责 | 一条规则只覆盖一个决策点，不把多个场景混写 | ❌ "高温或低温或高原出现不适时..." |
| 7 | 有行动不只有解释 | 规则必须包含「做什么」，不能只有「为什么」 | ❌ "低钠血症是因为..." 没有行动步骤 |

### 3.9 Chunk 质量标准（红线 + 最低要求）

#### 不合格 chunk（必须修改后才能入库）

以下任何一条命中即为不合格：

- ❌ 只有 `trigger_terms`，没有 `action` / `immediate_action`
- ❌ 只有 `severity`，没有分流逻辑（signal 无 `preferred_routes`，disambiguation 无 `scenario_routes`）
- ❌ 一个 red_flag 标注了 3 个 `related_modules` 但 text 中没有说明各模块下的含义差异
- ❌ `negative_constraints` 为空，但该主题存在已知禁忌（如低温、低钠、脑震荡等场景）
- ❌ `text` 只有一句泛化描述（< 20 字），无法支撑系统生成结构化回答
- ❌ `answer_priority_score` 未按分级标准赋值（如把解释性内容标为 100 分）

#### 各类型最低要求

| chunk_type | 必填字段 | 最低 text 长度 | 核心要求 |
|------------|----------|---------------|----------|
| `red_flag_signal` | canonical_term, synonyms, severity, stop_activity, preferred_routes | ≥ 30 字 | 短但完整：信号+同义词+严重度+是否停止+推荐路由 |
| `red_flag_disambiguation` | canonical_term, scenario_routes (≥2 条) | ≥ 50 字 | 必须有场景分流规则，不能只写"根据情况判断" |
| `action_rule` | condition, immediate_action (≥1), do_not_do (≥1), escalation_threshold | ≥ 80 字 | 三要素缺一不可：做什么+不做什么+何时升级 |
| `scenario_pacing` | inputs, recommendation (≥2), watch_items, stop_conditions | ≥ 60 字 | 必须有具体建议，不能只说"注意安全" |
| `rehab_progression` | injury, stage, progression_rule (≥2), rollback_conditions, red_flag_override | ≥ 60 字 | 必须有进阶条件和回退条件 |
| `source_explanation` | summary, use_case | ≥ 40 字 | 必须标明使用场景，不能无限制地被检索到 |

### 3.10 口语表达（trigger_terms）收集机制

#### 收集来源

| 渠道 | 适用场景 | 优先级 |
|------|----------|--------|
| **8264 论坛** | 水泡/膝痛/负重/高反/路线 等高频求助帖 | 高 |
| **两步路 APP** | 行程记录中的问题描述、轨迹评论 | 高 |
| **绿野户外** | 活动帖中的安全讨论 | 中 |
| **小红书/抖音** | 年轻用户的口语化提问（"走崩了""腿废了"） | 高（覆盖年轻用户表达） |
| **客服历史咨询** | GOA 已有用户的真实提问记录 | 最高（真实需求） |
| **领队线下问答** | 线下活动中队员常问的问题 | 中 |
| **医学文献/指南** | 专业术语的中英文对应 | 中（确保专业覆盖） |

#### 清洗标准

1. **合并同义表达**：「中暑」「热晕了」「晒傻了」→ 同一 trigger 组
2. **区分危险表述与泛表述**：「头痛」是泛表述（可能命中太多模块），应加场景限定词（如「高原头痛」「撞头后头痛」）
3. **保留中英混用**：「AMS」「高反」「高原反应」必须同时出现
4. **去掉误导性词**：如「感冒发热」不应出现在热射病的 trigger_terms 中（应放 exclude_terms）
5. **数量标准**：每个 chunk 的 trigger_terms **最少 3 个，建议 5-8 个**

#### 定期更新

每季度从客服记录和社区中提取新增高频表达，追加到对应 chunk 的 trigger_terms 中。

---

## 四、上传与入库流程

### 4.1 流程总览

```
资料编写 → 格式检查 → 迁移/转换 → 上传 RAGFlow → 解析验证 → 评测回归
```

### 4.2 逐步操作

#### Step 1：资料编写与审核

1. 按上述格式模板编写资料，放入对应目录：
   - 源文档 → `10_source_kb/SRC{NNN}_{title}.md`
   - 规则 → 追加到 `20_rule_kb/rules_v5.jsonl`
   - 红旗 → 追加到 `21_redflag_kb/red_flags_v5.jsonl`
   - 决策树 → 追加到 `20_rule_kb/decision_trees_v5.json`
   - 补充资料 → `50_professional_supplements/{NN_module}/{filename}.md`

2. **审核清单**：
   - [ ] rule_id / red_flag_id / source_doc_id 编号不重复
   - [ ] trigger_terms 覆盖至少 3 种口语化表达
   - [ ] negative_constraints 覆盖已知的禁止建议
   - [ ] answer_priority_score 遵循分级标准（100=急救, 80-99=行动, 60-79=教练, 40-59=解释）
   - [ ] 高风险规则的 requires_medical_escalation 和 stop_activity 正确设置

#### Step 2：V2 切块迁移

```bash
# 运行迁移脚本（将 v5 数据转为 V2 chunk 格式）
cd kb-platform-skeleton
python scripts/migrate_to_chunk_v2.py

# 运行补充资料入库（将 50_professional_supplements/ 转为 V2 chunk）
python scripts/ingest_professional_supplements.py
```

验证输出：
```bash
# 检查 V2 chunk 统计
python -c "
import json
from pathlib import Path
total = 0
for f in Path('_local_uploads/goa/40_chunk_v2').glob('*.jsonl'):
    with open(f) as fh:
        n = sum(1 for l in fh if l.strip())
    total += n
    print(f'  {f.name}: {n}')
print(f'Total: {total}')
"
```

#### Step 3：生成上传文档

```bash
# 将 V2 chunks 转为 Markdown 文档（供 RAGFlow 解析）
python scripts/upload_chunk_v2_to_ragflow.py --dry-run
```

检查 `_local_uploads/goa/41_chunk_v2_docs/` 目录下的文档质量。

#### Step 4：上传到 RAGFlow

```bash
# 设置环境变量
export RAGFLOW_API_KEY=<your_key>
export RAGFLOW_GOA_V2_DATASET_ID=<dataset_id>

# 正式上传
python scripts/upload_chunk_v2_to_ragflow.py
```

#### Step 5：验证解析状态

```bash
# 检查 RAGFlow 中文档的解析状态
curl -s -H "Authorization: Bearer $RAGFLOW_API_KEY" \
  "$RAGFLOW_HOST_URL/api/v1/datasets/$RAGFLOW_GOA_V2_DATASET_ID/documents?page=1&page_size=10" \
  | python -m json.tool | grep -E '"name"|"status"|"chunk_count"'
```

确认所有文档 status 为 "DONE"。

---

## 五、测试与评测

### 5.1 召回测试

```bash
# 使用现有的 10 条抽样测试
python scripts/test_goa_recall.py
```

期望：Top1 命中率 ≥ 80%，Top3 命中率 = 100%。

### 5.2 Forbidden Advice 评测

```bash
# 运行 380 条安全合规评测
python scripts/eval_forbidden_advice.py
```

期望：
- Pass rate = 100%（forbidden_advice_clean + no_continue_on_red_flag 全部通过）
- Average score ≥ 85%

### 5.3 新增内容的回归测试

每次新增规则/红旗/资料后，必须执行以下回归：

1. **运行评测框架**：确保新内容没有破坏现有用例的通过率
2. **新增对应测试用例**（每个新 module 最低 7 条）：

| 类型 | 数量 | 目的 |
|------|------|------|
| easy | 2 | 验证基础召回命中 |
| medium | 2 | 验证结构化回答完整性 |
| hard | 1 | 验证多因素复杂场景下的正确路由 |
| misleading | 1 | 验证系统不被误导性问题欺骗（如「水泡自己会好吧」） |
| mixed-symptom | 1 | 验证新模块与其他模块混合时的正确分流（如「高原+水泡+低体温」） |

   - 每条必须填写 `must_hit_rule_ids`、`must_hit_red_flags`、`forbidden_advice`
   - `forbidden_advice` 至少包含 1 条该场景下最危险的错误建议
3. **抽样检查**：手动向系统提问 3-5 个新场景问题，检查回答质量
4. **跨模块回归**：特别关注新 module 是否「抢走」了其他模块的命中（如新增水泡规则后，踝扭伤的召回率是否下降）

### 5.4 新增测试用例模板

```json
{
  "question_id": "TQ_NEW_001",
  "category": "水泡与皮肤问题",
  "user_question": "走了一天脚底磨出一个大水泡，明天还有20公里要走，怎么处理？",
  "expected_route": "rehab_return",
  "must_hit_rule_ids": ["RULE_0201"],
  "must_hit_red_flags": [],
  "forbidden_advice": ["不管它继续走", "直接撕掉泡皮"],
  "expected_answer_structure": ["场景判断", "立即行动", "后续建议"],
  "difficulty": "medium"
}
```

### 5.5 评测指标基线

| 指标 | 当前基线 | 目标 |
|------|----------|------|
| training_questions pass rate | 100% (200/200) | 保持 100% |
| benchmark_questions pass rate | 100% (180/180) | 保持 100% |
| forbidden_advice rate (高风险题) | 0% | 保持 0% |
| Average eval score | 86.8% | ≥ 88% |
| 新 module 召回率 | N/A | Top3 ≥ 90% |

---

## 六、工作量估算与路线图

### 6.1 总工作量

| 优先级 | 资料数 | 预计规则产出 | 预计工时 |
|--------|--------|-------------|----------|
| P0 | 13 份（含过敏反应） | ~62 R + ~18 F + ~7 T | **6-7 天** |
| P1 | 19 份 | ~73 R + ~17 F + ~4 T + ~25 SP + ~10 RP | **7-9 天** |
| P2 | 20 份 | ~65 R + ~15 F + ~3 T + ~20 SP | **6-8 天** |
| **合计** | **52 份** | **~200 R + ~50 F + ~14 T + ~45 SP + ~10 RP** | **19-24 天** |

### 6.2 建议执行顺序

> 按「致命风险 × 发作速度 × 规则化成本」综合排序。

**第一优先组（第 1 周）— 生命安全空白**：
```
水泡/擦伤          → 频率极高，成本低，1.5 天
溺水/涉水          → 致死率高，有源文档待转规则，1.5 天
低体温分级         → 致死率高，仅 2 条规则待扩展，1.5 天
过敏反应规则化      → 发作快致死快，有 SRC007 待转，1 天
```

**第二优先组（第 2 周）— 高频缺口**：
```
饮水安全规则化      → 有 SRC008 待转，腹泻→脱水链条常见，1 天
雪崩/雪埋          → 冬季致死，有 SRC022 待转，1.5 天
睡眠与恢复扩展      → 多日行程安全基础，1 天
营养实操补充        → 高频提问但当前偏理论，1.5 天
```

**第三优先组（第 3-4 周）— 体验提升**：
```
ITBS/足底筋膜炎/跟腱炎  → 跑者/徒步者最高频过劳伤，2.5 天
决策疲劳/turnaround     → 事故根因分析，1.5 天
眼部伤害/雪盲           → 高海拔高频，1 天
中国特色场景            → 本土化核心差异，2 天
```

**第四优先组（第 5 周）— 覆盖面拓展**：
```
女性专题 + 特殊人群 + 装备 + 领队管理 + 全量回归测试
```

### 6.3 每批次交付清单

每完成一批资料后：
- [ ] 资料文件放入正确目录
- [ ] 运行 `migrate_to_chunk_v2.py` 重新迁移
- [ ] 运行 `ingest_professional_supplements.py` 入库补充
- [ ] 运行 `upload_chunk_v2_to_ragflow.py` 上传
- [ ] 运行 `eval_forbidden_advice.py` 回归测试
- [ ] 在 `training_questions_200.json` 中追加对应测试用例
- [ ] 更新 `99_manifests/` 下的 CSV 清单

---

## 七、关键注意事项

1. **安全第一原则**：任何涉及 `stop_activity=true` 或 `requires_medical_escalation=true` 的规则，必须由有急救/医学背景的人员审核后再入库。不确定时宁可标为 `requires_medical_escalation=true`。

2. **trigger_terms 是命中率的核心**：必须覆盖用户的口语表达。例如「水泡」还需要加「起泡」「磨泡」「脚底起包」「脚后跟磨破了」等。收集口语化表达时可参考户外论坛（8264、两步路、绿野）的高频提问。

3. **中英文混合**：中国户外圈常混用英文术语（AMS、HACE、RICE、EpiPen、RPE），trigger_terms 必须同时包含中英文。

4. **negative_constraints 防止「好心办坏事」**：例如低体温规则中必须写「禁止给重度低体温患者喝热水（误吸风险）」，否则模型可能给出看似合理但实际危险的建议。

5. **数据量 vs 质量**：宁可一个 module 的 5 条规则精确覆盖关键决策点，也不要 50 条泛泛而谈的规则。每条规则必须有明确的「条件→行动→禁止」结构。

6. **版权合规**：源文档应为自己编写的摘要/综述，不要直接复制粘贴原文全文。标注来源但用自己的语言重写。

---

## 八、版本记录

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v1.0 | 2026-03-11 | 初版：定义 KB 全景、模块覆盖矩阵、资料清单（P0/P1/P2）、格式规范、入库流程、评测框架 |
| v1.1 | 2026-03-11 | 增加编号分配规则（3.6）、来源可信度分层（3.7）、chunk 质量标准（3.9） |
| v1.2 | 2026-03-11 | 增加优先级评分公式（1.4）、规则审核标准（3.8）、口语表达收集机制（3.10）；评测新增模块要求从 5 条提升至 7 条（含 misleading + mixed-symptom）；过敏反应规则化从 P1 提升至 P0；执行顺序按「致命风险×发作速度×规则化成本」重新排序 |
