from __future__ import annotations

"""Real-time decision engine — multi-factor risk assessment.

Provides:
- Dynamic risk scoring: combine weather, altitude, vitals, fatigue
- Decision rules: stop/continue/modify based on composite risk
- Alert generation: push warnings when thresholds exceeded
- Data source adapters: weather API, GPS altitude, wearable vitals

Environment variables:
- KB_REALTIME_ENABLED: true/false (default: false)
- KB_WEATHER_API_KEY: API key for weather data
- KB_WEATHER_API_URL: weather API endpoint
- KB_RISK_HIGH_THRESHOLD: composite risk score for high alert (default: 0.7)
- KB_RISK_CRITICAL_THRESHOLD: composite risk score for stop (default: 0.9)
"""

import logging
import math
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

LOGGER = logging.getLogger("kb.realtime_decision")


@dataclass
class WeatherData:
    temperature_c: float = 20.0
    feels_like_c: float = 20.0
    humidity_pct: float = 50.0
    wind_speed_kmh: float = 0.0
    precipitation_mm: float = 0.0
    visibility_km: float = 10.0
    uv_index: float = 0.0
    lightning_risk: bool = False
    forecast_hours: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AltitudeData:
    current_altitude_m: float = 0
    ascent_rate_m_per_h: float = 0
    total_ascent_m: float = 0
    total_descent_m: float = 0
    max_altitude_m: float = 0
    time_above_3000m_hours: float = 0


@dataclass
class VitalSigns:
    heart_rate_bpm: Optional[float] = None
    spo2_pct: Optional[float] = None
    body_temp_c: Optional[float] = None
    respiratory_rate: Optional[float] = None
    steps_per_min: Optional[float] = None
    fatigue_score: float = 0.0  # 0-1 scale


@dataclass
class RiskFactor:
    name: str
    score: float  # 0.0 - 1.0
    weight: float  # importance weight
    detail: str = ""
    source: str = ""


@dataclass
class RiskAssessment:
    """Multi-factor risk assessment result."""
    composite_score: float  # 0.0 - 1.0
    level: str  # low | moderate | high | critical
    factors: List[RiskFactor]
    recommendations: List[str]
    alerts: List[str]
    should_stop: bool = False
    assessed_at: str = ""


# Risk weight configuration
_DEFAULT_WEIGHTS = {
    "weather": 0.2,
    "altitude": 0.25,
    "vitals": 0.25,
    "fatigue": 0.15,
    "terrain": 0.15,
}


def _weather_risk(weather: WeatherData) -> RiskFactor:
    """Compute weather risk score."""
    score = 0.0
    details = []

    if weather.lightning_risk:
        score = max(score, 0.95)
        details.append("雷暴风险")

    if weather.temperature_c < -10:
        score = max(score, 0.7)
        details.append(f"极寒({weather.temperature_c}°C)")
    elif weather.temperature_c < 0:
        score = max(score, 0.4)
        details.append(f"低温({weather.temperature_c}°C)")
    elif weather.temperature_c > 38:
        score = max(score, 0.8)
        details.append(f"高温({weather.temperature_c}°C)")
    elif weather.temperature_c > 32:
        score = max(score, 0.5)
        details.append(f"炎热({weather.temperature_c}°C)")

    if weather.wind_speed_kmh > 80:
        score = max(score, 0.8)
        details.append(f"强风({weather.wind_speed_kmh}km/h)")
    elif weather.wind_speed_kmh > 50:
        score = max(score, 0.5)
        details.append(f"大风({weather.wind_speed_kmh}km/h)")

    if weather.visibility_km < 0.5:
        score = max(score, 0.6)
        details.append(f"能见度极低({weather.visibility_km}km)")

    if weather.precipitation_mm > 20:
        score = max(score, 0.5)
        details.append(f"强降水({weather.precipitation_mm}mm)")

    return RiskFactor(
        name="weather", score=min(1.0, score),
        weight=_DEFAULT_WEIGHTS["weather"],
        detail="; ".join(details) or "天气正常",
        source="weather_api",
    )


def _altitude_risk(altitude: AltitudeData) -> RiskFactor:
    """Compute altitude risk score."""
    score = 0.0
    details = []

    alt = altitude.current_altitude_m
    if alt > 5500:
        score = max(score, 0.9)
        details.append(f"极高海拔({alt}m)")
    elif alt > 4500:
        score = max(score, 0.7)
        details.append(f"很高海拔({alt}m)")
    elif alt > 3500:
        score = max(score, 0.5)
        details.append(f"高海拔({alt}m)")
    elif alt > 2500:
        score = max(score, 0.3)
        details.append(f"中高海拔({alt}m)")

    if altitude.ascent_rate_m_per_h > 500:
        score = max(score, 0.7)
        details.append(f"上升速率过快({altitude.ascent_rate_m_per_h}m/h)")
    elif altitude.ascent_rate_m_per_h > 300:
        score = max(score, 0.4)
        details.append(f"上升速率偏快({altitude.ascent_rate_m_per_h}m/h)")

    if altitude.time_above_3000m_hours > 24 and alt > 4000:
        factor = min(0.3, altitude.time_above_3000m_hours / 72 * 0.3)
        score = max(score, 0.4 + factor)
        details.append(f"高海拔暴露{altitude.time_above_3000m_hours:.0f}h")

    return RiskFactor(
        name="altitude", score=min(1.0, score),
        weight=_DEFAULT_WEIGHTS["altitude"],
        detail="; ".join(details) or "海拔正常",
        source="gps",
    )


