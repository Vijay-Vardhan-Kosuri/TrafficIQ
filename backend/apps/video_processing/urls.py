"""URL routing for Video Upload and Processing."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.video_processing.views import VideoProcessingJobViewSet, VideoUploadViewSet

router = DefaultRouter()
router.register("videos", VideoUploadViewSet, basename="video-upload")
router.register("processing-jobs", VideoProcessingJobViewSet, basename="video-job")

urlpatterns = [
    path("", include(router.urls)),
]
