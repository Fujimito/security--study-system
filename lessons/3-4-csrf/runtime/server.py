"""演習アプリのサーバー本体（学習者は編集しない）。

状態を変える操作（メールアドレスの変更）を提供する。ログイン中のセッションに加えて、
リクエストに載ってきた CSRF トークンを検証してよいかを学習者が実装する
（app.check_csrf）。

CSRF の肝: 攻撃者は被害者のセッション（Cookie）を「自動送信」させられるが、
その中身は読めない。ページ内に埋め込まれた CSRF トークンは同一オリジンでしか読めず、
別サイトの攻撃者は知り得ない。だから「セッションが有効」だけで状態変更を許すと、
別サイトから被害者になりすまして操作を送りつけられる。

このデモでは、ブラウザが自動送信する Cookie を Authorization ヘッダで、
ページ内の CSRF トークンを X-CSRF-Token ヘッダで表現する。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# セッション（＝ ブラウザが自動送信する Cookie 相当）→ 本人と、その人だけの CSRF トークン。
# alice は既にログイン中。CSRF トークンはページ内にだけ現れ、別サイトからは読めない。
SESSIONS = {
    "alice-session": {"user": "alice", "csrf": "csrf-secret-alice-9f3a2c"},
}

EMAILS = {"alice": "alice@example.com"}


def _session():
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else ""
    return SESSIONS.get(token)


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.get("/account")
def account():
    """現在のメールアドレスを見る（読むだけ＝状態を変えないので CSRF 検証は不要）。"""
    sess = _session()
    if sess is None:
        return jsonify(ok=False, error="unauthenticated"), 401
    return jsonify(ok=True, email=EMAILS.get(sess["user"]))


@flask_app.post("/change-email")
def change_email():
    """メールアドレスを変更する（状態変更＝ CSRF 検証が必要）。"""
    sess = _session()
    if sess is None:
        return jsonify(ok=False, error="unauthenticated"), 401

    submitted = request.headers.get("X-CSRF-Token", "")
    expected = sess["csrf"]

    try:
        valid = submission.check_csrf(expected, submitted)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    if not valid:
        return jsonify(ok=False, error="CSRF validation failed"), 403

    data = request.get_json(silent=True) or {}
    new_email = data.get("email", "")
    EMAILS[sess["user"]] = new_email
    return jsonify(ok=True, email=new_email)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
