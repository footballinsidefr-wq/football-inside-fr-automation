
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "output" / "research"


def fetch_football_news():
    query = urllib.parse.quote("football France OR Ligue 1 OR Champions League")

    url = (
        "https://news.google.com/rss/search?q="
        + query
        + "&hl=fr&gl=FR&ceid=FR:fr"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "FOOTBALL-INSIDE-FR/1.0"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = response.read()

    root = ET.fromstring(data)
    articles = []

    for item in root.findall(".//item")[:20]:
        articles.append({
            "title": item.findtext("title", ""),
            "link": item.findtext("link", ""),
            "published": item.findtext("pubDate", ""),
            "source": item.findtext("source", ""),
            "status": "needs_verification"
        })

    return articles


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    try:
        articles = fetch_football_news()

        result = {
            "channel": "FOOTBALL INSIDE FR",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_articles": len(articles),
            "articles": articles
        }

        output_file = OUTPUT_DIR / "football_news.json"

        with output_file.open("w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=2)

        print(f"Collected {len(articles)} football news articles.")
        print("All articles require verification.")

    except Exception as error:
        print(f"Research error: {error}")
        raise


if __name__ == "__main__":
    main()
