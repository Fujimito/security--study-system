"""コマンドラインから1件採点する。

    python -m seculearn.cli lessons/1-1-sqli --submission lessons/1-1-sqli/solution/app.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .grading import grade
from .lesson import load_lesson
from .runners import DockerNotAvailable, get_runner

BADGE = {"common": "🔴 頻出", "medium": "🟡 中", "rare": "⚪ 稀"}


def format_result(result, lesson) -> str:
    lines = []
    lines.append("=" * 68)
    lines.append(f"レッスン {lesson.id}: {lesson.title}"
                 f"  [{BADGE.get(lesson.meta.get('frequency'), '-')}]")
    lines.append("=" * 68)

    if result.error:
        lines.append("")
        lines.append("採点を実行できませんでした:")
        lines.append(f"  {result.error}")
        return "\n".join(lines)

    for req in result.requirements:
        mark = "PASS" if req.passed else "FAIL"
        lines.append("")
        lines.append(f"[{mark}] {req.code}: {req.title}")
        for check in req.checks:
            if check.passed:
                lines.append(f"    ok    {check.id}")
            else:
                lines.append(f"    NG    {check.id}  — {check.description}")
        for check in req.failures:
            lines.append("")
            lines.append(f"  ── {check.id} ──")
            for line in check.detail.splitlines():
                lines.append(f"  {line}")

    lines.append("")
    lines.append("-" * 68)
    lines.append("総合判定: " + ("合格" if result.passed else "不合格"))
    if not result.passed:
        failed = [r.code for r in result.requirements if not r.passed]
        lines.append("未達の要件: " + ", ".join(failed))
    lines.append("-" * 68)
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="SecuLearn 採点エンジン")
    parser.add_argument("lesson", type=Path, help="レッスンディレクトリ")
    parser.add_argument(
        "--submission", type=Path,
        help="提出コード。省略時は starter/ を採点する",
    )
    parser.add_argument(
        "--runner", default="auto", choices=["auto", "docker", "local"],
        help="演習環境の実行方式（既定: auto）",
    )
    args = parser.parse_args(argv)

    lesson = load_lesson(args.lesson)
    code = (
        args.submission.read_text(encoding="utf-8")
        if args.submission
        else lesson.starter_code()
    )

    try:
        runner = get_runner(args.runner)
    except DockerNotAvailable as exc:
        print(exc, file=sys.stderr)
        return 2
    if runner.name == "local":
        print(
            "警告: 隔離なしのローカル実行です。提出コードはこのマシン上で"
            "そのまま動きます。開発機での検証専用にしてください。\n",
            file=sys.stderr,
        )

    result = grade(lesson, code, runner)
    print(format_result(result, lesson))
    return 0 if result.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
