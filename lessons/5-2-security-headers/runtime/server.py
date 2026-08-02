"""演習アプリのサーバー本体（学習者は編集しない）。

レスポンスに付けるセキュリティヘッダを app.security_headers() が決める。
サーバーは実際のレスポンスヘッダに付けるとともに、確認しやすいように body にも載せる。

守りたいもの: セキュリティヘッダは「多層防御」。入力対策(1-2 XSS)をすり抜けても、
CSP があればスクリプト実行を止められる。X-Frame-Options があればクリックジャッキングを防げる。
ヘッダが無い、あるいは CSP が緩すぎると、これらの防御が丸ごと効かない。
"""

import argparse

from flask import Flask, jsonify

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.get("/page")
def page():
    resp = jsonify(ok=True, message="ページを表示しました")
    _apply(resp)
    return resp


@flask_app.get("/response-headers")
def response_headers():
    """設定されるセキュリティヘッダを確認する（body にも載せる）。"""
    try:
        headers = submission.security_headers()
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    resp = jsonify(ok=True, headers=headers)
    _set(resp, headers)
    return resp


def _apply(resp):
    try:
        _set(resp, submission.security_headers())
    except Exception:  # noqa: BLE001
        pass


def _set(resp, headers):
    if isinstance(headers, dict):
        for key, value in headers.items():
            resp.headers[str(key)] = str(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
