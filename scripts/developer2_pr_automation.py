"""Developer 2 PR automation runner for TrafficIQ (even PRs 002-120)."""
from pathlib import Path
import sys

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from pr_automation_core import run_pr_automation  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(
        run_pr_automation(
            developer=2,
            name_env="DEV2_GIT_NAME",
            email_env="DEV2_GIT_EMAIL",
            token_env="DEVELOPER_2_GITHUB_TOKEN",
        )
    )
