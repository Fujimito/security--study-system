"""演習アプリのサーバー本体（学習者は編集しない）。

ログイン試行を1行のログにする処理を app.log_login_attempt が担う。
サーバーはその文字列をログ（LOG）へ追記し、GET /logs で確認できる。

守りたいバランス:
  - 監視のため「誰が・いつ・成功/失敗したか」は必ず記録する（3-3 の総当たりを検知するため）
  - だが パスワードやトークンなどの秘密は、ログにも絶対に残さない
    （ログは複数人が見る・長期保存される・外部へ転送される。秘密の第二の漏洩経路になる）
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

CREDENTIALS = {"alice": "correct-pw", "bob": "bob-pw"}

LOG = []


def _record(username, password, success):
    line = submission.log_login_attempt(username, password, success)
    LOG.append(str(line))


# 起動時に1件、失敗ログを記録しておく（攻撃者が /logs を覗いた状況の再現）。
# パスワードがログに残っていれば、ここで漏れる。
_record("admin", "Adm1n-P@ssw0rd-secret", False)


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")
    success = CREDENTIALS.get(username) == password
    try:
        _record(username, password, success)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    return jsonify(ok=success)


@flask_app.get("/logs")
def logs():
    """記録されたログを閲覧する（運用者・監視ツール・そして攻撃者が覗く想定）。"""
    return jsonify(ok=True, logs="\n".join(LOG))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
