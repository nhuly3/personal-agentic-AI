# CMPE 256 — AI Coworkers for Learning and Career Readiness

This project implements two practical agents:

1. **DailyTechUpgradeAgent** — discovers and ranks three recent technical articles, creates a 15–20 minute learning brief, and records what the learner has studied.
2. **NextLevelPersonalCoachForCareerLevel** — matches opportunities to the learner profile, diagnoses readiness, generates technical practice, and evaluates interactive answers.

The prototype is intentionally reproducible. It uses public RSS feeds when available and falls back to bundled demonstration articles when a network or feed is unavailable. No secret key is required.

## Agent goals and expected outcomes

### DailyTechUpgradeAgent

The goal is to build a daily learning habit around authoritative engineering and research sources. The output contains exactly three recommendations, titles, dates, source names, URLs, technical summaries, takeaways, estimated reading time, and a connection to the learner's goals.

### NextLevelPersonalCoachForCareerLevel

The goal is to move from broad learning to measurable career readiness. The coach compares the learner profile with opportunity requirements, identifies strengths and gaps, creates questions or coding exercises, grades answers against a rubric, and saves progress for the next session.

## Architecture

```mermaid
flowchart TD
    P[learner_profile.json] --> G[Agent orchestrator]
    F[official RSS feeds] --> D[discovery and validation]
    D --> R[ranking and diversity]
    R --> B[Daily learning brief]
    B --> M[(memory.json)]
    O[opportunities.json] --> C[career coach]
    P --> C
    C --> A[readiness assessment]
    A --> Q[questions and exercises]
    Q --> E[answer evaluation]
    E --> M
    M --> T[progress and next actions]
```

### Data sources and tools

- Official RSS/Atom feeds from OpenAI, Anthropic, AWS, Google Cloud, Microsoft, IBM, LangChain/LangGraph, IEEE Spectrum, ACM, and Google Research.
- Python standard library (`urllib`, `xml.etree`, `argparse`, `json`, `re`) for portability.
- Optional LLM adapter can be added at `summarizer.py`; the default summarizer is extractive and transparent.
- Local JSON memory makes personalization inspectable and easy to reset.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 main.py daily --offline
python3 main.py coach --offline
python3 main.py assess --offline
python3 -m unittest discover -v
```

For live sources, omit `--offline`:

```bash
python3 main.py daily --interest "machine learning, data engineering, agents"
```

The coach can be used interactively:

```bash
python3 main.py coach --interactive --offline
```

## Sample outputs

### Daily technical brief

```text
DAILY TECHNICAL LEARNING BRIEF — 20 minutes
1. Building reliable agent workflows (OpenAI) — 7 min
   Insight: production agents need explicit tools, state, retries, and evaluation.
   Takeaway: make every tool call observable and test failure paths.
2. Evaluating retrieval-augmented generation (Google Research) — 6 min
   Insight: retrieval quality and answer faithfulness are separate measurements.
   Takeaway: evaluate retrieval recall before tuning generation.
3. Streaming data quality patterns (AWS) — 7 min
   Insight: late events and duplicate delivery require watermarks and idempotency.
   Takeaway: design the data contract before selecting the window function.
```

### Career coaching session

```text
Target: ML/data engineering internship
Readiness: 68/100
Strengths: Python, SQL, supervised learning
Gaps: testing data pipelines, model evaluation under leakage, cloud deployment
Next challenge: explain how you would build a leakage-safe validation pipeline.
Feedback: mention train-only preprocessing, stratification, a hold-out set, and
metrics beyond accuracy.
```

## Evaluation

The prototype measures effectiveness in four ways:

- **Source quality:** percentage of recommendations from approved domains; target ≥ 90%.
- **Freshness and diversity:** publication date, duplicate rate, and source diversity across the top three.
- **Personalization:** overlap between article tags/opportunity skills and the learner's declared goals; reviewed in the generated JSON.
- **Learning progress:** pre/post quiz score, completed briefs, identified gaps closed, and readiness score trend.

For a stronger research evaluation, run ten daily briefs and manually label relevance, authority, and usefulness on a 1–5 scale. Compare the baseline ranker with an LLM ranker while keeping the same candidate set.

## Responsible design

The agents do not claim that a recommendation guarantees employment. Opportunity data is a small demonstration catalog, not a live job board. The coach identifies gaps and suggests practice; it does not make admissions, hiring, or financial decisions.

## Files

- `main.py` — command-line entry point and orchestration.
- `daily_agent.py` — feed discovery, ranking, summaries, and brief generation.
- `career_agent.py` — opportunity matching, readiness scoring, question generation, and answer feedback.
- `memory.py` — persistent learner state.
- `data/` — learner profile, opportunities, and offline articles.
- `tests/` — unit tests for ranking, scoring, and persistence.
