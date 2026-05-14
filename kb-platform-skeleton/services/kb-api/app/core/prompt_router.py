from __future__ import annotations

"""Prompt engineering & multi-factor router.

Provides:
- Multi-factor routing: user profile + environment + symptoms → route selection
- Route types: acute_care, training, nutrition, rehab, long_term_risk, general
- Answer assembly: structured output (scenario → risk → action → escalation)
- Prompt template management: load/select/version prompt templates

Prompt templates are loaded from KB_PROMPTS_DIR (default: configs/prompts/).

Environment variables:
- KB_PROMPTS_DIR: directory with prompt templates (default: ./configs/prompts)
- KB_ROUTER_MODE: rule_based | llm (default: rule_based)
- KB_ROUTER_LLM_MODEL: LLM model for routing (default: from KB_LLM_MODEL)
"""

import json
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

LOGGER = logging.getLogger("kb.prompt_router")


@dataclass
class UserProfile:
    """User context for routing decisions."""
    fitness_level: str = "moderate"  # beginner | moderate | advanced | elite
    age_group: str = "adult"  # youth | adult | senior
    known_conditions: List[str] = field(default_factory=list)
    experience_years: float = 0
    altitude_acclimatized: bool = False


@dataclass
class EnvironmentContext:
    """Environmental factors for routing."""
    altitude_m: float = 0
    temperature_c: Optional[float] = None
    weather: str = ""  # clear | rain | snow | storm | fog
    terrain: str = ""  # trail | rock | snow | ice | water
    remoteness: str = "accessible"  # accessible | moderate | remote | extreme
    time_of_day: str = ""  # morning | afternoon | evening | night


@dataclass
class SymptomSignal:
    """Symptom/signal input for routing."""
    symptoms: List[str] = field(default_factory=list)
    severity: str = "mild"  # mild | moderate | severe | critical
    onset: str = "gradual"  # sudden | gradual
    duration_hours: float = 0
    vital_signs: Dict[str, Any] = field(default_factory=dict)


ROUTE_TYPES = {
    "acute_care": {
        "description": "Acute medical/safety emergency requiring immediate action",
        "priority": 1,
        "requires_escalation": True,
    },
    "training": {
        "description": "Training, performance optimization, pacing",
        "priority": 3,
        "requires_escalation": False,
    },
    "nutrition": {
        "description": "Nutrition, hydration, electrolyte management",
        "priority": 3,
        "requires_escalation": False,
    },
    "rehab": {
        "description": "Injury recovery, rehabilitation progression",
        "priority": 2,
        "requires_escalation": False,
    },
    "long_term_risk": {
        "description": "REDs, overtraining, chronic condition monitoring",
        "priority": 2,
        "requires_escalation": False,
    },
    "general": {
        "description": "General outdoor knowledge and planning",
        "priority": 4,
        "requires_escalation": False,
    },
}

_ACUTE_KEYWORDS = {
    "胸痛", "呼吸困难", "无反应", "大出血", "抽搐", "意识丧失", "休克",
    "chest pain", "breathing difficulty", "unresponsive", "severe bleeding",
    "seizure", "anaphylaxis", "cardiac arrest",
    "骨折", "脱臼", "中暑", "热射病", "低体温",
    "fracture", "dislocation", "heat stroke", "hypothermia",
}

_ALTITUDE_KEYWORDS = {
    "高原反应", "高山病", "头痛呕吐", "高海拔",
    "altitude sickness", "AMS", "HACE", "HAPE",
}

_REHAB_KEYWORDS = {
    "康复", "恢复", "拉伤", "扭伤", "疼痛持续", "旧伤",
    "rehab", "recovery", "strain", "sprain", "chronic pain",
}

_NUTRITION_KEYWORDS = {
    "营养", "补给", "水分", "电解质", "碳水", "能量胶",
    "nutrition", "hydration", "electrolyte", "fueling", "carb",
}

_LONG_TERM_KEYWORDS = {
    "过度训练", "REDs", "月经", "疲劳综合", "长期",
    "overtraining", "RED-S", "amenorrhea", "chronic fatigue",
}


@dataclass
class RouteDecision:
    """Result of the routing decision."""
    route: str
    confidence: float
    factors: Dict[str, Any] = field(default_factory=dict)
    sub_routes: List[str] = field(default_factory=list)
    escalation_needed: bool = False
    prompt_template: str = ""


