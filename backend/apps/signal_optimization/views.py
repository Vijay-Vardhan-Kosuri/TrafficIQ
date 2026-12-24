"""Views & serializers for Intelligent Signal Optimization & Human-in-the-Loop Approval."""

from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from ai_engine.signal_optimization.optimizer import SignalOptimizer
from apps.audit.models import record_audit_event
from apps.congestion.models import CongestionEvent
from apps.notifications.models import Notification
from apps.prediction.models import TrafficPrediction
from apps.rbac.permissions import HasPermission, get_user_allowed_zone_ids
from apps.settings.models import get_setting_value
from apps.signal_optimization.models import (
    SignalApprovalHistory,
    SignalConfiguration,
    SignalRecommendation,
)
from apps.traffic_density.models import TrafficDensityRecord


class SignalConfigurationSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    camera_code = serializers.CharField(source="camera.camera_code", read_only=True)

    class Meta:
        model = SignalConfiguration
        fields = [
            "id",
            "zone",
            "zone_name",
            "road_segment",
            "camera",
            "camera_code",
            "intersection_name",
            "controller_id",
            "green_duration_sec",
            "yellow_duration_sec",
            "red_duration_sec",
            "cycle_length_sec",
            "priority_lane",
            "simulation_mode",
            "updated_at",
        ]


class SignalRecommendationSerializer(serializers.ModelSerializer):
    intersection_name = serializers.CharField(
        source="signal_config.intersection_name", read_only=True
    )
    controller_id = serializers.CharField(source="signal_config.controller_id", read_only=True)
    zone_name = serializers.CharField(source="signal_config.zone.name", read_only=True)
    reviewed_by_email = serializers.CharField(source="reviewed_by.email", read_only=True)

    class Meta:
        model = SignalRecommendation
        fields = [
            "id",
            "signal_config",
            "intersection_name",
            "controller_id",
            "zone_name",
            "current_config",
            "recommended_config",
            "reason",
            "expected_benefit",
            "congestion_severity",
            "status",
            "simulation_result",
            "reviewed_by",
            "reviewed_by_email",
            "reviewed_at",
            "review_notes",
            "created_at",
        ]


class SignalApprovalHistorySerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor.email", read_only=True)
    intersection_name = serializers.CharField(
        source="recommendation.signal_config.intersection_name", read_only=True
    )

    class Meta:
        model = SignalApprovalHistory
        fields = [
            "id",
            "recommendation",
            "intersection_name",
            "action",
            "actor",
            "actor_email",
            "notes",
            "previous_config",
            "applied_config",
            "observed_outcome",
            "created_at",
        ]


class SignalConfigurationViewSet(viewsets.ModelViewSet):
    queryset = SignalConfiguration.objects.select_related("zone", "camera").all()
    serializer_class = SignalConfigurationSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "signals.view",
        "retrieve": "signals.view",
        "create": "signals.approve",
        "update": "signals.approve",
        "partial_update": "signals.approve",
        "destroy": "signals.approve",
    }

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(zone_id__in=allowed)
        return qs


