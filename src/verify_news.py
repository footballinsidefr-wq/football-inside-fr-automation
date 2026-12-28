import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
NEWS_FILE = ROOT / "output" / "research" / "football_news.json"


def main():
    if not NEWS_FILE.exists():
        print("ERROR: News file not found.")
        print("Run research.py first.")
        return

    with NEWS_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    articles = data.get("articles", [])

    print("FOOTBALL INSIDE FR - NEWS CHECK")
    print("Total articles:", len(articles))

    for index, article in enumerate(articles, start=1):
        print(f"\n{index}. {article.get('title', 'No title')}")
        print("Source:", article.get("source", "Unknown"))
        print("Status:", article.get("status", "needs_verification"))

    print("\nVerification report completed.")
    print("No article has been approved automatically.")


if __name__ == "__main__":
    main()