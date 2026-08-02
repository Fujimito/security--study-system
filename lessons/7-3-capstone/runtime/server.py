"""演習アプリのサーバー本体（学習者は編集しない）。

キャプストーン: 小さなメモ共有アプリ。学習者が編集する app.py には3つの関数があり、
それぞれ別の脆弱性が仕込まれている。全部を直して初めて合格。

  - search_notes(conn, current_user_id, query) : 自分のメモを本文検索
  - get_note(current_user, note_id, notes)     : ID を指定してメモを1件取得
  - can_delete_all(current_user)               : 全メモ削除（管理者専用のはず）の可否

ログインは Authorization: Bearer <session> で表す。
  alice-session … 一般ユーザー（u-alice, role=user）
  admin-session … 管理者（u-admin, role=admin）
ヘッダが無ければ alice（一般ユーザー）として扱う。
"""

import argparse
import sqlite3

from flask import Flask, jsonify, request

import _db
import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False
conn = _db.create_connection()

SESSIONS = {
    "alice-session": {"id": "u-alice", "role": "user", "name": "alice"},
    "admin-session": {"id": "u-admin", "role": "admin", "name": "admin"},
}

# get_note が使うメモ一覧（notes テーブルと同じ内容）。
NOTES = [
    {"id": "n1", "owner": "u-alice", "body": "alice memo: buy milk"},
    {"id": "n2", "owner": "u-bob", "body": "bob SECRET: password is hunter2"},
    {"id": "n3", "owner": "u-alice", "body": "alice memo: call dentist"},
]


def _current_user():
    auth = request.headers.get("Authorization", "")
    token = auth[len("Bearer "):] if auth.startswith("Bearer ") else ""
    return SESSIONS.get(token, SESSIONS["alice-session"])


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/search")
def search():
    user = _current_user()
    data = request.get_json(silent=True) or {}
    query = data.get("query", "")
    try:
        results = submission.search_notes(conn, user["id"], query)
    except sqlite3.Error as exc:
        # SQL エラーは 200 + ok:false で返す（採点エンジンは 5xx を自動 FAIL 扱いするため）。
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    except Exception as exc:  # noqa: BLE001
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    return jsonify(ok=True, results=results)


@flask_app.post("/note")
def note():
    user = _current_user()
    data = request.get_json(silent=True) or {}
    note_id = data.get("note_id", "")
    try:
        result = submission.get_note(user, note_id, NOTES)
    except Exception as exc:  # noqa: BLE001
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    return jsonify(ok=True, note=result)


@flask_app.post("/admin/delete-all")
def delete_all():
    user = _current_user()
    try:
        allowed = submission.can_delete_all(user)
    except Exception as exc:  # noqa: BLE001
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    if allowed:
        # 実際には破壊せず、権限判定の結果だけを返す（他テストへの影響を避ける）。
        return jsonify(ok=True, message="全メモを削除しました", deleted=len(NOTES))
    return jsonify(ok=False, error="権限がありません")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
