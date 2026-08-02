"""演習アプリのサーバー本体（学習者は編集しない）。

事故対応のフォレンジック。POST /investigate に渡されたログ（誰が・どこから試行し・
成功したか）を app.find_compromised_accounts(logs) に渡し、その戻り値
（総当たりで突破されたと判定されたユーザー名のリスト）を compromised として返す。

ログ1件の形: {"ip": str, "user": str, "success": bool}
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/investigate")
def investigate():
    data = request.get_json(silent=True) or {}
    logs = data.get("logs", [])
    try:
        # set やタプルで返しても観測できるよう list に正規化する。
        result = list(submission.find_compromised_accounts(logs))
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    return jsonify(ok=True, compromised=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