def _vitals_risk(vitals: VitalSigns) -> RiskFactor:
    """Compute vitals risk score."""
    score = 0.0
    details = []

    if vitals.heart_rate_bpm is not None:
        hr = vitals.heart_rate_bpm
        if hr > 180:
            score = max(score, 0.8)
            details.append(f"心率极高({hr}bpm)")
        elif hr > 160:
            score = max(score, 0.5)
            details.append(f"心率偏高({hr}bpm)")
        elif hr < 40:
            score = max(score, 0.9)
            details.append(f"心率过低({hr}bpm)")

    if vitals.spo2_pct is not None:
        spo2 = vitals.spo2_pct
        if spo2 < 80:
            score = max(score, 0.95)
            details.append(f"SpO2极低({spo2}%)")
        elif spo2 < 85:
            score = max(score, 0.7)
            details.append(f"SpO2偏低({spo2}%)")
        elif spo2 < 90:
            score = max(score, 0.4)
            details.append(f"SpO2略低({spo2}%)")

    if vitals.body_temp_c is not None:
        temp = vitals.body_temp_c
        if temp > 40:
            score = max(score, 0.9)
            details.append(f"体温极高({temp}°C)")
        elif temp > 38.5:
            score = max(score, 0.5)
            details.append(f"发热({temp}°C)")
        elif temp < 35:
            score = max(score, 0.8)
            details.append(f"低体温({temp}°C)")

    return RiskFactor(
        name="vitals", score=min(1.0, score),
        weight=_DEFAULT_WEIGHTS["vitals"],
        detail="; ".join(details) or "体征正常",
        source="wearable",
    )


def _fatigue_risk(vitals: VitalSigns, altitude: AltitudeData) -> RiskFactor:
    """Compute fatigue risk score."""
    score = vitals.fatigue_score
    details = []

    if score > 0.7:
        details.append(f"高疲劳({score:.1f})")
    elif score > 0.4:
        details.append(f"中度疲劳({score:.1f})")

    if altitude.total_ascent_m > 2000:
        bonus = min(0.2, altitude.total_ascent_m / 10000)
        score = min(1.0, score + bonus)
        details.append(f"累计爬升大({altitude.total_ascent_m}m)")

    return RiskFactor(
        name="fatigue", score=min(1.0, score),
        weight=_DEFAULT_WEIGHTS["fatigue"],
        detail="; ".join(details) or "疲劳正常",
        source="computed",
    )


class RealtimeDecisionEngine:
    """Multi-factor risk assessment engine."""

    def __init__(self) -> None:
        self._enabled = (os.getenv("KB_REALTIME_ENABLED", "false") or "false").strip().lower() in {
            "1", "true", "yes", "on",
        }
        self._high_threshold = float(os.getenv("KB_RISK_HIGH_THRESHOLD", "0.7") or "0.7")
        self._critical_threshold = float(os.getenv("KB_RISK_CRITICAL_THRESHOLD", "0.9") or "0.9")

    def assess_risk(
        self,
        *,
        weather: Optional[WeatherData] = None,
        altitude: Optional[AltitudeData] = None,
        vitals: Optional[VitalSigns] = None,
    ) -> RiskAssessment:
        """Perform multi-factor risk assessment."""
        weather = weather or WeatherData()
        altitude = altitude or AltitudeData()
        vitals = vitals or VitalSigns()

        factors = [
            _weather_risk(weather),
            _altitude_risk(altitude),
            _vitals_risk(vitals),
            _fatigue_risk(vitals, altitude),
        ]

        total_weight = sum(f.weight for f in factors)
        composite = sum(f.score * f.weight for f in factors) / max(0.01, total_weight)
        composite = min(1.0, composite)

        if composite >= self._critical_threshold:
            level = "critical"
        elif composite >= self._high_threshold:
            level = "high"
        elif composite >= 0.4:
            level = "moderate"
        else:
            level = "low"

        recommendations = self._generate_recommendations(level, factors)
        alerts = self._generate_alerts(factors)
        should_stop = level == "critical" or any(f.score >= 0.9 for f in factors)

        return RiskAssessment(
            composite_score=round(composite, 3),
            level=level,
            factors=factors,
            recommendations=recommendations,
            alerts=alerts,
            should_stop=should_stop,
            assessed_at=datetime.now(timezone.utc).isoformat(),
        )

    def _generate_recommendations(self, level: str, factors: List[RiskFactor]) -> List[str]:
        recs: List[str] = []
        if level == "critical":
            recs.append("立即停止活动，寻求安全掩蔽或下撤")
            recs.append("如有通信条件，联系救援或同伴")
        elif level == "high":
            recs.append("建议暂停活动，评估是否需要下撤")
            recs.append("密切监测身体状况，每15分钟复评")
        elif level == "moderate":
            recs.append("降低运动强度，增加休息频率")
            recs.append("确保补水和能量摄入")

        for f in factors:
            if f.name == "altitude" and f.score > 0.5:
                recs.append("控制上升速率，考虑在当前海拔适应")
            if f.name == "weather" and f.score > 0.5:
                recs.append("关注天气变化，准备备用路线")
            if f.name == "vitals" and f.score > 0.5:
                recs.append("监测生命体征，必要时使用急救药物")

        return recs[:5]

    def _generate_alerts(self, factors: List[RiskFactor]) -> List[str]:
        alerts: List[str] = []
        for f in factors:
            if f.score >= 0.8:
                alerts.append(f"⚠️ {f.name}: {f.detail}")
            elif f.score >= 0.6:
                alerts.append(f"⚡ {f.name}: {f.detail}")
        return alerts


_engine: Optional[RealtimeDecisionEngine] = None


def get_decision_engine() -> RealtimeDecisionEngine:
    global _engine
    if _engine is None:
        _engine = RealtimeDecisionEngine()
    return _engine
