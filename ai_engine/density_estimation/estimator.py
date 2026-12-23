"""Traffic density estimation using configurable thresholds."""

from dataclasses import dataclass


@dataclass
class DensityEstimationResult:
    vehicle_count: int
    density_score: float
    density_level: str
    lane_densities: dict[str, float]


class TrafficDensityEstimator:
    """Computes road & lane-wise traffic density from vehicle detections."""

    def __init__(self, thresholds: dict | None = None, road_capacity_vehicles: int = 35):
        self.thresholds = thresholds or {
            "low_max": 15,
            "moderate_max": 35,
            "high_max": 60,
        }
        self.road_capacity_vehicles = max(1, int(road_capacity_vehicles))

    def classify(self, density_score: float) -> str:
        low_max = float(self.thresholds.get("low_max", 15))
        mod_max = float(self.thresholds.get("moderate_max", 35))
        high_max = float(self.thresholds.get("high_max", 60))

        if density_score <= low_max:
            return "low"
        if density_score <= mod_max:
            return "moderate"
        if density_score <= high_max:
            return "high"
        return "critical"

    def estimate(
        self,
        vehicle_count: int,
        lane_counts: dict[int, int] | None = None,
        lanes_total: int = 4,
    ) -> DensityEstimationResult:
        """Compute normalized density score (0-100) and lane-wise breakdown."""
        raw_score = (vehicle_count / self.road_capacity_vehicles) * 100.0
        density_score = round(min(100.0, max(0.0, raw_score)), 2)
        level = self.classify(density_score)

        lane_densities: dict[str, float] = {}
        lane_cap = max(1.0, self.road_capacity_vehicles / max(1, lanes_total))
        if lane_counts:
            for lane_num, cnt in sorted(lane_counts.items()):
                l_score = min(100.0, round((cnt / lane_cap) * 100.0, 2))
                lane_densities[f"lane_{lane_num}"] = l_score

        return DensityEstimationResult(
            vehicle_count=vehicle_count,
            density_score=density_score,
            density_level=level,
            lane_densities=lane_densities,
        )