class SignalRecommendationViewSet(viewsets.ModelViewSet):
    queryset = SignalRecommendation.objects.select_related(
        "signal_config", "signal_config__zone", "signal_config__camera", "reviewed_by"
    ).all()
    serializer_class = SignalRecommendationSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "signals.view",
        "retrieve": "signals.view",
        "generate": "signals.recommend",
        "simulate": "signals.recommend",
        "create": "signals.recommend",
        "approve": "signals.approve",
        "reject": "signals.approve",
    }
    filterset_fields = ["status", "congestion_severity", "signal_config"]

    def get_queryset(self):
        qs = super().get_queryset()
        allowed = get_user_allowed_zone_ids(self.request.user)
        if allowed is not None:
            qs = qs.filter(signal_config__zone_id__in=allowed)
        return qs

    @action(detail=False, methods=["post"])
    def generate(self, request):
        config_id = request.data.get("signal_config_id")
        sig_cfg = SignalConfiguration.objects.select_related("camera").filter(id=config_id).first()
        if not sig_cfg:
            return Response(
                {"error": True, "message": "Signal configuration not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        latest_density = (
            TrafficDensityRecord.objects.filter(camera=sig_cfg.camera).first()
            if sig_cfg.camera
            else None
        )
        latest_cong = (
            CongestionEvent.objects.filter(camera=sig_cfg.camera).first()
            if sig_cfg.camera
            else None
        )
        latest_pred = (
            TrafficPrediction.objects.filter(camera=sig_cfg.camera).first()
            if sig_cfg.camera
            else None
        )

        density_score = latest_density.density_score if latest_density else 48.0
        severity = latest_cong.severity if latest_cong else "slow"
        lane_densities = latest_density.lane_densities if latest_density else {}
        predicted_density = latest_pred.predicted_density if latest_pred else None

        cur_cfg = {
            "green_duration_sec": sig_cfg.green_duration_sec,
            "yellow_duration_sec": sig_cfg.yellow_duration_sec,
            "red_duration_sec": sig_cfg.red_duration_sec,
            "cycle_length_sec": sig_cfg.cycle_length_sec,
            "priority_lane": sig_cfg.priority_lane,
        }
        optimizer = SignalOptimizer(constraints=get_setting_value("signals.constraints"))
        rec_out = optimizer.recommend(
            current_config=cur_cfg,
            density_score=density_score,
            congestion_severity=severity,
            lane_densities=lane_densities,
            predicted_density=predicted_density,
        )
        rec = SignalRecommendation.objects.create(
            signal_config=sig_cfg,
            current_config=cur_cfg,
            recommended_config=rec_out.recommended_config,
            reason=rec_out.reason,
            expected_benefit=rec_out.expected_benefit,
            congestion_severity=severity,
            status=SignalRecommendation.STATUS_PENDING,
        )
        record_audit_event(
            user=request.user,
            action="signal.recommendation_generated",
            resource_type="SignalRecommendation",
            resource_id=rec.id,
        )
        return Response(SignalRecommendationSerializer(rec).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def simulate(self, request, pk=None):
        rec = self.get_object()
        latest_density = (
            TrafficDensityRecord.objects.filter(camera=rec.signal_config.camera).first()
            if rec.signal_config.camera
            else None
        )
        sim_result = SignalOptimizer.simulate(
            current_config=rec.current_config,
            recommended_config=rec.recommended_config,
            current_density=latest_density.density_score if latest_density else 45.0,
            vehicle_count=latest_density.vehicle_count if latest_density else 16,
        )
        rec.simulation_result = sim_result
        if rec.status == SignalRecommendation.STATUS_PENDING:
            rec.save(update_fields=["simulation_result", "updated_at"])
        else:
            rec.save(update_fields=["simulation_result", "updated_at"])
        SignalApprovalHistory.objects.create(
            recommendation=rec,
            action="simulated",
            actor=request.user,
            notes="Executed non-actuating signal timing simulation",
            previous_config=rec.current_config,
            applied_config=rec.recommended_config,
            observed_outcome=sim_result,
        )
        return Response(SignalRecommendationSerializer(rec).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        rec = self.get_object()
        if rec.status == SignalRecommendation.STATUS_APPROVED:
            return Response(
                {"error": True, "message": "Recommendation is already approved."}, status=400
            )
        notes = request.data.get("notes", "")
        sig_cfg = rec.signal_config
        prev_cfg = {
            "green_duration_sec": sig_cfg.green_duration_sec,
            "yellow_duration_sec": sig_cfg.yellow_duration_sec,
            "red_duration_sec": sig_cfg.red_duration_sec,
            "cycle_length_sec": sig_cfg.cycle_length_sec,
            "priority_lane": sig_cfg.priority_lane,
        }
        new_cfg = rec.recommended_config
        sig_cfg.green_duration_sec = int(
            new_cfg.get("green_duration_sec", sig_cfg.green_duration_sec)
        )
        sig_cfg.yellow_duration_sec = int(
            new_cfg.get("yellow_duration_sec", sig_cfg.yellow_duration_sec)
        )
        sig_cfg.red_duration_sec = int(new_cfg.get("red_duration_sec", sig_cfg.red_duration_sec))
        sig_cfg.cycle_length_sec = int(new_cfg.get("cycle_length_sec", sig_cfg.cycle_length_sec))
        sig_cfg.priority_lane = new_cfg.get("priority_lane", sig_cfg.priority_lane)
        sig_cfg.last_updated_by = request.user
        sig_cfg.save()

        rec.status = SignalRecommendation.STATUS_APPROVED
        rec.reviewed_by = request.user
        rec.reviewed_at = timezone.now()
        rec.review_notes = notes
        rec.save()

        SignalApprovalHistory.objects.create(
            recommendation=rec,
            action="approved",
            actor=request.user,
            notes=notes,
            previous_config=prev_cfg,
            applied_config=new_cfg,
        )
        Notification.objects.create(
            target_role_slug="traffic_operator",
            zone=sig_cfg.zone,
            event_type="signal_approved",
            severity=Notification.SEVERITY_INFO,
            title=f"Signal Timing Approved: {sig_cfg.intersection_name}",
            message=f"Green phase updated to {sig_cfg.green_duration_sec}s (Simulation Mode: {sig_cfg.simulation_mode}).",
        )
        record_audit_event(
            user=request.user,
            action="signal.recommendation_approved",
            resource_type="SignalRecommendation",
            resource_id=rec.id,
            metadata={"intersection": sig_cfg.intersection_name, "applied": new_cfg},
        )
        return Response(SignalRecommendationSerializer(rec).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        rec = self.get_object()
        notes = request.data.get("notes", "")
        rec.status = SignalRecommendation.STATUS_REJECTED
        rec.reviewed_by = request.user
        rec.reviewed_at = timezone.now()
        rec.review_notes = notes
        rec.save()

        SignalApprovalHistory.objects.create(
            recommendation=rec,
            action="rejected",
            actor=request.user,
            notes=notes,
            previous_config=rec.current_config,
            applied_config=rec.current_config,
        )
        record_audit_event(
            user=request.user,
            action="signal.recommendation_rejected",
            resource_type="SignalRecommendation",
            resource_id=rec.id,
            metadata={"notes": notes},
        )
        return Response(SignalRecommendationSerializer(rec).data)


class SignalApprovalHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SignalApprovalHistory.objects.select_related(
        "actor", "recommendation", "recommendation__signal_config"
    ).all()
    serializer_class = SignalApprovalHistorySerializer
    permission_classes = [HasPermission]
    required_permission = "signals.view"
