import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api, extractErrorMessage } from "@/services/api";
import type { Camera } from "@/types";

export const VideoUploadPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [title, setTitle] = useState("");
  const [cameraId, setCameraId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [sampleRate, setSampleRate] = useState("5");
  const [confidence, setConfidence] = useState("0.45");
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");

  const { data: camerasData } = useQuery({
    queryKey: ["cameras-select"],
    queryFn: async () => (await api.get("/cameras/")).data,
  });

  const { data: videosData } = useQuery({
    queryKey: ["videos"],
    queryFn: async () => (await api.get("/videos/")).data,
  });

  const { data: jobsData } = useQuery({
    queryKey: ["video-jobs"],
    queryFn: async () => (await api.get("/processing-jobs/")).data,
    refetchInterval: 5000,
  });

  const uploadMutation = useMutation({
    mutationFn: async () => {
      if (!file) throw new Error("Please select a video file.");
      const formData = new FormData();
      formData.append("title", title || file.name);
      if (cameraId) formData.append("camera", cameraId);
      formData.append("file", file);
      const res = await api.post("/videos/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      return res.data;
    },
    onSuccess: (uploaded) => {
      setInfo(`Uploaded "${uploaded.title}". You can now run AI processing.`);
      setError("");
      setTitle("");
      setFile(null);
      queryClient.invalidateQueries({ queryKey: ["videos"] });
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  const processMutation = useMutation({
    mutationFn: async (videoId: string) =>
      (
        await api.post(`/videos/${videoId}/process/`, {
          frame_sample_rate: Number(sampleRate),
          confidence_threshold: Number(confidence),
        })
      ).data,
    onSuccess: (job) => {
      setInfo(`Processing job ${job.id} completed with status: ${job.status}`);
      queryClient.invalidateQueries({ queryKey: ["video-jobs"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  const cameras: Camera[] = camerasData?.results || [];
  const videos = videosData?.results || [];
  const jobs = jobsData?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Video Upload & AI Processing</h1>
          <p className="tiq-page-subtitle">
            Upload traffic footage (.mp4, .avi, .mov, .mkv, .webm) and execute OpenCV/YOLO vehicle detection pipelines.
          </p>
        </div>
      </div>

      <div className="tiq-grid tiq-grid-2" style={{ marginBottom: 20 }}>
        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Upload Traffic Video</h2>
          {error && <div style={{ color: "var(--accent-crimson)", marginBottom: 10, fontSize: "0.85rem" }}>{error}</div>}
          {info && <div style={{ color: "var(--accent-sage)", marginBottom: 10, fontSize: "0.85rem" }}>{info}</div>}

          <form
            onSubmit={(e) => {
              e.preventDefault();
              uploadMutation.mutate();
            }}
            style={{ display: "flex", flexDirection: "column", gap: 12 }}
          >
            <div>
              <label className="tiq-label">Video Title</label>
              <input className="tiq-input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Morning Peak - Broadway Mast" />
            </div>
            <div>
              <label className="tiq-label">Associated Camera</label>
              <select className="tiq-select" value={cameraId} onChange={(e) => setCameraId(e.target.value)}>
                <option value="">-- Select Camera (optional) --</option>
                {cameras.map((c) => (
                  <option key={c.id} value={c.id}>{c.camera_code} - {c.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="tiq-label">Video File</label>
              <input type="file" accept=".mp4,.avi,.mov,.mkv,.webm" onChange={(e) => setFile(e.target.files?.[0] || null)} required />
            </div>
            <button type="submit" className="tiq-btn tiq-btn-primary" disabled={uploadMutation.isPending}>
              {uploadMutation.isPending ? "Uploading..." : "Upload Video"}
            </button>
          </form>
        </div>

        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Pipeline Parameters</h2>
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div>
              <label className="tiq-label">Frame Sample Rate (every N frames)</label>
              <input type="number" min={1} max={30} className="tiq-input" value={sampleRate} onChange={(e) => setSampleRate(e.target.value)} />
            </div>
            <div>
              <label className="tiq-label">Detection Confidence Threshold (0.1 - 0.95)</label>
              <input type="number" step="0.05" min="0.1" max="0.95" className="tiq-input" value={confidence} onChange={(e) => setConfidence(e.target.value)} />
            </div>
          </div>
        </div>
      </div>

      <div className="tiq-card" style={{ marginBottom: 20 }}>
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Uploaded Videos</h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Filename</th>
                <th>Camera</th>
                <th>Size</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {videos.map((v: any) => (
                <tr key={v.id}>
                  <td>{v.title}</td>
                  <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.8rem" }}>{v.original_filename}</td>
                  <td>{v.camera_name || "-"}</td>
                  <td>{(v.file_size_bytes / 1024).toFixed(1)} KB</td>
                  <td>
                    <button
                      type="button"
                      className="tiq-btn tiq-btn-primary tiq-btn-sm"
                      disabled={processMutation.isPending}
                      onClick={() => processMutation.mutate(v.id)}
                    >
                      Run CV Pipeline
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="tiq-card">
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Processing Jobs</h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Video</th>
                <th>Status</th>
                <th>Progress</th>
                <th>Frames</th>
                <th>Detections</th>
                <th>Unique Tracks</th>
                <th>Error</th>
              </tr>
            </thead>
            <tbody>
              {jobs.map((j: any) => (
                <tr key={j.id}>
                  <td>{j.video_title}</td>
                  <td><StatusBadge value={j.status} /></td>
                  <td>{j.progress_pct}%</td>
                  <td>{j.frames_processed} / {j.total_frames}</td>
                  <td>{j.vehicles_detected_count}</td>
                  <td>{j.unique_tracks_count}</td>
                  <td style={{ color: "var(--accent-crimson)", fontSize: "0.8rem" }}>{j.error_message || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
