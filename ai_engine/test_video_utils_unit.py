"""Unit tests for synthetic traffic video generator."""
from pathlib import Path

from ai_engine.video_utils import generate_synthetic_traffic_video


def test_generate_synthetic_traffic_video_creates_file(tmp_path: Path):
    out_path = tmp_path / "synthetic.mp4"
    result = generate_synthetic_traffic_video(str(out_path), num_frames=5, fps=5)
    assert Path(result).exists()
    assert Path(result).stat().st_size > 0
