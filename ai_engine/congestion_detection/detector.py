"""Intelligent congestion detection using density, accumulation, and optional speed."""

from dataclasses import dataclass


@dataclass
class CongestionEvaluation:
    severity: str  # normal, slow, heavy, severe
    is_congested: bool
    speed_measurable: bool
    avg_speed_kmh: float | None
    reason: str


class CongestionDetector:
    """Evaluates road traffic conditions against configurable thresholds."""

    def __init__(self, thresholds: dict | None = None):
        self.thresholds = thresholds or {
            "slow_density": 35,
            "heavy_density": 60,
            "severe_density": 80,
            "slow_speed_kmh": 28,
            "heavy_speed_kmh": 15,
        }

    def evaluate(
        self,
        density_score: float,
        vehicle_accumulation: int,
        avg_speed_kmh: float | None = None,
    ) -> CongestionEvaluation:
        """
        Determine congestion severity. If avg_speed_kmh is None, speed_measurable is False
        and classification relies strictly on density & accumulation.
        """
        slow_d = float(self.thresholds.get("slow_density", 35))
        heavy_d = float(self.thresholds.get("heavy_density", 60))
        severe_d = float(self.thresholds.get("severe_density", 80))
        slow_s = float(self.thresholds.get("slow_speed_kmh", 28))
        heavy_s = float(self.thresholds.get("heavy_speed_kmh", 15))

        speed_measurable = avg_speed_kmh is not None
        severity = "normal"
        reasons = []

        if density_score >= severe_d:
            severity = "severe"
            reasons.append(f"Density score {density_score:.1f} >= severe threshold {severe_d}")
        elif density_score >= heavy_d:
            severity = "heavy"
            reasons.append(f"Density score {density_score:.1f} >= heavy threshold {heavy_d}")
        elif density_score >= slow_d:
            severity = "slow"
            reasons.append(f"Density score {density_score:.1f} >= slow threshold {slow_d}")

        if speed_measurable and avg_speed_kmh is not None:
            if avg_speed_kmh <= heavy_s and severity in ("normal", "slow"):
                severity = "heavy"
                reasons.append(f"Measured speed {avg_speed_kmh:.1f} km/h <= {heavy_s} km/h")
            elif avg_speed_kmh <= slow_s and severity == "normal":
                severity = "slow"
                reasons.append(f"Measured speed {avg_speed_kmh:.1f} km/h <= {slow_s} km/h")

        if not reasons:
            reasons.append(
                f"Normal flow (density={density_score:.1f}, accumulation={vehicle_accumulation})"
            )

        return CongestionEvaluation(
            severity=severity,
            is_congested=(severity != "normal"),
            speed_measurable=speed_measurable,
            avg_speed_kmh=round(avg_speed_kmh, 2) if avg_speed_kmh is not None else None,
            reason="; ".join(reasons),
        )
