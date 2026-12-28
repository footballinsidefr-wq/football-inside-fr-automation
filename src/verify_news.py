
import json
import re
import urllib.request
import urllib.error
from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


ROOT = Path(__file__).resolve().parent.parent

NEWS_FILE = ROOT / "output" / "research" / "football_news.json"
REPORT_FILE = ROOT / "output" / "verification" / "verification_report.json"

TIMEOUT = 15


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metadata = {}
        self.canonical = None
        self.jsonld = []
        self.in_jsonld = False
        self.jsonld_text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag == "meta":
            key = attrs.get("property") or attrs.get("name")
            value = attrs.get("content")

            if key and value:
                self.metadata[key.lower()] = value.strip()

        elif tag == "link":
            if "canonical" in attrs.get("rel", "").lower():
                self.canonical = attrs.get("href")

        elif tag == "script":
            if "ld+json" in attrs.get("type", "").lower():
                self.in_jsonld = True
                self.jsonld_text = []

    def handle_data(self, data):
        if self.in_jsonld:
            self.jsonld_text.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.in_jsonld:
            content = "".join(self.jsonld_text)

            try:
                self.jsonld.append(json.loads(content))
            except json.JSONDecodeError:
                pass

            self.in_jsonld = False


def find_date(data):
    if isinstance(data, dict):
        for key in ("datePublished", "dateCreated"):
            value = data.get(key)
            if isinstance(value, str):
                return value

        for value in data.values():
            result = find_date(value)
            if result:
                return result

    elif isinstance(data, list):
        for item in data:
            result = find_date(item)
            if result:
                return result

    return None


def normalize_date(value):
    if not value:
        return None

    try:
        date = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)

        return date.astimezone(timezone.utc).isoformat()

    except (ValueError, TypeError):
        try:
            date = parsedate_to_datetime(value)
            return date.astimezone(timezone.utc).isoformat()
        except (ValueError, TypeError):
            return None


def inspect_article(article):
    url = article.get("link") or article.get("url")

    result = {
        "title": article.get("title", "No title"),
        "source": article.get("source", "Unknown"),
        "original_url": url,
        "final_url": None,
        "page_accessible": False,
        "page_title": None,
        "published_date": None,
        "technical_status": "needs_review",
        "verification_status": "needs_independent_fact_check"
    }

    if not url or not url.startswith(("http://", "https://")):
        result["technical_status"] = "invalid_or_missing_url"
        return result

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; FootballInsideFR/1.0)"
        }
    )

    try:
        with urllib.request.urlopen(
            request, timeout=TIMEOUT
        ) as response:
            result["final_url"] = response.geturl()

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "html" not in content_type:
                result["technical_status"] = "not_html"
                return result

            html = response.read(150000).decode(
                "utf-8", errors="replace"
            )

        parser = PageParser()
        parser.feed(html)

        metadata = parser.metadata

        result["page_accessible"] = True

        result["page_title"] = (
            metadata.get("og:title")
            or metadata.get("twitter:title")
        )

        date_value = (
            metadata.get("article:published_time")
            or metadata.get("datepublished")
            or metadata.get("pubdate")
            or metadata.get("date")
        )

        if not date_value:
            for item in parser.jsonld:
                date_value = find_date(item)
                if date_value:
                    break

        result["published_date"] = normalize_date(date_value)

        if result["published_date"]:
            result["technical_status"] = "page_and_date_found"
        else:
            result["technical_status"] = "page_accessible_date_missing"

        if parser.canonical:
            result["canonical_url"] = parser.canonical

    except urllib.error.HTTPError as error:
        result["technical_status"] = f"http_error_{error.code}"

    except Exception as error:
        result["technical_status"] = (
            "access_error: " + type(error).__name__
        )

    return result


def main():
    if not NEWS_FILE.exists():
        print("ERROR: News file not found.")
        print("Run research.py first.")
        return

    with NEWS_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    articles = data.get("articles", [])

    print("FOOTBALL INSIDE FR - NEWS AUDIT")
    print("Total articles:", len(articles))

    results = []

    for index, article in enumerate(articles, start=1):
        print(f"\nChecking article {index}/{len(articles)}")

        result = inspect_article(article)
        results.append(result)

        print("Title:", result["title"])
        print("Source:", result["source"])
        print("Technical status:", result["technical_status"])
        print("Published:", result["published_date"])

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "channel": "FOOTBALL INSIDE FR",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_articles": len(results),
        "articles": results,
        "important_note": (
            "Page access and publication date checks are not "
            "independent fact verification. Every article still "
            "requires independent source checking and human approval."
        )
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)

    print("\nAudit completed.")
    print("Report saved to:", REPORT_FILE)
    print("No article has been fact-verified or approved automatically.")


if __name__ == "__main__":
    main()
