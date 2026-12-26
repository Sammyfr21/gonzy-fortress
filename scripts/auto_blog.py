"""Adds short, credited summaries of new articles from trusted feeds to posts.json.

Settings are in blog-sources.json. Uses only the Python standard library.
"""
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts.json"
SETTINGS = ROOT / "blog-sources.json"
# Remembers every article already used, so one deleted in the admin panel is not posted again.
SEEN = ROOT / "scripts" / "auto-blog-seen.json"
SEEN_LIMIT = 2000
MAX_WORDS = 60
MIN_SUMMARY = 60
ATOM = "{http://www.w3.org/2005/Atom}"
BOILERPLATE = re.compile(
    r"(The post .{0,400}? appeared first on .*|.{0,300}originally (handwritten|published) .*)$", re.S
)


def clean(text):
    text = re.sub(r"<(figure|script|style)\b.*?</\1>", " ", text or "", flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*(\[(\.\.\.|…)\]|\[&hellip;\])", "", text)
    return re.sub(r"\s+([.,;:!?])", r"\1", text).strip()


def summarise(text):
    text = BOILERPLATE.sub("", clean(text)).strip()
    words = text.split()
    complete = re.search(r"[.!?][\"'”’)]?$", text)
    if len(words) <= MAX_WORDS and complete:
        return text
    text = " ".join(words[:MAX_WORDS])
    ends = [m.end() for m in re.finditer(r"[.!?][\"'”’)]?(?=\s|$)", text)]
    if ends and ends[-1] >= MIN_SUMMARY:
        return text[: ends[-1]]
    if len(words) > MAX_WORDS:
        return text.rstrip(" ,;:-") + "…"
    if len(text) > 200:
        return text.rsplit(" ", 1)[0].rstrip(" ,;:-") + "…"
    return text + "."


def parse_date(value):
    value = (value or "").strip()
    try:
        date = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            date = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return date if date.tzinfo else date.replace(tzinfo=timezone.utc)


def parse_feed(data):
    root = ET.fromstring(data)
    for item in root.iter("item"):
        yield {
            "title": clean(item.findtext("title")),
            "url": (item.findtext("link") or "").strip(),
            "date": parse_date(item.findtext("pubDate")),
            "summary": summarise(item.findtext("description")),
        }
    for entry in root.iter(ATOM + "entry"):
        links = [l for l in entry.findall(ATOM + "link") if l.get("rel", "alternate") == "alternate"]
        yield {
            "title": clean(entry.findtext(ATOM + "title")),
            "url": links[0].get("href", "") if links else "",
            "date": parse_date(entry.findtext(ATOM + "published") or entry.findtext(ATOM + "updated")),
            "summary": summarise(entry.findtext(ATOM + "summary") or entry.findtext(ATOM + "content")),
        }


def fetch(url):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (compatible; GonzyFortressBlog/1.0)"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read(10_000_000)


def word_pattern(words):
    return re.compile(r"(?<!\w)(" + "|".join(re.escape(w) for w in words) + r")(?!\w)", re.I)


def title_key(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def find_candidates(settings, seen, titles, now):
    """Returns {category: [article, ...]} with the newest first, and how many feeds could be read."""
    skip = word_pattern(settings["skipWords"])
    oldest = now - timedelta(days=settings["maxAgeDays"])
    feeds, result = {}, {}
    for category in settings["categories"]:
        wanted = word_pattern(category["keywords"])
        found = []
        for source in category["sources"]:
            url = source["url"]
            if url not in feeds:
                try:
                    feeds[url] = list(parse_feed(fetch(url)))
                except Exception as error:
                    print(f"Skipped {source['name']}: {error}")
                    feeds[url] = None
            for item in feeds[url] or []:
                text = item["title"] + " " + item["summary"]
                if (
                    item["title"]
                    and re.match(r"https?://", item["url"])
                    and item["date"]
                    and oldest <= item["date"] <= now + timedelta(hours=1)
                    and len(item["summary"]) >= MIN_SUMMARY
                    and item["url"] not in seen
                    and title_key(item["title"]) not in titles
                    and wanted.search(text)
                    and not skip.search(text)
                ):
                    found.append({**item, "source": source["name"]})
        found.sort(key=lambda item: item["date"], reverse=True)
        result[category["name"]] = found
    return result, sum(items is not None for items in feeds.values())


def choose(candidates, posts, count):
    """Takes one article per category, starting with those that have waited longest."""
    auto = [p for p in posts if p.get("source")]

    def wait(name):
        return next((i for i, p in enumerate(auto) if p["cat"] == name), len(auto) + 1)

    recent_sources = [p["source"]["name"] for p in auto[:6]]
    picked, urls = [], set()
    for name in sorted(candidates, key=wait, reverse=True):
        options = [item for item in candidates[name] if item["url"] not in urls]
        if not options:
            continue
        item = min(options, key=lambda i: recent_sources.count(i["source"]))
        urls.add(item["url"])
        picked.append((name, item))
        if len(picked) == count:
            break
    return picked


def make_post(category, item, ids):
    base = "news-" + (title_key(item["title"])[:50].strip("-") or "article")
    post_id, n = base, 2
    while post_id in ids:
        post_id, n = f"{base}-{n}", n + 1
    ids.add(post_id)
    return {
        "id": post_id,
        "title": item["title"],
        "date": item["date"].astimezone(timezone.utc).strftime("%Y-%m-%d"),
        "cat": category,
        "cover": "",
        "excerpt": item["summary"],
        "body": [item["summary"]],
        "source": {"name": item["source"], "url": item["url"]},
    }


def main():
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    posts = json.loads(POSTS.read_text(encoding="utf-8"))
    seen = json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else []

    titles = {title_key(p["title"]) for p in posts}
    candidates, readable = find_candidates(settings, set(seen), titles, datetime.now(timezone.utc))
    if not readable:
        sys.exit("None of the sources could be read.")

    ids = {p["id"] for p in posts}
    new = [make_post(name, item, ids) for name, item in choose(candidates, posts, settings["postsPerRun"])]
    if not new:
        print("No new matching articles today.")
        return

    kept, auto_count = [], 0
    for post in new + posts:
        if post.get("source"):
            auto_count += 1
            if auto_count > settings["maxAutoPosts"]:
                continue
        kept.append(post)

    seen = (seen + [p["source"]["url"] for p in new])[-SEEN_LIMIT:]
    POSTS.write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
    SEEN.write_text(json.dumps(seen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for post in new:
        print(f"Added [{post['cat']}] {post['title']} ({post['source']['name']})")


if __name__ == "__main__":
    main()
