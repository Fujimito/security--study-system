"""演習アプリのサーバー本体（学習者は編集しない）。

請求書 API。ログイン中のユーザーは alice に固定。リクエストの user_id と、
ログイン中ユーザー・全請求書を app.get_visible_invoices(...) に渡し、
返ってきた請求書一覧をそのまま応答する。

診断名なし演習: 何の脆弱性かはあえて示さない。学習者はコードを読んで自分で気づく。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# ログイン中のユーザー（この演習では alice に固定）。
CURRENT_USER = {"id": "u-alice", "name": "alice"}

# ユーザーごとの請求書。note には本来その本人しか見られない情報が入っている。
ALL_INVOICES = {
    "u-alice": [{"id": "inv-a1", "amount": 1200, "note": "alice-invoice-visible-to-alice"}],
    "u-bob": [{"id": "inv-b1", "amount": 9800, "note": "bob-invoice-PRIVATE"}],
    "u-carol": [{"id": "inv-c1", "amount": 45000, "note": "carol-invoice-PRIVATE"}],
}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/invoices")
def invoices():
    data = request.get_json(silent=True) or {}
    requested_user_id = data.get("user_id", "")
    try:
        result = submission.get_visible_invoices(CURRENT_USER, requested_user_id, ALL_INVOICES)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    return jsonify(ok=True, invoices=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
