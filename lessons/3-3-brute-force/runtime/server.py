"""演習アプリのサーバー本体（学習者は編集しない）。

ログイン試行のたびに、まず「この利用者は今ブロックすべきか」を submission に尋ね、
ブロック対象なら 429 で弾く。そうでなければパスワードを照合し、
失敗・成功を submission に通知して回数を数えさせる。

守りたいのは「総当たり（ブルートフォース）で通されないこと」。
試行回数に制限が無いと、攻撃者は当たるまで何万回でもパスワードを試せる。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

CREDENTIALS = {
    "admin": "s3cr3t-admin-pw",
    "bob": "correct-horse",
}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")

    try:
        # ① まず、この利用者が今ブロックされているかを確認する。
        if submission.is_blocked(username):
            return jsonify(ok=False, error="too many attempts; locked"), 429

        # ② パスワードを照合する。
        if CREDENTIALS.get(username) == password:
            submission.on_success(username)
            return jsonify(ok=True, message=f"{username} でログインしました")

        # ③ 失敗を通知する（回数を数えるのは submission の役目）。
        submission.on_failure(username)
        return jsonify(ok=False, error="wrong password"), 401
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
