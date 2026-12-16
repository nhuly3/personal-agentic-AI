import argparse
import json
from pathlib import Path
from daily_agent import make_brief, format_brief
from career_agent import load_profile, load_opportunities, match_opportunities, assess, generate_question, evaluate_answer, format_report
from memory import Memory

def main():
    parser = argparse.ArgumentParser(description="CMPE 256 AI coworker prototype")
    sub = parser.add_subparsers(dest="command", required=True)
    daily = sub.add_parser("daily"); daily.add_argument("--interest", default="machine learning, data engineering, agents"); daily.add_argument("--offline", action="store_true")
    coach = sub.add_parser("coach"); coach.add_argument("--interactive", action="store_true"); coach.add_argument("--offline", action="store_true")
    assess_cmd = sub.add_parser("assess"); assess_cmd.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    memory = Memory()
    if args.command == "daily":
        brief = make_brief(args.interest, args.offline); print(format_brief(brief)); memory.record_brief(brief)
    else:
        profile = load_profile(); matches = match_opportunities(profile, load_opportunities()); target = matches[0]; report = assess(profile, target)
        print(format_report(profile, target, report)); print("\nRecommended opportunities:")
        for item in matches: print(f"- {item['title']}: {item['match_percent']}% match; gaps: {', '.join(item['gaps']) or 'none'}")
        question = generate_question(report); print(f"\nPractice question ({question['focus']}):\n{question['prompt']}")
        if args.command == "coach" and args.interactive:
            answer = input("\nYour answer (or press Enter to skip): ").strip()
            if answer:
                result = evaluate_answer(answer, report); print(f"\nScore: {result['score']}/100\n{result['feedback']}"); report["answer_evaluation"] = result
        memory.record_session(report)
        if args.command == "assess": print("\nAssessment JSON:\n" + json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
