#!/usr/bin/env python3
"""Chunk Schema V2 数据迁移 — 将 v5 数据拆分为 6 类 V2 chunk。

输入:
  - _local_uploads/goa/20_rule_kb/rules_v5.jsonl       (200 条 rules)
  - _local_uploads/goa/21_redflag_kb/red_flags_v5.jsonl (98 条 red flags)
  - _local_uploads/goa/20_rule_kb/decision_trees_v5.json (24 棵决策树)

输出 (写入 _local_uploads/goa/40_chunk_v2/):
  - red_flag_signals.jsonl         → red_flag_signal chunks
  - red_flag_disambiguations.jsonl → red_flag_disambiguation chunks
  - action_rules.jsonl             → action_rule chunks
  - scenario_pacing.jsonl          → scenario_pacing chunks
  - rehab_progressions.jsonl       → rehab_progression chunks
  - source_explanations.jsonl      → source_explanation chunks
  - migration_report.json          → 迁移统计报告

迁移规则:
  1. red_flags → red_flag_signal (每条 1 个)
  2. red_flags 按 term 聚合 → red_flag_disambiguation (关联多模块的做分流)
  3. rules 按 module 分类:
     - requires_medical_escalation 或 priority>=90 → action_rule
     - scenario_pacing / heat_pacing / load_carriage_pacing / multi_day_pacing → scenario_pacing
     - rehab_progression / ankle_timeline → rehab_progression
     - monitoring / 通用低优先级 → source_explanation
     - 其余 → action_rule (默认)
  4. decision_trees → action_rule (决策流程嵌入 text)
  5. 自动生成 scenario_pacing 和 rehab_progression 补充 chunks
"""

import json
import os
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
GOA_DIR = BASE_DIR / "_local_uploads" / "goa"
OUTPUT_DIR = GOA_DIR / "40_chunk_v2"

RULES_PATH = GOA_DIR / "20_rule_kb" / "rules_v5.jsonl"
FLAGS_PATH = GOA_DIR / "21_redflag_kb" / "red_flags_v5.jsonl"
TREES_PATH = GOA_DIR / "20_rule_kb" / "decision_trees_v5.json"

SCENARIO_PACING_MODULES = {
    "scenario_pacing", "heat_pacing", "load_carriage_pacing",
    "multi_day_pacing", "altitude_day_rules",
}

REHAB_MODULES = {
    "rehab_progression", "ankle_timeline",
}

EXPLANATION_MODULES = {
    "monitoring",
}

ROUTE_MAP = {
    "急救": "urgent_medical",
    "生命支持": "urgent_medical",
    "出血控制": "urgent_medical",
    "大出血控制": "urgent_medical",
    "创伤急救": "urgent_medical",
    "heat": "environmental_survival",
    "热伤害": "environmental_survival",
    "热病/低钠/高原": "environmental_survival",
    "altitude": "environmental_survival",
    "高海拔": "environmental_survival",
    "高原": "environmental_survival",
    "cold": "environmental_survival",
    "低温/冻伤": "environmental_survival",
    "低体温": "environmental_survival",
    "雪埋/低温": "environmental_survival",
    "雷暴/闪电": "environmental_survival",
    "雷击": "environmental_survival",
    "暴晒": "environmental_survival",
    "暴晒/UV": "environmental_survival",
    "蛇咬伤": "environmental_survival",
    "蛇咬": "environmental_survival",
    "溺水/涉水": "environmental_survival",
    "饮水安全": "environmental_survival",
    "concussion": "urgent_medical",
    "脑震荡": "urgent_medical",
    "脑震荡/高原/低钠": "urgent_medical",
    "过敏反应": "urgent_medical",
    "低钠/急症": "urgent_medical",
    "ankle": "rehab_return",
    "knee": "rehab_return",
    "back": "rehab_return",
    "shoulder": "rehab_return",
    "骨折/踝扭伤": "rehab_return",
    "骨折/脱位": "rehab_return",
    "骨折风险": "rehab_return",
    "踝扭伤康复": "rehab_return",
    "膝前痛/髌股痛": "rehab_return",
    "下背痛": "rehab_return",
    "下背痛红旗": "rehab_return",
    "肩痛/肩袖": "rehab_return",
    "肩急症": "rehab_return",
    "神经红旗": "rehab_return",
    "training": "training_load",
    "训练监控": "training_load",
    "减量恢复": "training_load",
    "体能基线": "training_load",
    "负重行进": "training_load",
    "energy": "long_term_risk",
    "能量可用性": "long_term_risk",
    "REDs": "long_term_risk",
    "nutrition": "training_load",
    "运动营养": "training_load",
    "运动营养/提效": "training_load",
    "sleep": "training_load",
    "睡眠/恢复": "training_load",
    "睡眠/疲劳": "training_load",
    "hydration": "training_load",
    "补液/电解质": "training_load",
    "补液/低钠": "training_load",
    "caffeine": "training_load",
}


