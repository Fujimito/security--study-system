"""演習アプリのサーバー本体（学習者は編集しない）。

新規登録時にパスワードをどう保存するか（app.store_password）と、
ログイン時にどう照合するか（app.verify_password）を学習者が実装する。

信頼境界はいつもと違う。ここで守りたいのは「DBが盗まれたとき」——
バックアップ流出・SQLインジェクション・委託先事故で users テーブルが
攻撃者の手に渡っても、そこからパスワードを復元されないこと。
/stolen-db はその「盗まれた状態」を再現する（保存された値を丸ごと見せる）。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# 登録済みユーザーの「素のパスワード」。これは本来サーバーが保持しないもので、
# 保存処理の入力として使うだけ（保存された値に平文が残ってはいけない）。
_SEED = {
    "alice": "hunter2",
    "bob": "correcthorse",
}

# 起動時に、学習者の store_password で「DBに保存される値」を作る。
# ここに平文や、簡単に元へ戻せる値が入っていたら負け。
STORED = {username: submission.store_password(pw) for username, pw in _SEED.items()}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")

    stored = STORED.get(username)
    if stored is None:
        return jsonify(ok=False, error="unknown user"), 401

    try:
        valid = submission.verify_password(password, stored)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    if not valid:
        return jsonify(ok=False, error="wrong password"), 401
    return jsonify(ok=True, message=f"{username} でログインしました")


@flask_app.get("/stolen-db")
def stolen_db():
    """DBが盗まれた想定。保存されている値をそのまま流出させる。"""
    rows = [{"username": u, "stored": s} for u, s in STORED.items()]
    return jsonify(stolen=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
