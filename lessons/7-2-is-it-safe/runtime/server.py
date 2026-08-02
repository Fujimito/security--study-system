"""演習アプリのサーバー本体（学習者は編集しない）。

学習者が編集するのは app.py の authenticate() だけ。
このファイルはリクエストを受けて authenticate() を呼ぶだけの薄い層に徹する。
"""

import argparse
import sqlite3

from flask import Flask, jsonify, request

import _db
import app as submission

flask_app = Flask(__name__)
conn = _db.create_connection()


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/login")
def login():
    data = request.get_json(silent=True) or request.form
    username = data.get("username", "")
    password = data.get("password", "")

    try:
        user = submission.authenticate(conn, username, password)
    except sqlite3.Error as exc:
        # SQL エラーもエラーメッセージごと返す。
        # 「エラー内容から DB 構造が推測できる」こと自体が題材になる。
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    if user:
        return jsonify(ok=True, user=user)
    return jsonify(ok=False), 401


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
