"""Run the auth-log pipeline in order: profile -> clean -> aggregate.

Stops at the first failing step and reports which step failed.
Usage: python run_pipeline.py
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# (script, output file it must produce)
STEPS = [
    ("profile.py", None),
    ("clean.py", BASE_DIR / "data" / "auth_cleaned.csv"),
    ("aggregate.py", BASE_DIR / "data" / "dataset_hourly.csv"),
]


def run_step(script: str, expected_output: Path | None) -> bool:
    print(f"\n=== {script} ===")
    result = subprocess.run([sys.executable, str(BASE_DIR / script)], cwd=BASE_DIR)

    if result.returncode != 0:
        print(f"[FAIL] {script} exited with code {result.returncode}")
        return False

    if expected_output is not None and not expected_output.exists():
        print(f"[FAIL] {script} finished but {expected_output.name} was not created")
        return False

    print(f"[OK] {script}")
    return True


def main() -> int:
    for script, output in STEPS:
        if not run_step(script, output):
            print("\nPipeline stopped. Fix the step above and run again.")
            return 1

    print("\nPipeline finished successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())