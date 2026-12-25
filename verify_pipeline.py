"""採点エンジンの自己検証（企画書 第10章 段階1）。

各レッスンの samples/expectations.yaml に「わざと不正な提出 → 期待する R1/R2/R3」を
書いておき、実際の採点結果と突き合わせる。

パイプライン（コンテナ起動 → 攻撃再実行 → 採点）が通ることに加えて、
**採点エンジンが落とすべきものを落とすか** を検証するのが主目的。
特に各レッスンの「攻撃は全部防げるが方針が誤り（R1○ R2× R3○）」のケースを
落とせなければ、企画書 方針3（間違った自信を育てない）が達成できていない。

    python verify_pipeline.py [--runner local|docker|auto] [--lesson 2-1-idor]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from seculearn.grading import grade
from seculearn.lesson import discover_lessons, load_lesson
from seculearn.runners import DockerNotAvailable, get_runner

LESSONS_DIR = Path(__file__).parent / "lessons"


def verify_lesson(lesson, runner) -> bool:
    exp_path = lesson.root / "samples" / "expectations.yaml"
    if not exp_path.exists():
        print(f"  （{lesson.id}: expectations.yaml が無いのでスキップ）")
        return True

    if lesson.requires_docker and runner.name == "local":
        print(f"  （{lesson.id}: Docker 専用のためスキップ）")
        return True

    cases = yaml.safe_load(exp_path.read_text(encoding="utf-8")).get("cases", [])
    print(f"\n=== {lesson.id}: {lesson.title} ===")
    all_ok = True

    rows = []
    for case in cases:
        code = (lesson.root / case["file"]).read_text(encoding="utf-8")
        result = grade(lesson, code, runner)

        if result.error:
            print(f"[{case['label']}] 採点エラー: {result.error}")
            all_ok = False
            continue

        actual = {r.code: r.passed for r in result.requirements}
        expected = case["expect"]
        matched = all(actual.get(k) == v for k, v in expected.items())
        all_ok &= matched
        rows.append((case["label"], actual, matched, expected, case.get("note", "")))

    print(f"{'ケース':<22} {'R1':<4} {'R2':<4} {'R3':<4} 判定")
    print("-" * 78)
    for label, actual, matched, expected, note in rows:
        marks = " ".join(f"{'○' if actual.get(c) else '×':<4}" for c in ("R1", "R2", "R3"))
        verdict = "一致" if matched else f"不一致 期待={expected} 実際={actual}"
        print(f"{label:<22} {marks} {verdict}")
        print(f"{'':<22} {note}")
    return all_ok


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runner", default="auto", choices=["auto", "docker", "local"])
    parser.add_argument("--lesson", help="特定のレッスンだけ検証する（例: 2-1-idor）")
    args = parser.parse_args(argv)

    try:
        runner = get_runner(args.runner)
    except DockerNotAvailable as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.lesson:
        lessons = [load_lesson(LESSONS_DIR / args.lesson)]
    else:
        lessons = discover_lessons(LESSONS_DIR)

    print(f"ランナー: {runner.name} / 対象レッスン: {[le.id for le in lessons]}")
    if runner.name == "local":
        print("警告: 隔離なしのローカル実行です（開発機での検証専用）")

    all_ok = all([verify_lesson(le, runner) for le in lessons])  # 途中で失敗しても全件見る

    print("\n" + "=" * 78)
    print("技術検証: " + ("成功（全ケース期待どおり）" if all_ok else "失敗"))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
