import datetime as dt
import email.utils
import re
import urllib.request
import xml.etree.ElementTree as ET

FEEDS = {
    "OpenAI": "https://openai.com/blog/rss.xml",
    "Anthropic": "https://www.anthropic.com/rss.xml",
    "AWS": "https://aws.amazon.com/blogs/machine-learning/feed/",
    "Google Research": "https://research.google/blog/rss/",
    "Microsoft Research": "https://www.microsoft.com/en-us/research/feed/",
    "IBM Research": "https://research.ibm.com/blog/rss.xml",
    "LangChain": "https://blog.langchain.dev/rss/",
    "IEEE Spectrum": "https://spectrum.ieee.org/feeds/feed.rss",
}

OFFLINE = [
    {"title": "Building reliable agent workflows", "source": "OpenAI", "date": "2026-12-14", "url": "https://openai.com/research/", "summary": "Reliable agents use explicit tools, state, retries, and evaluation instead of an untested prompt loop.", "tags": ["agents", "evaluation", "python"]},
    {"title": "Evaluating retrieval-augmented generation systems", "source": "Google Research", "date": "2026-12-13", "url": "https://research.google/", "summary": "Retrieval recall, answer faithfulness, and answer usefulness are distinct dimensions and should be measured separately.", "tags": ["rag", "evaluation", "machine learning"]},
    {"title": "Streaming data quality patterns", "source": "AWS", "date": "2026-12-12", "url": "https://aws.amazon.com/blogs/big-data/", "summary": "Late events, duplicate delivery, and changing schemas require watermarks, idempotent writes, and explicit data contracts.", "tags": ["data engineering", "streaming", "cloud"]},
    {"title": "Practical model monitoring for production", "source": "Microsoft Research", "date": "2026-12-11", "url": "https://www.microsoft.com/en-us/research/", "summary": "Monitoring should cover data drift, prediction quality, latency, and operational failures with clear ownership.", "tags": ["mlops", "monitoring", "machine learning"]},
]

def _date(value):
    if not value:
        return dt.date.today().isoformat()
    try:
        return email.utils.parsedate_to_datetime(value).date().isoformat()
    except (TypeError, ValueError):
        return value[:10]

def fetch_feed(source, url, timeout=5):
    request = urllib.request.Request(url, headers={"User-Agent": "CMPE256-LearningAgent/1.0"})
    root = ET.fromstring(urllib.request.urlopen(request, timeout=timeout).read())
    items = []
    for node in root.findall(".//item")[:8] + root.findall(".//{http://www.w3.org/2005/Atom}entry")[:8]:
        def text(names):
            for name in names:
                found = node.find(name)
                if found is not None and found.text:
                    return found.text.strip()
            return ""
        link = text(["link", "{http://www.w3.org/2005/Atom}link"])
        if not link:
            link_node = node.find("{http://www.w3.org/2005/Atom}link")
            link = link_node.attrib.get("href", "") if link_node is not None else ""
        items.append({"title": text(["title", "{http://www.w3.org/2005/Atom}title"]), "source": source, "date": _date(text(["pubDate", "published", "{http://www.w3.org/2005/Atom}published"])), "url": link, "summary": text(["description", "summary", "{http://www.w3.org/2005/Atom}summary"]), "tags": []})
    return [x for x in items if x["title"] and x["url"]]

def discover(offline=False):
    if offline:
        return OFFLINE.copy()
    articles = []
    for source, url in FEEDS.items():
        try:
            articles.extend(fetch_feed(source, url))
        except Exception:
            continue
    return articles or OFFLINE.copy()

def _clean(text):
    return re.sub(r"<[^>]+>|\s+", " ", text or "").strip()

def rank(articles, interests):
    terms = {x.lower() for x in re.split(r"[,; ]+", interests) if x}
    scored = []
    for article in articles:
        blob = (article["title"] + " " + _clean(article["summary"]) + " " + " ".join(article.get("tags", []))).lower()
        score = sum(2 if term in article["title"].lower() else 1 for term in terms if term in blob)
        score += min(2, max(0, (dt.date.today() - dt.date.fromisoformat(article["date"])).days <= 14))
        scored.append((score, article))
    scored.sort(key=lambda pair: (pair[0], pair[1]["date"]), reverse=True)
    selected, sources = [], set()
    for _, article in scored:
        if article["source"] not in sources or len(selected) >= 2:
            selected.append(article); sources.add(article["source"])
        if len(selected) == 3:
            break
    return selected

def make_brief(interests="machine learning, data engineering, agents", offline=False):
    articles = rank(discover(offline), interests)
    minutes = [7, 6, 7]
    for article, reading_minutes in zip(articles, minutes):
        article["summary"] = _clean(article["summary"])[:420]
        article["takeaway"] = "Connect this idea to a small project and write down one testable implementation decision."
        article["reading_minutes"] = reading_minutes
        article["career_connection"] = "Builds practical evidence for software, data, and AI engineering roles."
    return {"date": dt.date.today().isoformat(), "duration_minutes": sum(minutes[:len(articles)]), "interests": interests, "articles": articles}

def format_brief(brief):
    lines = [f"DAILY TECHNICAL LEARNING BRIEF — {brief['duration_minutes']} minutes", ""]
    for i, a in enumerate(brief["articles"], 1):
        lines += [f"{i}. {a['title']} ({a['source']}) — {a['reading_minutes']} min", f"   Date: {a['date']} | URL: {a['url']}", f"   Insight: {a['summary']}", f"   Takeaway: {a['takeaway']}", f"   Career connection: {a['career_connection']}", ""]
    return "\n".join(lines)