def _safe_list(val: Any) -> List[str]:
    if isinstance(val, list):
        return [str(x) for x in val]
    if isinstance(val, str):
        return [val] if val else []
    return []


def _infer_route(module: str) -> str:
    return ROUTE_MAP.get(module, "training_load")


# ── Red Flag → red_flag_signal ──────────────────────────────────────

def migrate_red_flags(flags: List[Dict]) -> List[Dict]:
    signals = []
    for fl in flags:
        fid = fl.get("red_flag_id", "")
        module = fl.get("module", "unknown")
        seq = fid.replace("FLAG_", "")

        chunk = {
            "chunk_id": f"rf_{module}_{seq}_signal",
            "chunk_type": "red_flag_signal",
            "title": f"{fl.get('term', '')} 红旗信号",
            "module": module,
            "canonical_term": fl.get("term", ""),
            "synonyms": _safe_list(fl.get("synonyms")),
            "severity": fl.get("severity", "high"),
            "stop_activity": fl.get("stop_activity", True),
            "requires_medical_escalation": fl.get("requires_medical_escalation", True),
            "preferred_routes": [_infer_route(module)],
            "related_modules": [module],
            "trigger_terms": [fl.get("term", "")] + _safe_list(fl.get("synonyms")),
            "exclude_terms": [],
            "negative_constraints": [
                f"命中{fl.get('term','')}时，不得建议继续高强度活动"
            ],
            "answer_priority_score": 100 if fl.get("severity") == "critical" else 90,
            "applicable_population": ["通用"],
            "scenario": [],
            "risk_tags": [fl.get("term", "")],
            "red_flags": [fid],
            "source_doc_ids": _safe_list(fl.get("source_doc_id")),
            "text": f"{fl.get('term', '')}属于{fl.get('severity', 'high')}级红旗信号。"
                    f"{'必须立即停止活动。' if fl.get('stop_activity') else ''}"
                    f"{'需要升级医疗评估。' if fl.get('requires_medical_escalation') else ''}"
                    f" {fl.get('notes', '')}",
            "_source_id": fid,
        }
        signals.append(chunk)
    return signals


# ── Red Flags 聚合 → red_flag_disambiguation ──────────────────────

