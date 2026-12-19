#!/usr/bin/env python3
"""GEO verification scorecard: record and summarize AI-visibility checks.

Implements the biweekly scorecard from templates/verification-scorecard.md:
5 questions x 5 platforms, each cell scored 0-3
(0 = not mentioned, 1 = mentioned without citation,
 2 = cited as a candidate, 3 = explicitly recommended).

No third-party dependencies; Python 3.8+ standard library only.

Usage:
    # Create a blank round (5 questions x 5 platforms) in a CSV file
    python3 scorecard.py init scores.csv --date 2026-01-05 \
        --question "Which driving school in Springfield is good?" \
        --question "Where can I learn to drive near downtown?" \
        --question "Reliable driving schools in Springfield" \
        --question "How to choose a driving school nearby" \
        --question "Recommended driving schools in Springfield"

    # Fill in one cell after checking a platform
    python3 scorecard.py add scores.csv --date 2026-01-05 \
        --question "Which driving school in Springfield is good?" \
        --platform Doubao --score 2 --source "https://example.com/article"

    # Summarize: per-round totals, per-platform and per-question averages,
    # and the change versus the previous round
    python3 scorecard.py report scores.csv
"""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import date

DEFAULT_PLATFORMS = ["Doubao", "DeepSeek", "Qianwen", "BaiduAI", "Yuanbao"]
FIELDS = ["date", "question", "platform", "score", "source_url", "note"]
SCORE_MEANINGS = {
    0: "not mentioned",
    1: "mentioned, no citation",
    2: "cited as a candidate",
    3: "explicitly recommended",
}


def read_rows(path):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))
    except FileNotFoundError:
        return []


def write_rows(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in FIELDS})


def parse_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        sys.exit(f"error: --date must be YYYY-MM-DD, got {text!r}")


def cmd_init(args):
    parse_date(args.date)
    rows = read_rows(args.file)
    existing = {(r["date"], r["question"], r["platform"]) for r in rows}
    platforms = args.platform or DEFAULT_PLATFORMS
    added = 0
    for question in args.question:
        for platform in platforms:
            key = (args.date, question, platform)
            if key in existing:
                continue
            rows.append({
                "date": args.date, "question": question,
                "platform": platform, "score": "",
                "source_url": "", "note": "",
            })
            added += 1
    rows.sort(key=lambda r: (r["date"], r["question"], r["platform"]))
    write_rows(args.file, rows)
    print(f"init: added {added} blank cells for {args.date} "
          f"({len(args.question)} questions x {len(platforms)} platforms) "
          f"-> {args.file}")


def cmd_add(args):
    parse_date(args.date)
    if args.score not in SCORE_MEANINGS:
        sys.exit("error: --score must be 0, 1, 2 or 3 "
                 f"({'; '.join(f'{k}={v}' for k, v in SCORE_MEANINGS.items())})")
    rows = read_rows(args.file)
    for row in rows:
        if (row["date"], row["question"], row["platform"]) == \
                (args.date, args.question, args.platform):
            row["score"] = str(args.score)
            if args.source:
                row["source_url"] = args.source
            if args.note:
                row["note"] = args.note
            write_rows(args.file, rows)
            print(f"add: {args.date} | {args.platform} | score {args.score} "
                  f"({SCORE_MEANINGS[args.score]}) | {args.question}")
            return
    sys.exit("error: no matching blank cell; run `init` for this date first, "
             "and check the question/platform spelling matches exactly")


def scored(rows):
    out = []
    for row in rows:
        raw = (row.get("score") or "").strip()
        if raw == "":
            continue
        try:
            value = int(raw)
        except ValueError:
            sys.exit(f"error: invalid score {raw!r} in row {row}")
        if value not in SCORE_MEANINGS:
            sys.exit(f"error: score out of range 0-3 in row {row}")
        out.append((row, value))
    return out


def cmd_report(args):
    rows = read_rows(args.file)
    if not rows:
        sys.exit(f"error: {args.file} is empty or missing; run `init` first")
    cells = scored(rows)
    blank = len(rows) - len(cells)
    if not cells:
        sys.exit("error: no scored cells yet; fill scores with `add` first")

    by_round = defaultdict(list)
    by_platform = defaultdict(list)
    by_question = defaultdict(list)
    for row, value in cells:
        by_round[row["date"]].append(value)
        by_platform[row["platform"]].append(value)
        by_question[row["question"]].append(value)

    rounds = sorted(by_round)
    print(f"Scorecard report: {args.file}")
    print(f"Rounds: {len(rounds)} | scored cells: {len(cells)}"
          + (f" | blank cells: {blank}" if blank else ""))
    print()
    print("Per round (total / max, average, mentioned>=1, cited>=2, "
          "recommended=3):")
    prev_total = None
    for rnd in rounds:
        values = by_round[rnd]
        total, maximum = sum(values), 3 * len(values)
        delta = "" if prev_total is None else f"  ({total - prev_total:+d} vs prev)"
        print(f"  {rnd}: {total}/{maximum}  avg {total / len(values):.2f}  "
              f"mentioned {sum(v >= 1 for v in values)}/{len(values)}  "
              f"cited {sum(v >= 2 for v in values)}/{len(values)}  "
              f"recommended {sum(v == 3 for v in values)}/{len(values)}{delta}")
        prev_total = total

    print()
    print("Per platform (all rounds):")
    for platform in sorted(by_platform,
                           key=lambda p: -sum(by_platform[p]) / len(by_platform[p])):
        values = by_platform[platform]
        print(f"  {platform:<10} avg {sum(values) / len(values):.2f}  "
              f"over {len(values)} cells")

    print()
    print("Per question (all rounds):")
    for question in sorted(by_question,
                           key=lambda q: -sum(by_question[q]) / len(by_question[q])):
        values = by_question[question]
        print(f"  avg {sum(values) / len(values):.2f}  "
              f"over {len(values)} cells  {question}")

    first, last = parse_date(rounds[0]), parse_date(rounds[-1])
    weeks = (last - first).days / 7
    print()
    print(f"Span: {rounds[0]} -> {rounds[-1]} ({weeks:.1f} weeks). "
          "First citations typically appear around week 8-12; "
          "all-zero rounds in the first 4 weeks are normal lag, "
          "not proof the work failed.")


def main():
    parser = argparse.ArgumentParser(
        description="Record and summarize GEO verification scores "
                    "(5 questions x 5 platforms, 0-3 per cell).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="create a blank round in the CSV")
    p_init.add_argument("file")
    p_init.add_argument("--date", required=True, help="round date, YYYY-MM-DD")
    p_init.add_argument("--question", action="append", required=True,
                        help="repeat once per question (5 recommended)")
    p_init.add_argument("--platform", action="append",
                        help="repeat to override the default platform list")
    p_init.set_defaults(func=cmd_init)

    p_add = sub.add_parser("add", help="fill in one scored cell")
    p_add.add_argument("file")
    p_add.add_argument("--date", required=True)
    p_add.add_argument("--question", required=True)
    p_add.add_argument("--platform", required=True)
    p_add.add_argument("--score", required=True, type=int, choices=[0, 1, 2, 3])
    p_add.add_argument("--source", default="",
                       help="URL the platform cited, if any")
    p_add.add_argument("--note", default="")
    p_add.set_defaults(func=cmd_add)

    p_report = sub.add_parser("report", help="summarize the CSV")
    p_report.add_argument("file")
    p_report.set_defaults(func=cmd_report)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
