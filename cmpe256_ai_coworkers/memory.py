import json
from pathlib import Path


class Memory:
    def __init__(self, path="memory.json"):
        self.path = Path(path)
        self.data = {"read_articles": [], "sessions": [], "skills": {}, "briefs": []}
        if self.path.exists():
            self.data.update(json.loads(self.path.read_text()))

    def save(self):
        self.path.write_text(json.dumps(self.data, indent=2))

    def record_brief(self, brief):
        self.data["briefs"].append({"date": brief["date"], "articles": [a["title"] for a in brief["articles"]]})
        for article in brief["articles"]:
            if article["title"] not in self.data["read_articles"]:
                self.data["read_articles"].append(article["title"])
        self.save()

    def record_session(self, session):
        self.data["sessions"].append(session)
        self.save()