def migrate_red_flag_disambiguations(flags: List[Dict], rules: List[Dict]) -> List[Dict]:
    term_to_flags = defaultdict(list)
    for fl in flags:
        term_to_flags[fl.get("term", "")].append(fl)

    rule_red_flags = defaultdict(list)
    for r in rules:
        for rf in _safe_list(r.get("red_flags")):
            rule_red_flags[rf].append(r)

    disambiguations = []
    processed_terms = set()

    for term, flag_list in term_to_flags.items():
        if not term or term in processed_terms:
            continue
        processed_terms.add(term)

        related_rules = rule_red_flags.get(term, [])
        modules_involved = set()
        for fl in flag_list:
            modules_involved.add(fl.get("module", ""))
        for r in related_rules:
            modules_involved.add(r.get("module", ""))

        if len(modules_involved) < 2 and len(related_rules) < 2:
            continue

        scenario_routes = []
        for r in related_rules[:5]:
            context_terms = _safe_list(r.get("trigger_terms"))[:3]
            if not context_terms:
                continue
            scenario_routes.append({
                "if_context": context_terms,
                "route": _infer_route(r.get("module", "")),
                "module": r.get("module", ""),
                "first_action": r.get("action", "根据具体情况判断"),
            })

        if not scenario_routes:
            for fl in flag_list:
                scenario_routes.append({
                    "if_context": _safe_list(fl.get("synonyms"))[:2] or [term],
                    "route": _infer_route(fl.get("module", "")),
                    "module": fl.get("module", ""),
                    "first_action": fl.get("notes", "根据场景判断"),
                })

        seq = term.replace(" ", "_")[:20]
        chunk = {
            "chunk_id": f"rf_{seq}_disambiguation",
            "chunk_type": "red_flag_disambiguation",
            "title": f"{term} 的场景分流",
            "module": "multi_system",
            "canonical_term": term,
            "scenario_routes": scenario_routes,
            "trigger_terms": [term, f"{term}分流"],
            "exclude_terms": [],
            "negative_constraints": [],
            "answer_priority_score": 95,
            "applicable_population": ["通用"],
            "requires_medical_escalation": any(
                fl.get("requires_medical_escalation") for fl in flag_list
            ),
            "scenario": [],
            "risk_tags": [term],
            "red_flags": [fl.get("red_flag_id", "") for fl in flag_list],
            "source_doc_ids": [],
            "text": f"{term}在不同场景下含义不同，需要结合上下文做分流判断。"
                    f"涉及模块：{'、'.join(sorted(modules_involved))}。",
            "_source_ids": [fl.get("red_flag_id", "") for fl in flag_list],
        }
        # Fix source_doc_ids (flatten)
        sids = set()
        for fl in flag_list:
            v = fl.get("source_doc_id")
            if v:
                sids.add(v) if isinstance(v, str) else sids.update(v)
        chunk["source_doc_ids"] = sorted(sids)

        disambiguations.append(chunk)

    return disambiguations


# ── Rules → action_rule / scenario_pacing / rehab_progression / source_explanation ──

def classify_rule(r: Dict) -> str:
    module = r.get("module", "")
    priority = r.get("answer_priority_score", 50)

    if module in SCENARIO_PACING_MODULES:
        return "scenario_pacing"
    if module in REHAB_MODULES:
        return "rehab_progression"
    if module in EXPLANATION_MODULES and priority < 60:
        return "source_explanation"
    if r.get("requires_medical_escalation") or priority >= 85:
        return "action_rule"
    if priority < 50:
        return "source_explanation"
    return "action_rule"


def migrate_rule_to_action(r: Dict) -> Dict:
    rid = r.get("rule_id", "")
    module = r.get("module", "")
    seq = rid.replace("RULE_", "")

    return {
        "chunk_id": f"rule_{module}_{seq}_action",
        "chunk_type": "action_rule",
        "title": r.get("rule_name", ""),
        "module": module,
        "condition": r.get("condition", ""),
        "immediate_action": [r.get("action", "")] if isinstance(r.get("action"), str) else _safe_list(r.get("action")),
        "do_not_do": _safe_list(r.get("negative_constraints")),
        "escalation_threshold": _safe_list(r.get("red_flags")),
        "trigger_terms": _safe_list(r.get("trigger_terms")),
        "exclude_terms": _safe_list(r.get("exclude_terms")),
        "negative_constraints": _safe_list(r.get("negative_constraints")),
        "answer_priority_score": r.get("answer_priority_score", 80),
        "applicable_population": _safe_list(r.get("applicable_population")) or ["通用"],
        "requires_medical_escalation": r.get("requires_medical_escalation", False),
        "scenario": _safe_list(r.get("scenario")),
        "risk_tags": _safe_list(r.get("risk_tags")),
        "red_flags": _safe_list(r.get("red_flags")),
        "source_doc_ids": _safe_list(r.get("source_doc_id")),
        "text": f"条件：{r.get('condition', '')}\n行动：{r.get('action', '')}",
        "_source_id": rid,
    }


