"""
Predictive Anomaly Detection Service

Simulates ingestion of vibration and temperature signals and produces
24-hour failure risk forecasts for each piece of equipment.
"""

from __future__ import annotations

from dataclasses import dataclass
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Deque, Dict, List, Optional
import math
import random

SensorWindow = Deque["SensorReading"]


@dataclass
class SensorReading:
    equipment_id: str
    timestamp: datetime
    vibration: float
    temperature: float


class PredictiveAnomalyService:
    """
    Lightweight predictive maintenance service that:
    - ingests streaming sensor data
    - derives health indicators from vibration & temperature trends
    - produces probabilistic failure forecasts up to 24h ahead

    This is a simulation-friendly implementation intended to demonstrate
    integration. Swap with a production-grade ML pipeline when available.
    """

    def __init__(
        self,
        prediction_horizon_hours: int = 24,
        bootstrap_assets: Optional[List[str]] = None,
    ):
        self.prediction_horizon_hours = prediction_horizon_hours
        self.history: Dict[str, SensorWindow] = defaultdict(
            lambda: deque(maxlen=prediction_horizon_hours * 12)
        )  # 5-minute resolution history
        self.baselines: Dict[str, Dict[str, float]] = {}
        self._predictions_cache: List[Dict] = []
        self._last_scored_at: Optional[datetime] = None

        if bootstrap_assets:
            self._bootstrap_demo_data(bootstrap_assets)

    def reset(self, assets: Optional[List[str]] = None) -> None:
        self.history.clear()
        self.baselines.clear()
        self._predictions_cache = []
        self._last_scored_at = None
        if assets:
            self._bootstrap_demo_data(assets)

    # ------------------------------------------------------------------
    # Data ingestion & utilities
    # ------------------------------------------------------------------
    def ingest_reading(self, reading: SensorReading) -> None:
        window = self.history[reading.equipment_id]
        window.append(reading)

        if reading.equipment_id not in self.baselines and len(window) >= 12:
            self.baselines[reading.equipment_id] = self._calculate_baseline(window)

    def ingest_bulk(self, readings: List[SensorReading]) -> None:
        for reading in readings:
            self.ingest_reading(reading)

    def _calculate_baseline(self, window: SensorWindow) -> Dict[str, float]:
        vibration_values = [r.vibration for r in window]
        temperature_values = [r.temperature for r in window]

        def mean(values: List[float]) -> float:
            return sum(values) / len(values)

        def std(values: List[float]) -> float:
            m = mean(values)
            variance = sum((x - m) ** 2 for x in values) / max(len(values) - 1, 1)
            return math.sqrt(variance)

        return {
            "vibration_mean": mean(vibration_values),
            "vibration_std": std(vibration_values) or 0.01,
            "temperature_mean": mean(temperature_values),
            "temperature_std": std(temperature_values) or 0.01,
        }

    # ------------------------------------------------------------------
    # Prediction pipeline
    # ------------------------------------------------------------------
    def forecast_failures(self) -> List[Dict]:
        now = datetime.utcnow()
        predictions: List[Dict] = []

        for equipment_id, window in self.history.items():
            if len(window) < 6:
                continue

            baseline = self.baselines.get(equipment_id)
            if not baseline:
                baseline = self._calculate_baseline(window)
                self.baselines[equipment_id] = baseline

            recent_readings = list(window)[-12:]  # Last hour (5 min step)
            vibration_trend = self._calculate_trend(
                [r.vibration for r in recent_readings]
            )
            temperature_trend = self._calculate_trend(
                [r.temperature for r in recent_readings]
            )

            vibration_risk = self._risk_score(
                recent_value=recent_readings[-1].vibration,
                trend=vibration_trend,
                baseline_mean=baseline["vibration_mean"],
                baseline_std=baseline["vibration_std"],
            )
            temperature_risk = self._risk_score(
                recent_value=recent_readings[-1].temperature,
                trend=temperature_trend,
                baseline_mean=baseline["temperature_mean"],
                baseline_std=baseline["temperature_std"],
            )

            combined_risk = min(1.0, (vibration_risk * 0.6) + (temperature_risk * 0.4))

            status = "normal"
            if combined_risk >= 0.7:
                status = "critical"
            elif combined_risk >= 0.4:
                status = "warning"

            failure_eta: Optional[datetime] = None
            time_to_failure_hours: Optional[float] = None
            if combined_risk >= 0.2:
                lead_time_factor = max(0.05, 1.0 - combined_risk)
                time_to_failure_hours = round(
                    self.prediction_horizon_hours * lead_time_factor, 2
                )
                failure_eta = now + timedelta(hours=time_to_failure_hours)

            predictions.append(
                {
                    "equipment_id": equipment_id,
                    "timestamp": now.isoformat(),
                    "risk_score": round(combined_risk, 3),
                    "status": status,
                    "time_to_failure_hours": time_to_failure_hours,
                    "predicted_failure_time": failure_eta.isoformat()
                    if failure_eta
                    else None,
                    "key_indicators": {
                        "vibration_risk": round(vibration_risk, 3),
                        "temperature_risk": round(temperature_risk, 3),
                        "vibration_trend": round(vibration_trend, 4),
                        "temperature_trend": round(temperature_trend, 4),
                    },
                }
            )

        self._predictions_cache = predictions
        self._last_scored_at = now
        return predictions

    def latest_predictions(self) -> List[Dict]:
        if not self._predictions_cache:
            return self.forecast_failures()
        return self._predictions_cache

    # ------------------------------------------------------------------
    # Helper computations
    # ------------------------------------------------------------------
    def _calculate_trend(self, series: List[float]) -> float:
        if len(series) < 2:
            return 0.0
        diffs = [series[i] - series[i - 1] for i in range(1, len(series))]
        return sum(diffs) / len(diffs)

    def _risk_score(
        self,
        recent_value: float,
        trend: float,
        baseline_mean: float,
        baseline_std: float,
    ) -> float:
        deviation = (recent_value - baseline_mean) / baseline_std
        trend_factor = trend / (abs(baseline_mean) + baseline_std)

        score = 0.5 * self._sigmoid(deviation) + 0.5 * self._sigmoid(trend_factor * 10)
        return max(0.0, min(1.0, score))

    def _sigmoid(self, x: float) -> float:
        return 1 / (1 + math.exp(-x))

    # ------------------------------------------------------------------
    # Demo data generation
    # ------------------------------------------------------------------
    def _bootstrap_demo_data(self, assets: List[str]) -> None:
        now = datetime.utcnow()
        for equipment_id in assets:
            base_vibration = random.uniform(2.0, 3.5)
            base_temperature = random.uniform(70.0, 90.0)

            steps = self.prediction_horizon_hours * 12 * 2
            for minutes in range(steps):  # 48h of synthetic data
                minutes_remaining = steps - minutes
                ts = now - timedelta(minutes=5 * minutes_remaining)
                vibration = base_vibration + math.sin(minutes / 12) * 0.2
                temperature = base_temperature + math.cos(minutes / 18) * 1.5

                # Inject slow degradation for a subset
                if minutes > self.prediction_horizon_hours * 6 and equipment_id.endswith(
                    "3"
                ):
                    vibration += (minutes - self.prediction_horizon_hours * 6) * 0.002
                    temperature += (minutes - self.prediction_horizon_hours * 6) * 0.01

                # Random noise
                vibration += random.gauss(0, 0.05)
                temperature += random.gauss(0, 0.3)

                self.ingest_reading(
                    SensorReading(
                        equipment_id=equipment_id,
                        timestamp=ts,
                        vibration=round(vibration, 3),
                        temperature=round(temperature, 3),
                    )
                )


