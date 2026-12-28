
import json
from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "production_workflow.json"


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def create_daily_plan(config):
    strategy = config["daily_production"]
    content_types = config["content_strategy"]["content_types"]

    plan = {
        "date": datetime.now(timezone.utc).date().isoformat(),
        "channel": "FOOTBALL INSIDE FR",
        "minimum_videos": strategy["minimum_videos"],
        "target_videos": strategy["target_videos"],
        "content_distribution": content_types,
        "approval_required": config["publishing"]["approval_required"],
        "status": "waiting_for_production"
    }

    return plan


def main():
    config = load_config()
    plan = create_daily_plan(config)

    output_dir = ROOT / "output" / "plans"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "daily_plan.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(plan, file, ensure_ascii=False, indent=2)

    print("FOOTBALL INSIDE FR production engine initialized.")
    print(f"Daily target: {plan['target_videos']} videos")
    print(f"Plan saved to: {output_file}")


if __name__ == "__main__":
    main()