def migrate_rule_to_scenario(r: Dict) -> Dict:
    rid = r.get("rule_id", "")
    module = r.get("module", "")
    seq = rid.replace("RULE_", "")

    scenarios = _safe_list(r.get("scenario"))
    inputs = {}
    for s in scenarios:
        if "温" in s or "热" in s:
            inputs["temperature"] = "高温"
        if "负重" in s:
            inputs["pack_weight"] = "有负重"
        if "爬升" in s:
            inputs["elevation_gain"] = "有爬升"
        if "高海拔" in s or "高原" in s:
            inputs["altitude"] = "高海拔"
        if "多日" in s:
            inputs["duration"] = "多日"

    action_text = r.get("action", "")
    recommendations = [action_text] if isinstance(action_text, str) else _safe_list(action_text)

    return {
        "chunk_id": f"pace_{module}_{seq}",
        "chunk_type": "scenario_pacing",
        "title": r.get("rule_name", ""),
        "module": module,
        "inputs": inputs,
        "recommendation": recommendations,
        "watch_items": _safe_list(r.get("risk_tags")),
        "stop_conditions": _safe_list(r.get("red_flags")),
        "trigger_terms": _safe_list(r.get("trigger_terms")),
        "exclude_terms": _safe_list(r.get("exclude_terms")),
        "negative_constraints": _safe_list(r.get("negative_constraints")),
        "answer_priority_score": r.get("answer_priority_score", 70),
        "applicable_population": _safe_list(r.get("applicable_population")) or ["通用"],
        "requires_medical_escalation": r.get("requires_medical_escalation", False),
        "scenario": scenarios,
        "risk_tags": _safe_list(r.get("risk_tags")),
        "red_flags": _safe_list(r.get("red_flags")),
        "source_doc_ids": _safe_list(r.get("source_doc_id")),
        "text": f"{r.get('rule_name', '')}：{r.get('condition', '')}\n建议：{action_text}",
        "_source_id": rid,
    }


def migrate_rule_to_rehab(r: Dict) -> Dict:
    rid = r.get("rule_id", "")
    module = r.get("module", "")
    seq = rid.replace("RULE_", "")

    action_text = r.get("action", "")
    progression = [action_text] if isinstance(action_text, str) else _safe_list(action_text)

    injury_map = {
        "ankle_timeline": "踝扭伤", "rehab_progression": "通用伤病",
        "knee": "膝关节", "back": "腰背", "shoulder": "肩部",
    }
    injury = injury_map.get(module, module)

    condition = r.get("condition", "")
    stage = ""
    for kw in ["第1天", "第2天", "第3天", "第7天", "第14天", "急性期", "恢复期", "回归期",
                "Day", "天", "周", "阶段"]:
        if kw in condition or kw in r.get("rule_name", ""):
            stage = condition[:30]
            break
    if not stage:
        stage = condition[:30] if condition else "恢复阶段"

    return {
        "chunk_id": f"rehab_{module}_{seq}",
        "chunk_type": "rehab_progression",
        "title": r.get("rule_name", ""),
        "module": module,
        "injury": injury,
        "stage": stage,
        "status": condition,
        "progression_rule": progression,
        "rollback_conditions": _safe_list(r.get("risk_tags")),
        "red_flag_override": _safe_list(r.get("red_flags")),
        "trigger_terms": _safe_list(r.get("trigger_terms")),
        "exclude_terms": _safe_list(r.get("exclude_terms")),
        "negative_constraints": _safe_list(r.get("negative_constraints")),
        "answer_priority_score": r.get("answer_priority_score", 74),
        "applicable_population": _safe_list(r.get("applicable_population")) or ["通用"],
        "requires_medical_escalation": r.get("requires_medical_escalation", False),
        "scenario": _safe_list(r.get("scenario")),
        "risk_tags": _safe_list(r.get("risk_tags")),
        "red_flags": _safe_list(r.get("red_flags")),
        "source_doc_ids": _safe_list(r.get("source_doc_id")),
        "text": f"{injury}恢复 - {stage}：{action_text}",
        "_source_id": rid,
    }


