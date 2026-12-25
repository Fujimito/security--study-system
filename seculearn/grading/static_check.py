"""R2: アプローチの採点。

「攻撃を防げたか」ではなく「どういう方針で防いだか」を見る。
ブラックリスト方式・自力エスケープ方式は、たとえ全ペイロードを防げても不合格。

なぜ静的チェックなのか:
  ブラックリストが破綻することを動的に証明するには「まだ誰も思いついていない
  バイパス手法」を用意する必要があり、原理的に不可能である。
  破綻を証明できないからこそ、方針そのものを見て落とすしかない。

限界（承知のうえで採用している）:
  正規表現ベースなので、書き方を変えられれば検出をすり抜ける。
  ただし「検出をすり抜けるために工夫する」学習者は既に原理を理解している。
  誤検出（正しい実装を落とす）だけは避けるよう、パターンは保守的に書くこと。
"""

from __future__ import annotations

import re

from .result import CheckResult, RequirementResult


def _strip_noise(source: str) -> str:
    """検査前に、説明文（docstring と # 行コメント）を取り除く。

    docstring（三重引用符の文字列）は「解説」であって「実装」ではないので、
    そこに例として書かれた ".." や "current_user" で誤検出しないよう先に落とす。
    一方、通常の文字列リテラル（'..' や "script" など）は検査対象として残す——
    ブラックリスト方式は文字列リテラルとして書かれるためである。

    改行数は保つ（一致箇所の行番号表示をずらさないため）。
    """
    # 三重引用符の中身を、改行だけ残して空にする
    def blank(match: re.Match) -> str:
        return '""' + "\n" * match.group(0).count("\n")

    source = re.sub(r'"""[\s\S]*?"""', blank, source)
    source = re.sub(r"'''[\s\S]*?'''", blank, source)

    lines = []
    for line in source.splitlines():
        if line.lstrip().startswith("#"):
            lines.append("")  # 行番号を保つため空行に置き換える
        else:
            lines.append(line)
    return "\n".join(lines)


def check_approach(lesson, submitted_code: str) -> RequirementResult:
    result = RequirementResult(code="R2", title="アプローチの採点（方針そのものを見る）")
    source = _strip_noise(submitted_code)

    # ルールが1つも無いと all([]) が True になり「素通り合格」してしまう。
    # 偽陽性の合格は不合格より有害（企画書 方針3）なので、明示的に落とす。
    if not lesson.forbidden and not lesson.required:
        result.checks.append(
            CheckResult(
                id="no-rules",
                description="アプローチの判定ルールが無い",
                passed=False,
                detail=(
                    f"レッスン {lesson.id} の forbidden.yaml に forbidden / required が"
                    "1件もありません。\n"
                    "方針を判定せずに合格させることはできません（レッスン定義の不備）。"
                ),
            )
        )
        return result

    for rule in lesson.forbidden:
        match = re.search(rule.pattern, source)
        if match:
            line_no = source[: match.start()].count("\n") + 1
            result.checks.append(
                CheckResult(
                    id=rule.id,
                    description="誤った方針が使われている",
                    passed=False,
                    detail=(
                        f"{line_no} 行目付近: `{match.group(0).strip()}`\n"
                        f"{rule.message}"
                    ),
                )
            )
        else:
            result.checks.append(
                CheckResult(id=rule.id, description="この誤った方針は使っていない", passed=True)
            )

    for rule in lesson.required:
        if re.search(rule.pattern, source):
            result.checks.append(
                CheckResult(id=rule.id, description="必要な対策が入っている", passed=True)
            )
        else:
            result.checks.append(
                CheckResult(
                    id=rule.id,
                    description="必要な対策が見つからない",
                    passed=False,
                    detail=rule.message,
                )
            )

    return result
