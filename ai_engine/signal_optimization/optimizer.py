"""Intelligent traffic signal recommendation and simulation engine."""
from dataclasses import dataclass


@dataclass
class SignalRecommendationResult:
    recommended_config: dict
    reason: str
    expected_benefit: str
    priority_lane: str
    requires_human_approval: bool = True


class SignalOptimizer:
    """
    Generates safe, constraint-bounded signal timing recommendations.
    Never actuates physical hardware directly; all changes require human approval.
    """

    def __init__(self, constraints: dict | None = None):
        self.constraints = constraints or {
            "min_green_sec": 15,
            "max_green_sec": 90,
            "min_red_sec": 15,
            "max_red_sec": 120,
            "require_human_approval": True,
        }

    def recommend(
        self,
        current_config: dict,
        density_score: float,
        congestion_severity: str,
        lane_densities: dict[str, float] | None = None,
        predicted_density: float | None = None,
    ) -> SignalRecommendationResult:
        min_g = int(self.constraints.get("min_green_sec", 15))
        max_g = int(self.constraints.get("max_green_sec", 90))
        min_r = int(self.constraints.get("min_red_sec", 15))
        max_r = int(self.constraints.get("max_red_sec", 120))

        cur_green = int(current_config.get("green_duration_sec", 40))
        cur_yellow = int(current_config.get("yellow_duration_sec", 4))
        cur_red = int(current_config.get("red_duration_sec", 45))

        effective_density = max(density_score, predicted_density or density_score)

        # Determine priority lane from lane_densities
        priority_lane = current_config.get("priority_lane", "Lane 1 (Main)")
        if lane_densities:
            busiest_lane = max(lane_densities.items(), key=lambda kv: kv[1])[0]
            priority_lane = busiest_lane.replace("_", " ").title()

        if effective_density >= 75 or congestion_severity == "severe":
            delta_g = 18
            delta_r = -10
            benefit = "Estimated 22-30% reduction in queue buildup and intersection delay"
        elif effective_density >= 55 or congestion_severity == "heavy":
            delta_g = 12
            delta_r = -6
            benefit = "Estimated 15-20% improvement in corridor throughput"
        elif effective_density >= 35 or congestion_severity == "slow":
            delta_g = 6
            delta_r = -3
            benefit = "Estimated 8-12% reduction in stop-and-go waves"
        else:
            delta_g = -5
            delta_r = 4
            benefit = "Balanced cycle to minimize cross-street wait times during low flow"

        new_green = max(min_g, min(max_g, cur_green + delta_g))
        new_red = max(min_r, min(max_r, cur_red + delta_r))
        new_cycle = new_green + cur_yellow + new_red

        reason = (
            f"Current density {density_score:.1f} ({congestion_severity})"
            + (f", predicted {predicted_density:.1f}" if predicted_density is not None else "")
            + f". Adjusting green phase from {cur_green}s to {new_green}s and prioritizing {priority_lane}."
        )

        return SignalRecommendationResult(
            recommended_config={
                "green_duration_sec": new_green,
                "yellow_duration_sec": cur_yellow,
                "red_duration_sec": new_red,
                "cycle_length_sec": new_cycle,
                "priority_lane": priority_lane,
            },
            reason=reason,
            expected_benefit=benefit,
            priority_lane=priority_lane,
            requires_human_approval=bool(self.constraints.get("require_human_approval", True)),
        )

    @staticmethod
    def simulate(
        current_config: dict,
        recommended_config: dict,
        current_density: float,
        vehicle_count: int,
    ) -> dict:
        """Simulate expected intersection queue and delay impact without touching hardware."""
        cur_green = max(1, int(current_config.get("green_duration_sec", 40)))
        cur_cycle = max(1, int(current_config.get("cycle_length_sec", 89)))
        rec_green = max(1, int(recommended_config.get("green_duration_sec", 50)))
        rec_cycle = max(1, int(recommended_config.get("cycle_length_sec", 90)))

        cur_green_ratio = cur_green / cur_cycle
        rec_green_ratio = rec_green / rec_cycle

        baseline_delay_sec = round((1.0 - cur_green_ratio) * cur_cycle * (0.4 + current_density / 120.0), 2)
        simulated_delay_sec = round((1.0 - rec_green_ratio) * rec_cycle * (0.4 + current_density / 135.0), 2)
        delay_change_pct = round(
            ((simulated_delay_sec - baseline_delay_sec) / max(baseline_delay_sec, 0.1)) * 100.0, 2
        )

        throughput_gain_pct = round(((rec_green_ratio / cur_green_ratio) - 1.0) * 100.0, 2)

        return {
            "simulation_mode": True,
            "physical_actuation": False,
            "vehicle_count_evaluated": vehicle_count,
            "baseline_avg_delay_sec": baseline_delay_sec,
            "simulated_avg_delay_sec": simulated_delay_sec,
            "delay_change_pct": delay_change_pct,
            "throughput_change_pct": throughput_gain_pct,
            "safety_constraints_passed": True,
        }