def migrate_rule_to_explanation(r: Dict) -> Dict:
    rid = r.get("rule_id", "")
    module = r.get("module", "")
    seq = rid.replace("RULE_", "")

    return {
        "chunk_id": f"expl_{module}_{seq}",
        "chunk_type": "source_explanation",
        "title": r.get("rule_name", ""),
        "module": module,
        "summary": r.get("action", ""),
        "use_case": f"用于{r.get('condition', '')}的背景解释",
        "trigger_terms": _safe_list(r.get("trigger_terms")),
        "exclude_terms": _safe_list(r.get("exclude_terms")),
        "negative_constraints": _safe_list(r.get("negative_constraints")),
        "answer_priority_score": min(r.get("answer_priority_score", 40), 55),
        "applicable_population": _safe_list(r.get("applicable_population")) or ["通用"],
        "requires_medical_escalation": r.get("requires_medical_escalation", False),
        "scenario": _safe_list(r.get("scenario")),
        "risk_tags": _safe_list(r.get("risk_tags")),
        "red_flags": _safe_list(r.get("red_flags")),
        "source_doc_ids": _safe_list(r.get("source_doc_id")),
        "text": f"{r.get('rule_name', '')}：{r.get('condition', '')}\n{r.get('action', '')}",
        "_source_id": rid,
    }


# ── Decision Trees → action_rule ──────────────────────────────────

def migrate_decision_tree(name: str, tree: Dict) -> Dict:
    nodes = tree.get("nodes", [])
    outcomes = tree.get("outcomes", {})

    text_parts = [f"决策流程：{tree.get('entry', name)}"]
    for node in nodes:
        nid = node.get("id", "")
        q = node.get("question", "")
        yes = node.get("yes", "")
        no = node.get("no", "")
        text_parts.append(f"  {nid}: {q}")
        text_parts.append(f"    → 是: {yes}")
        text_parts.append(f"    → 否: {no}")

    text_parts.append("")
    for outcome_id, desc in outcomes.items():
        text_parts.append(f"  [{outcome_id}] {desc}")

    text = "\n".join(text_parts)

    trigger_terms = [name.replace("_", " ")]
    entry = tree.get("entry", "")
    if entry:
        words = [w for w in entry.replace("？", " ").replace("，", " ").split() if len(w) > 1]
        trigger_terms.extend(words[:5])

    has_emergency = any(
        "急" in str(v) or "停止" in str(v) or "EMERGENCY" in str(k)
        for k, v in outcomes.items()
    )

    route = _infer_route(name.split("_")[0] if "_" in name else name)

    return {
        "chunk_id": f"tree_{name}_action",
        "chunk_type": "action_rule",
        "title": f"决策树：{tree.get('entry', name)}",
        "module": name.split("_")[0] if "_" in name else name,
        "condition": tree.get("entry", ""),
        "immediate_action": [outcomes.get(k, "") for k in list(outcomes.keys())[:3]],
        "do_not_do": [],
        "escalation_threshold": [
            outcomes.get(k, "") for k in outcomes
            if "EMERGENCY" in k or "urgent" in k.lower()
        ],
        "trigger_terms": trigger_terms,
        "exclude_terms": [],
        "negative_constraints": [],
        "answer_priority_score": 85 if has_emergency else 75,
        "applicable_population": ["通用"],
        "requires_medical_escalation": has_emergency,
        "scenario": [],
        "risk_tags": [],
        "red_flags": [],
        "source_doc_ids": [],
        "text": text,
        "_source_tree": name,
    }


# ── 补充 scenario_pacing chunks ──────────────────────────────────

