import json
import re
from pathlib import Path

def load_profile(path="data/learner_profile.json"):
    return json.loads(Path(path).read_text())

def load_opportunities(path="data/opportunities.json"):
    return json.loads(Path(path).read_text())

def match_opportunities(profile, opportunities):
    skills = {s.lower() for s in profile["skills"]}
    results = []
    for opportunity in opportunities:
        required = {s.lower() for s in opportunity["skills"]}
        overlap = skills & required
        results.append({**opportunity, "match_percent": round(100 * len(overlap) / max(1, len(required))), "matched_skills": sorted(overlap), "gaps": sorted(required - skills)})
    return sorted(results, key=lambda x: x["match_percent"], reverse=True)

def assess(profile, opportunity):
    required = {s.lower() for s in opportunity["skills"]}
    present = {s.lower() for s in profile["skills"]}
    score = round(100 * len(required & present) / max(1, len(required)))
    return {"target": opportunity["title"], "readiness": score, "strengths": sorted(required & present), "gaps": sorted(required - present), "next_actions": [f"Complete one portfolio task demonstrating {gap}." for gap in sorted(required - present)[:3]]}

def generate_question(assessment):
    gaps = assessment["gaps"]
    focus = gaps[0] if gaps else "system design"
    return {"type": "technical", "focus": focus, "prompt": f"Explain how you would design and test a production data/ML workflow involving {focus}. Include assumptions, failure cases, and at least two evaluation metrics."}

def evaluate_answer(answer, assessment):
    text = answer.lower()
    criteria = {"clarity": any(x in text for x in ["first", "then", "because", "assumption"]), "testing": any(x in text for x in ["test", "validation", "hold-out", "unit"]), "failure_awareness": any(x in text for x in ["failure", "drift", "duplicate", "leakage", "retry"]), "metrics": any(x in text for x in ["precision", "recall", "f1", "latency", "accuracy", "rmse", "metric"])}
    score = round(100 * sum(criteria.values()) / len(criteria))
    feedback = "Strong answer: it covers the core rubric." if score >= 75 else "Add explicit assumptions, tests, failure handling, and measurable metrics."
    return {"score": score, "criteria": criteria, "feedback": feedback, "gap_focus": assessment["gaps"][:2]}

def format_report(profile, opportunity, assessment):
    return "\n".join([f"CAREER READINESS REPORT — {opportunity['title']}", f"Readiness: {assessment['readiness']}/100", f"Strengths: {', '.join(assessment['strengths']) or 'Build evidence through a project'}", f"Gaps: {', '.join(assessment['gaps']) or 'No required-skill gaps detected'}", "Next actions:"] + [f"- {x}" for x in assessment["next_actions"]])
