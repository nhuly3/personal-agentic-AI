import json
import tempfile
import unittest
from pathlib import Path
from daily_agent import rank, make_brief
from career_agent import assess, generate_question, evaluate_answer
from memory import Memory

class AgentTests(unittest.TestCase):
    def test_daily_returns_three(self):
        self.assertEqual(len(make_brief(offline=True)["articles"]), 3)

    def test_rank_prefers_interest(self):
        articles = [{"title": "SQL streaming", "source": "A", "date": "2026-12-14", "summary": "data engineering", "tags": []}, {"title": "Poetry", "source": "B", "date": "2026-12-14", "summary": "", "tags": []}]
        self.assertEqual(rank(articles, "data engineering")[0]["title"], "SQL streaming")

    def test_readiness_and_answer(self):
        profile = {"skills": ["Python"]}; opportunity = {"title": "role", "skills": ["Python", "testing"]}
        report = assess(profile, opportunity); self.assertEqual(report["readiness"], 50)
        question = generate_question(report); self.assertIn("testing", question["prompt"])
        result = evaluate_answer("First I write a unit test, then validate metrics and handle failure retries.", report)
        self.assertGreaterEqual(result["score"], 75)

    def test_memory_persists(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"; memory = Memory(path); memory.record_session({"readiness": 50})
            self.assertEqual(json.loads(path.read_text())["sessions"][0]["readiness"], 50)

if __name__ == "__main__":
    unittest.main()