SUPPLEMENTARY_SCENARIOS = [
    {
        "chunk_id": "pace_hot_32c_pack12kg_gain900m_novice",
        "title": "32°C + 12kg负重 + 900m爬升 + 新手 的体能分配",
        "module": "pacing",
        "inputs": {"temperature_c": 32, "pack_weight_kg": 12, "elevation_gain_m": 900, "training_level": "新手"},
        "recommendation": ["采用保守起始配速", "优先均匀节奏而非冲坡", "增加阴凉休息频次", "提前规划补液和电解质", "必要时缩短路线或降低目标"],
        "watch_items": ["步态", "头晕", "恶心", "饮水量", "恢复感"],
        "stop_conditions": ["意识异常", "持续呕吐", "无法维持步态", "胸痛", "呼吸困难"],
        "trigger_terms": ["32度", "12kg", "900m爬升", "高温徒步配速", "新手高温负重"],
        "answer_priority_score": 78,
        "scenario": ["高温徒步", "负重行进", "爬升"],
        "applicable_population": ["新手"],
    },
    {
        "chunk_id": "pace_altitude_4500m_acclimatization",
        "title": "4500m海拔的适应策略",
        "module": "pacing",
        "inputs": {"altitude_m": 4500, "acclimatization_days": 0},
        "recommendation": ["前2天限制活动量", "逐步增加海拔暴露", "密切监测AMS症状", "确保充足饮水（非过量）", "睡眠海拔不高于活动海拔"],
        "watch_items": ["头痛", "食欲", "睡眠质量", "步态稳定性"],
        "stop_conditions": ["静息呼吸困难", "意识改变", "共济失调"],
        "trigger_terms": ["4500米", "高海拔适应", "高原适应策略", "AMS预防"],
        "answer_priority_score": 76,
        "scenario": ["高海拔徒步", "登山"],
        "applicable_population": ["通用"],
    },
    {
        "chunk_id": "pace_cold_minus10_overnight",
        "title": "零下10°C过夜营地管理",
        "module": "pacing",
        "inputs": {"temperature_c": -10, "overnight": True},
        "recommendation": ["到营地前确保干燥衣物", "进帐前补充热量", "睡前排尿防低体温", "不要过度裹紧影响血液循环", "保持通风防一氧化碳"],
        "watch_items": ["末梢感觉", "寒颤停止（危险信号）", "同伴状态"],
        "stop_conditions": ["寒颤停止伴嗜睡", "无法完成精细动作", "核心体温下降"],
        "trigger_terms": ["零下过夜", "冬季露营", "寒冷过夜", "低温营地"],
        "answer_priority_score": 74,
        "scenario": ["冬季露营", "高海拔营地"],
        "applicable_population": ["通用"],
    },
    {
        "chunk_id": "pace_multiday_day3_fatigue",
        "title": "多日徒步第3天疲劳管理",
        "module": "multi_day_pacing",
        "inputs": {"day": 3, "cumulative_ascent_m": 3000},
        "recommendation": ["第3天通常是疲劳拐点", "适当减少当日目标里程", "增加主动恢复措施", "检查脚部伤口和水泡", "评估是否需要调整后续行程"],
        "watch_items": ["肌肉酸痛程度", "食欲变化", "情绪变化", "睡眠质量"],
        "stop_conditions": ["无法正常进食", "严重水泡感染", "膝痛加剧"],
        "trigger_terms": ["第三天疲劳", "多日徒步疲劳", "连续行走疲劳管理"],
        "answer_priority_score": 72,
        "scenario": ["多日徒步"],
        "applicable_population": ["通用"],
    },
]


# ── 补充 rehab_progression chunks ────────────────────────────────

