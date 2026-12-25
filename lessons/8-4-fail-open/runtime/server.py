"""演習アプリのサーバー本体（学習者は編集しない）。

飛行禁止エリアの設定を変更する、管理者専用の機能を模したアプリ。
学習者が書くのは app.py の is_admin() だけ——権限の確認と、確認に失敗したときの扱い。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

ROLES = {
    "admin-1": "admin",
    "member-1": "member",
    # データ移行の不具合で、権限が空のまま登録された利用者
    "migrated-1": None,
}


class RoleServiceError(Exception):
    """権限サービスの内部エラー。"""


def make_fetch_role(service):
    def fetch_role(user_id):
        if service == "down":
            raise TimeoutError("権限サービスが応答しません")
        if len(user_id) > 64:
            raise RoleServiceError("内部エラー")
        return ROLES[user_id]  # 存在しなければ KeyError

    return fetch_role


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/admin/geofence")
def geofence():
    data = request.get_json(silent=True) or {}
    user_id = str(data.get("user_id", ""))
    fetch_role = make_fetch_role(data.get("service"))
    try:
        allowed = submission.is_admin(user_id, fetch_role)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    if allowed is not True:
        return jsonify(ok=False, error="権限を確認できないため、操作できません"), 403
    return jsonify(ok=True, message="飛行禁止エリアを変更しました")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
