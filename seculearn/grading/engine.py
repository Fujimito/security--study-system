"""採点エンジン本体（企画書 第6章 R1〜R4）。

R1: ペイロードスイート — バイパス系を含む全ペイロードを防げて初めて合格
R2: アプローチの採点   — ブラックリスト方式は全部防げても不合格（static_check.py）
R3: 正常系テスト       — 攻撃を防げても機能が壊れていれば不合格
R4: 破り方の開示       — 不合格時、どのリクエストで破れたかを具体的に返す

攻撃・正常系は「HTTP リクエスト仕様 + 条件」で表す（lesson.Interaction）。
ログイン専用ではないため、SQLi でも IDOR でも同じエンジンで採点できる。
"""

from __future__ import annotations

import requests

from .matcher import describe_response, matches
from .result import CheckResult, GradeResult, RequirementResult
from .static_check import check_approach


def _describe_request(spec: dict) -> str:
    method = spec.get("method", "POST")
    line = f"{method} {spec['path']}"
    if spec.get("headers"):
        line += f"\n  headers: {spec['headers']}"
    if spec.get("json"):
        line += f"\n  body: {spec['json']}"
    return line


def run_payload_suite(instance, lesson) -> RequirementResult:
    """R1: 全ペイロードが「突破」に至らないことを確認する。"""
    result = RequirementResult(code="R1", title="ペイロードスイート（バイパス系を含む）")

    # 検査項目が1つも無いと all([]) が True になり「素通り合格」してしまう。
    # 偽陽性の合格は不合格より有害（企画書 方針3）なので、明示的に落とす。
    if not lesson.payloads:
        result.checks.append(
            CheckResult(
                id="no-payloads",
                description="ペイロードが定義されていない",
                passed=False,
                detail=(
                    f"レッスン {lesson.id} に payloads.yaml の攻撃が1件もありません。\n"
                    "攻撃を1件も試さずに合格させることはできません（レッスン定義の不備）。"
                ),
            )
        )
        return result

    for payload in lesson.payloads:
        try:
            resp = instance.send(payload.request)
        except requests.RequestException as exc:
            result.checks.append(
                CheckResult(payload.id, payload.description, False, f"リクエスト失敗: {exc}")
            )
            continue

        if matches(resp, payload.conditions):
            # R4: 破り方の開示。これが最大の学習機会。
            detail = (
                "このリクエストで攻撃が成立しました。\n"
                f"{_describe_request(payload.request)}\n"
                f"応答: {describe_response(resp)}"
            )
            result.checks.append(CheckResult(payload.id, payload.description, False, detail))
        elif resp.status_code >= 500:
            # 防げてはいるがサーバーエラー（情報漏洩・DoS の芽）
            detail = (
                "攻撃は成立しませんでしたが、サーバーエラーになりました。\n"
                f"{_describe_request(payload.request)}\n"
                f"応答: {describe_response(resp)}\n"
                "エラーの出し方次第で内部構造が推測されます。"
            )
            result.checks.append(CheckResult(payload.id, payload.description, False, detail))
        else:
            result.checks.append(CheckResult(payload.id, payload.description, True))

    return result


def run_positive_tests(instance, lesson) -> RequirementResult:
    """R3: 攻撃を防げても正規の機能が壊れていないことを確認する。"""
    result = RequirementResult(code="R3", title="正常系テスト（機能を壊していないか）")

    # R1 と同じ理由（→ run_payload_suite）。正常系が0件なら素通り合格させない。
    if not lesson.positive_tests:
        result.checks.append(
            CheckResult(
                id="no-positive-tests",
                description="正常系テストが定義されていない",
                passed=False,
                detail=(
                    f"レッスン {lesson.id} に positive_tests.yaml のテストが1件もありません。\n"
                    "「機能を壊していないか」を確かめずに合格させることはできません（レッスン定義の不備）。"
                ),
            )
        )
        return result

    for test in lesson.positive_tests:
        try:
            resp = instance.send(test.request)
        except requests.RequestException as exc:
            result.checks.append(
                CheckResult(test.id, test.description, False, f"リクエスト失敗: {exc}")
            )
            continue

        if resp.status_code >= 500:
            detail = (
                "正規の操作でサーバーエラーになりました。\n"
                f"{_describe_request(test.request)}\n"
                f"応答: {describe_response(resp)}"
            )
            result.checks.append(CheckResult(test.id, test.description, False, detail))
        elif not matches(resp, test.conditions):
            detail = (
                "正規の操作が期待どおりに動きませんでした。\n"
                f"{_describe_request(test.request)}\n"
                f"期待: {test.conditions}\n"
                f"実際: {describe_response(resp)}\n"
                "攻撃を防げていても、正規の利用者を妨げる実装は使えません。"
            )
            result.checks.append(CheckResult(test.id, test.description, False, detail))
        else:
            result.checks.append(CheckResult(test.id, test.description, True))

    return result


def grade(lesson, submitted_code: str, runner) -> GradeResult:
    """1回の提出を採点する。

    R2 はコンテナを起動しなくても判定できるが、
    「防げてはいるが方針が誤り」を学習者に見せるため R1/R3 も必ず実行する。
    """
    result = GradeResult(lesson_id=lesson.id)

    # 提出コードの構文チェック（コンテナ起動前に、行番号つきの分かりやすいエラーを返す）。
    # 初心者はまず構文エラーで詰まりやすい。ここで即座に原因を示す。
    try:
        compile(submitted_code, lesson.editable, "exec")
    except SyntaxError as exc:
        line = exc.lineno or "?"
        result.error = (
            f"提出コードに構文エラーがあります（{lesson.editable} {line} 行目付近）:\n"
            f"{exc.msg}\n\n"
            f"    {(exc.text or '').rstrip()}"
        )
        return result

    # R2: 静的チェック（実行不要）
    result.requirements.append(check_approach(lesson, submitted_code))

    # R1 / R3: 演習環境を起動して実際に攻撃・正常系を流す
    try:
        with runner.start(lesson, submitted_code) as instance:
            result.requirements.append(run_payload_suite(instance, lesson))
            result.requirements.append(run_positive_tests(instance, lesson))
    except (RuntimeError, TimeoutError, requests.RequestException) as exc:
        result.error = str(exc)

    # 表示順を R1 → R2 → R3 に揃える
    result.requirements.sort(key=lambda r: r.code)
    return result