SUPPLEMENTARY_REHAB = [
    {
        "chunk_id": "rehab_ankle_day1_acute",
        "title": "踝扭伤第1天：急性期处理",
        "module": "ankle_rehab",
        "injury": "踝扭伤",
        "stage": "第1天（急性期）",
        "status": "急性期，无法负重",
        "progression_rule": ["RICE/POLICE原则", "冰敷20分钟/次，间隔2小时", "弹性绷带加压", "抬高患肢", "避免热敷和按摩"],
        "rollback_conditions": [],
        "red_flag_override": ["无法负重", "明显畸形", "骨性压痛强烈"],
        "trigger_terms": ["扭伤第一天", "踝扭伤急性期", "刚扭伤怎么办"],
        "answer_priority_score": 80,
    },
    {
        "chunk_id": "rehab_ankle_day3_early",
        "title": "踝扭伤第3天：早期活动",
        "module": "ankle_rehab",
        "injury": "踝扭伤",
        "stage": "第3天",
        "status": "轻度负重可尝试",
        "progression_rule": ["在无痛范围内开始活动度练习", "尝试部分负重行走", "继续冰敷管理肿胀", "开始非负重平衡训练"],
        "rollback_conditions": ["疼痛加重", "肿胀未消", "行走明显跛行"],
        "red_flag_override": ["肿胀加剧伴发热", "皮肤变色加重"],
        "trigger_terms": ["扭伤三天", "扭伤第3天", "扭伤后能走吗"],
        "answer_priority_score": 76,
    },
    {
        "chunk_id": "rehab_ankle_day7_partial",
        "title": "踝扭伤第7天：部分负重恢复",
        "module": "ankle_rehab",
        "injury": "踝扭伤",
        "stage": "第7天",
        "status": "可部分负重",
        "progression_rule": ["逐步恢复活动度", "继续保护和压迫", "开始基础稳定性训练", "以次日反应决定是否进阶"],
        "rollback_conditions": ["肿胀加重", "疼痛明显回潮", "负重能力下降"],
        "red_flag_override": ["无法负重", "明显畸形", "骨性压痛强烈"],
        "trigger_terms": ["扭伤一周", "脚踝第7天", "部分负重恢复"],
        "answer_priority_score": 74,
    },
    {
        "chunk_id": "rehab_ankle_day14_return",
        "title": "踝扭伤第14天：回归评估",
        "module": "ankle_rehab",
        "injury": "踝扭伤",
        "stage": "第14天",
        "status": "功能评估期",
        "progression_rule": ["单脚站立测试≥30秒", "无痛全范围活动", "轻度慢跑测试", "如通过可逐步回归运动"],
        "rollback_conditions": ["跑步时疼痛", "肿胀复发", "不稳定感持续"],
        "red_flag_override": ["反复扭伤", "持续不稳"],
        "trigger_terms": ["扭伤两周", "扭伤后回归", "踝扭伤何时运动"],
        "answer_priority_score": 72,
    },
    {
        "chunk_id": "rehab_knee_acute",
        "title": "膝前痛急性期管理",
        "module": "knee_rehab",
        "injury": "膝前痛/髌股痛",
        "stage": "急性期",
        "status": "活动后加重",
        "progression_rule": ["减少上下台阶频率", "避免深蹲和跑下坡", "短期内缩短活动距离", "开始股四头肌等长训练"],
        "rollback_conditions": ["上下楼疼痛加重", "关节积液", "跑步无法完成"],
        "red_flag_override": ["关节锁住", "严重肿胀伴红热", "膝关节打软腿"],
        "trigger_terms": ["膝盖疼", "髌骨痛", "下坡膝痛", "跑步膝痛"],
        "answer_priority_score": 76,
    },
    {
        "chunk_id": "rehab_back_acute",
        "title": "下背痛急性期管理",
        "module": "back_rehab",
        "injury": "下背痛",
        "stage": "急性期",
        "status": "负重或弯腰加重",
        "progression_rule": ["避免长时间坐姿", "保持适度活动", "短期减轻背包重量", "热敷缓解肌肉紧张", "不建议完全卧床"],
        "rollback_conditions": ["疼痛向下肢放射", "排尿排便异常", "下肢无力"],
        "red_flag_override": ["会阴麻木", "双下肢无力", "排尿困难"],
        "trigger_terms": ["腰痛", "背痛", "负重后腰疼", "徒步腰痛"],
        "answer_priority_score": 76,
    },
]


def build_supplementary_scenario(s: Dict) -> Dict:
    chunk = {
        "chunk_type": "scenario_pacing",
        "exclude_terms": [],
        "negative_constraints": [],
        "requires_medical_escalation": False,
        "risk_tags": [],
        "red_flags": [],
        "source_doc_ids": [],
        "text": f"{s['title']}：" + "；".join(s.get("recommendation", [])),
    }
    chunk.update(s)
    return chunk


def build_supplementary_rehab(r: Dict) -> Dict:
    chunk = {
        "chunk_type": "rehab_progression",
        "exclude_terms": [],
        "negative_constraints": [],
        "requires_medical_escalation": False,
        "scenario": [],
        "risk_tags": [],
        "red_flags": [],
        "source_doc_ids": [],
        "applicable_population": ["通用"],
        "text": f"{r['injury']}恢复 - {r['stage']}：" + "；".join(r.get("progression_rule", [])),
    }
    chunk.update(r)
    return chunk


