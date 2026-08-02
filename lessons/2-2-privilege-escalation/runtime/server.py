"""演習アプリのサーバー本体（学習者は編集しない）。

認証（誰であるか）はサーバーが担当する。トークンから本人を確定し、
不正なトークンは submission を呼ぶ前に 401 で弾く。

学習者が書くのは「機能レベルの認可」——確定した本人が、この管理者機能を
使ってよいか——だけ。app.py の can_access_admin(current_user) を実装する。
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
    """Authorization: Bearer <token> から本人を確定する。

    ここが「認証」。信頼できる本人（g.current_user）を用意する。
    role もサーバー側の台帳から引くので、攻撃者は書き換えられない。
    """
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else ""
    g.current_user = _db.user_for_token(token)


@flask_app.get("/admin/users")
def admin_users():
    _authenticate()
    if not g.current_user:
        return jsonify(ok=False, error="unauthenticated"), 401

    try:
        allowed = submission.can_access_admin(g.current_user)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    if not allowed:
        return jsonify(ok=False, error="forbidden"), 403

    # 管理者だけが見てよい台帳（全ユーザーのメール・役割）。
    return jsonify(ok=True, users=_db.all_users())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
