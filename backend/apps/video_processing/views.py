"""API views for Video Upload and Asynchronous Processing."""

from rest_framework import parsers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.rbac.permissions import HasPermission
from apps.video_processing.models import VideoProcessingJob, VideoUpload
from apps.video_processing.serializers import VideoProcessingJobSerializer, VideoUploadSerializer
from apps.video_processing.tasks import process_video_task


class VideoUploadViewSet(viewsets.ModelViewSet):
    """Upload traffic video footage and trigger CV processing jobs."""

    queryset = VideoUpload.objects.select_related("camera", "uploaded_by").all()
    serializer_class = VideoUploadSerializer
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]
    permission_classes = [HasPermission]
    permission_map = {
        "list": "videos.upload",
        "retrieve": "videos.upload",
        "create": "videos.upload",
        "destroy": "videos.upload",
        "process": "videos.process",
        "status_detail": "videos.process",
    }

    def perform_create(self, serializer):
        uploaded_file = self.request.FILES.get("file")
        video = serializer.save(
            uploaded_by=self.request.user,
            original_filename=uploaded_file.name if uploaded_file else "",
            file_size_bytes=uploaded_file.size if uploaded_file else 0,
            content_type=getattr(uploaded_file, "content_type", "") if uploaded_file else "",
        )
        record_audit_event(
            user=self.request.user,
            action="video.uploaded",
            resource_type="VideoUpload",
            resource_id=video.id,
            metadata={"filename": video.original_filename, "size_bytes": video.file_size_bytes},
        )

    @action(detail=True, methods=["post"])
    def process(self, request, pk=None):
        video = self.get_object()
        job = VideoProcessingJob.objects.create(
            video=video,
            camera=video.camera,
            created_by=request.user,
            status=VideoProcessingJob.STATUS_QUEUED,
            frame_sample_rate=int(request.data.get("frame_sample_rate", 5)),
            confidence_threshold=float(request.data.get("confidence_threshold", 0.45)),
        )
        process_video_task.delay(str(job.id))
        job.refresh_from_db()
        record_audit_event(
            user=request.user,
            action="video.processing_started",
            resource_type="VideoProcessingJob",
            resource_id=job.id,
        )
        return Response(VideoProcessingJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=["get"], url_path="status")
    def status_detail(self, request, pk=None):
        video = self.get_object()
        latest_job = video.jobs.first()
        if not latest_job:
            return Response({"video_id": str(video.id), "status": "not_started"})
        return Response(VideoProcessingJobSerializer(latest_job).data)


class VideoProcessingJobViewSet(viewsets.ReadOnlyModelViewSet):
    """Monitor video processing job progress, logs, and errors."""

    queryset = VideoProcessingJob.objects.select_related("video", "camera", "created_by").all()
    serializer_class = VideoProcessingJobSerializer
    permission_classes = [HasPermission]
    required_permission = "videos.process"
    filterset_fields = ["status", "camera", "video"]
