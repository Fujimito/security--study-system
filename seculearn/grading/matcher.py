"""応答に対する条件マッチング。

payloads.yaml / positive_tests.yaml が持つ条件を、実際の HTTP 応答と突き合わせる。
攻撃・正常系のどちらも同じ語彙で書けるようにする。

対応するキー:
    status           : ステータスコードが一致する
    json             : JSON ボディの各キーが指定値と一致する（浅い比較）
    body_contains    : 応答本文に指定文字列が含まれる
    body_not_contains: 応答本文に指定文字列が含まれない
"""

from __future__ import annotations


def _json_body(resp) -> dict:
    try:
        body = resp.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {"_": body}


def describe_response(resp) -> str:
    """失敗時の開示用に、応答を短くまとめる。"""
    text = resp.text or ""
    if len(text) > 300:
        text = text[:300] + "…"
    return f"status={resp.status_code} body={text}"


def matches(resp, conditions: dict) -> bool:
    """conditions を全て満たせば True。"""
    for key, expected in conditions.items():
        if key == "status":
            if resp.status_code != expected:
                return False
        elif key == "json":
            body = _json_body(resp)
            for k, v in expected.items():
                if body.get(k) != v:
                    return False
        elif key == "body_contains":
            if expected not in (resp.text or ""):
                return False
        elif key == "body_not_contains":
            if expected in (resp.text or ""):
                return False
        else:
            raise ValueError(f"未知の条件キー: {key}")
    return True
