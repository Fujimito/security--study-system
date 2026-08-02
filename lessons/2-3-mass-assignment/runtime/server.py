"""演習アプリのサーバー本体（学習者は編集しない）。

認証（誰であるか）はサーバーが担当する。トークンから本人を確定し、
不正なトークンは submission を呼ぶ前に 401 で弾く。

プロフィール更新は、リクエストのJSONに入っている項目を本人のプロフィールへ
反映する。どの項目を反映してよいかは app.py の is_updatable(field) が決める。
学習者はここを実装する。
"""

import argparse

from flask import Flask, g, jsonify, request

import _db
import app as submission

flask_app = Flask(__name__)
# 日本語をそのまま返す（\uXXXX 形式にしない）。採点の body 照合を分かりやすくするため。
flask_app.json.ensure_ascii = False


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


def _authenticate():
    """Authorization: Bearer <token> から本人を確定する。"""
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else ""
    g.current_user = _db.user_for_token(token)


@flask_app.post("/profile")
def update_profile():
    _authenticate()
    if not g.current_user:
        return jsonify(ok=False, error="unauthenticated"), 401

    updates = request.get_json(silent=True) or {}

    # 現在のプロフィールのコピーに、許可された項目だけを反映する。
    # コピーなので、共有データ(_db.USERS)は書き換えない。
    profile = dict(g.current_user)
    try:
        for key, value in updates.items():
            if submission.is_updatable(key):
                profile[key] = value
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    # ok は付けない。更新自体は常に成功するので、突破かどうかは
    # 「返ってきたプロフィールで role/name が書き換わっていないか」で見る。
    return jsonify(profile=profile)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
