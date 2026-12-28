import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def run_step(filename):
    script = SRC / filename

    print(f"\nStarting: {filename}")

    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT
    )

    if result.returncode != 0:
        print(f"ERROR: {filename} failed.")
        return False

    print(f"SUCCESS: {filename}")
    return True


def main():
    print("FOOTBALL INSIDE FR")
    print("Starting automation pipeline...")

    steps = [
        "pipeline.py",
        "research.py",
        "verify_news.py"
    ]

    for step in steps:
        if not run_step(step):
            print("Pipeline stopped because of an error.")
            return

    print("\nPipeline completed.")
    print("News still requires human verification.")
    print("No video has been published.")


if __name__ == "__main__":
    main()