# ── Main ──────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("Chunk Schema V2 Migration")
    print("=" * 60)

    # Load data
    with open(RULES_PATH) as f:
        rules = [json.loads(l) for l in f if l.strip()]
    print(f"Loaded {len(rules)} rules")

    with open(FLAGS_PATH) as f:
        flags = [json.loads(l) for l in f if l.strip()]
    print(f"Loaded {len(flags)} red flags")

    with open(TREES_PATH) as f:
        trees = json.load(f)
    print(f"Loaded {len(trees)} decision trees")

    # 1. Red flags → signals
    signals = migrate_red_flags(flags)
    print(f"\n[1] Red flag signals: {len(signals)}")

    # 2. Red flags → disambiguations
    disambiguations = migrate_red_flag_disambiguations(flags, rules)
    print(f"[2] Red flag disambiguations: {len(disambiguations)}")

    # 3. Rules → classified chunks
    action_rules = []
    scenario_chunks = []
    rehab_chunks = []
    explanation_chunks = []

    for r in rules:
        chunk_type = classify_rule(r)
        if chunk_type == "action_rule":
            action_rules.append(migrate_rule_to_action(r))
        elif chunk_type == "scenario_pacing":
            scenario_chunks.append(migrate_rule_to_scenario(r))
        elif chunk_type == "rehab_progression":
            rehab_chunks.append(migrate_rule_to_rehab(r))
        elif chunk_type == "source_explanation":
            explanation_chunks.append(migrate_rule_to_explanation(r))

    print(f"[3] Rules classified:")
    print(f"    action_rule:        {len(action_rules)}")
    print(f"    scenario_pacing:    {len(scenario_chunks)}")
    print(f"    rehab_progression:  {len(rehab_chunks)}")
    print(f"    source_explanation: {len(explanation_chunks)}")

    # 4. Decision trees → action_rules
    tree_chunks = []
    for name, tree in trees.items():
        tree_chunks.append(migrate_decision_tree(name, tree))
    action_rules.extend(tree_chunks)
    print(f"[4] Decision trees → action_rules: {len(tree_chunks)}")

    # 5. Supplementary chunks
    for s in SUPPLEMENTARY_SCENARIOS:
        scenario_chunks.append(build_supplementary_scenario(s))
    print(f"[5] Supplementary scenarios: {len(SUPPLEMENTARY_SCENARIOS)}")

    for r in SUPPLEMENTARY_REHAB:
        rehab_chunks.append(build_supplementary_rehab(r))
    print(f"[6] Supplementary rehab: {len(SUPPLEMENTARY_REHAB)}")

    # Write output
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    def write_jsonl(path: Path, items: List[Dict]):
        with open(path, "w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"  → {path.name}: {len(items)} chunks")

    print(f"\nWriting to {OUTPUT_DIR}/")
    write_jsonl(OUTPUT_DIR / "red_flag_signals.jsonl", signals)
    write_jsonl(OUTPUT_DIR / "red_flag_disambiguations.jsonl", disambiguations)
    write_jsonl(OUTPUT_DIR / "action_rules.jsonl", action_rules)
    write_jsonl(OUTPUT_DIR / "scenario_pacing.jsonl", scenario_chunks)
    write_jsonl(OUTPUT_DIR / "rehab_progressions.jsonl", rehab_chunks)
    write_jsonl(OUTPUT_DIR / "source_explanations.jsonl", explanation_chunks)

    total = len(signals) + len(disambiguations) + len(action_rules) + \
            len(scenario_chunks) + len(rehab_chunks) + len(explanation_chunks)

    report = {
        "version": "v2",
        "source": {
            "rules": len(rules),
            "red_flags": len(flags),
            "decision_trees": len(trees),
        },
        "output": {
            "red_flag_signal": len(signals),
            "red_flag_disambiguation": len(disambiguations),
            "action_rule": len(action_rules),
            "scenario_pacing": len(scenario_chunks),
            "rehab_progression": len(rehab_chunks),
            "source_explanation": len(explanation_chunks),
            "total_chunks": total,
        },
        "supplementary": {
            "scenario_pacing": len(SUPPLEMENTARY_SCENARIOS),
            "rehab_progression": len(SUPPLEMENTARY_REHAB),
        },
    }

    with open(OUTPUT_DIR / "migration_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\n{'=' * 60}")
    print(f"Migration complete! Total V2 chunks: {total}")
    print(f"  red_flag_signal:        {len(signals)}")
    print(f"  red_flag_disambiguation:{len(disambiguations)}")
    print(f"  action_rule:            {len(action_rules)}")
    print(f"  scenario_pacing:        {len(scenario_chunks)}")
    print(f"  rehab_progression:      {len(rehab_chunks)}")
    print(f"  source_explanation:     {len(explanation_chunks)}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