class PromptRouter:
    """Multi-factor prompt router for outdoor coaching system."""

    def __init__(self, prompts_dir: Optional[str] = None) -> None:
        self._prompts_dir = prompts_dir or os.getenv("KB_PROMPTS_DIR", "./configs/prompts")
        self._mode = os.getenv("KB_ROUTER_MODE", "rule_based") or "rule_based"
        self._templates: Dict[str, str] = {}
        self._load_templates()

    def _load_templates(self) -> None:
        """Load prompt templates from disk."""
        pdir = Path(self._prompts_dir)
        if not pdir.exists():
            LOGGER.warning("prompts dir not found: %s", pdir)
            return
        for f in pdir.glob("*.md"):
            self._templates[f.stem] = f.read_text(encoding="utf-8")
        LOGGER.info("loaded %d prompt templates from %s", len(self._templates), pdir)

    def route(
        self,
        query: str,
        *,
        user_profile: Optional[UserProfile] = None,
        environment: Optional[EnvironmentContext] = None,
        symptoms: Optional[SymptomSignal] = None,
    ) -> RouteDecision:
        """Determine the best route for a query based on multiple factors."""
        if self._mode == "rule_based":
            return self._rule_based_route(query, user_profile, environment, symptoms)
        return self._rule_based_route(query, user_profile, environment, symptoms)

    def _rule_based_route(
        self, query: str,
        profile: Optional[UserProfile],
        env: Optional[EnvironmentContext],
        symptoms: Optional[SymptomSignal],
    ) -> RouteDecision:
        query_lower = query.lower()
        factors: Dict[str, Any] = {}
        scores: Dict[str, float] = {r: 0.0 for r in ROUTE_TYPES}

        # Keyword matching
        for kw in _ACUTE_KEYWORDS:
            if kw.lower() in query_lower:
                scores["acute_care"] += 3.0
                factors["acute_keyword"] = kw
                break

        for kw in _ALTITUDE_KEYWORDS:
            if kw.lower() in query_lower:
                scores["acute_care"] += 1.5
                factors["altitude_keyword"] = kw
                break

        for kw in _REHAB_KEYWORDS:
            if kw.lower() in query_lower:
                scores["rehab"] += 2.0
                factors["rehab_keyword"] = kw
                break

        for kw in _NUTRITION_KEYWORDS:
            if kw.lower() in query_lower:
                scores["nutrition"] += 2.0
                factors["nutrition_keyword"] = kw
                break

        for kw in _LONG_TERM_KEYWORDS:
            if kw.lower() in query_lower:
                scores["long_term_risk"] += 2.0
                factors["long_term_keyword"] = kw
                break

        # Symptom signals
        if symptoms:
            if symptoms.severity in ("severe", "critical"):
                scores["acute_care"] += 2.5
                factors["severity"] = symptoms.severity
            if symptoms.onset == "sudden":
                scores["acute_care"] += 1.0
            if symptoms.symptoms:
                factors["symptom_count"] = len(symptoms.symptoms)

        # Environment factors
        if env:
            if env.altitude_m > 3000:
                scores["acute_care"] += 0.5
                factors["high_altitude"] = env.altitude_m
            if env.remoteness in ("remote", "extreme"):
                scores["acute_care"] += 0.3
                factors["remoteness"] = env.remoteness
            if env.weather in ("storm", "snow"):
                scores["acute_care"] += 0.2

        # User profile factors
        if profile:
            if profile.known_conditions:
                scores["long_term_risk"] += 0.5
            factors["fitness_level"] = profile.fitness_level if profile else "unknown"

        # Training keywords (generic)
        training_kws = {"训练", "配速", "心率", "体能", "跑步", "爬升", "training", "pace", "heart rate"}
        for kw in training_kws:
            if kw.lower() in query_lower:
                scores["training"] += 1.5
                break

        # Default to general if no strong signal
        if max(scores.values()) < 0.5:
            scores["general"] = 1.0

        best_route = max(scores, key=scores.get)  # type: ignore[arg-type]
        confidence = min(1.0, scores[best_route] / 3.0)

        sub_routes = [r for r, s in sorted(scores.items(), key=lambda x: -x[1])
                      if s > 0 and r != best_route][:2]

        escalation = ROUTE_TYPES.get(best_route, {}).get("requires_escalation", False)

        template_name = f"route_{best_route}"
        prompt_template = self._templates.get(template_name, "")
        if not prompt_template:
            prompt_template = self._templates.get("answer_assembly_prompt", "")

        return RouteDecision(
            route=best_route,
            confidence=round(confidence, 3),
            factors=factors,
            sub_routes=sub_routes,
            escalation_needed=bool(escalation),
            prompt_template=prompt_template,
        )

    def get_system_prompt(self, route: str = "") -> str:
        """Get the system prompt, optionally route-specific."""
        if route:
            specific = self._templates.get(f"system_prompt_{route}", "")
            if specific:
                return specific
        return self._templates.get("system_prompt", "")

    def get_answer_assembly_prompt(self, route: str = "") -> str:
        if route:
            specific = self._templates.get(f"answer_assembly_{route}", "")
            if specific:
                return specific
        return self._templates.get("answer_assembly_prompt", "")

    def assemble_prompt(
        self,
        *,
        query: str,
        route_decision: RouteDecision,
        search_results: List[Dict[str, Any]],
        user_profile: Optional[UserProfile] = None,
    ) -> str:
        """Assemble the final prompt with context, search results, and routing."""
        system = self.get_system_prompt(route_decision.route)
        assembly = self.get_answer_assembly_prompt(route_decision.route)

        parts = []
        if system:
            parts.append(f"[SYSTEM]\n{system}")

        parts.append(f"\n[ROUTE]\n路由: {route_decision.route} (confidence={route_decision.confidence})")
        if route_decision.escalation_needed:
            parts.append("⚠️ 需要升级评估")

        if search_results:
            parts.append("\n[EVIDENCE]")
            for i, r in enumerate(search_results[:5]):
                title = r.get("title", "")
                quote = r.get("quote", "")[:300]
                score = r.get("score", 0)
                parts.append(f"  [{i+1}] (score={score:.3f}) {title}\n      {quote}")

        if user_profile:
            parts.append(f"\n[USER PROFILE]\n体能: {user_profile.fitness_level} | 经验: {user_profile.experience_years}年")

        parts.append(f"\n[QUERY]\n{query}")

        if assembly:
            parts.append(f"\n[OUTPUT FORMAT]\n{assembly}")

        return "\n".join(parts)


_router: Optional[PromptRouter] = None


def get_prompt_router() -> PromptRouter:
    global _router
    if _router is None:
        _router = PromptRouter()
    return _router
