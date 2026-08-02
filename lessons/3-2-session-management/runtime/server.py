"""演習アプリのサーバー本体（学習者は編集しない）。

ログインに成功したユーザーへ「セッショントークン」を発行する。以降のリクエストは
このトークンで本人を識別する。トークンをどう発行するかを学習者が実装する
（app.new_session_token）。

守りたいのは「他人のセッションを乗っ取られないこと」。トークンが推測・予測できると、
攻撃者は自分でログインせずに、既にログイン中の他人（ここでは admin）に成り代われる。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# 単純なログイン情報（このレッスンの主題はパスワード保管ではないので平文で持つ）。
CREDENTIALS = {
    "admin": "admin-pw",
    "alice": "alice-pw",
    "bob": "correct-horse",
}

# token → username。発行済みセッション。
SESSIONS = {}


def _issue(username: str) -> str:
    token = submission.new_session_token()
    SESSIONS[token] = username
    return token


# 起動時点で admin と alice は「既にログイン中」。攻撃者はこの2人の
# セッショントークンを推測して成り代わろうとする。
_issue("admin")
_issue("alice")


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")

    if CREDENTIALS.get(username) != password:
        return jsonify(ok=False, error="invalid credentials"), 401

    try:
        token = _issue(username)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    return jsonify(ok=True, token=token)


@flask_app.get("/me")
def me():
    """セッショントークンを提示した本人を返す（whoami）。"""
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else ""

    username = SESSIONS.get(token)
    if username is None:
        return jsonify(ok=False, error="invalid session"), 401
    return jsonify(ok=True, user=username)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
