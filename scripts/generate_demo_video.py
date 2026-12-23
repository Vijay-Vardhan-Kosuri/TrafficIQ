"""Generate a sample traffic video file for local demonstration and manual upload."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ai_engine.video_utils import generate_synthetic_traffic_video


if __name__ == "__main__":
    out = ROOT / "scripts" / "sample_traffic_demo.avi"
    generate_synthetic_traffic_video(str(out), num_frames=60, vehicle_count=7)
    print(f"Generated sample video at: {out}")
