"""演習アプリのサーバー本体（学習者は編集しない）。

インシデント: この機密 API を守る API キーが、誤って公開リポジトリにコミットされた。
攻撃者はその鍵（sk_live_OLD_leaked_9c1f2a）を git 履歴から入手済み。

サーバーは X-API-Key ヘッダの値を app.is_key_active(key) に渡し、
有効と判定されれば機密データを返す。学習者の仕事は、漏洩した古い鍵を失効させ、
インシデント後に再発行した新しい鍵（sk_live_NEW_rotated_7b3e4d）だけを有効にすること。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# 本来この鍵でしか読めないはずの機密データ。
SECRET_DATA = "顧客カード番号 4242-4242-4242-4242 ほか 1,240 件"


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/api/read-secrets")
def read_secrets():
    """API キーが有効なら機密データを返す（攻撃者が漏洩キーで叩く想定）。"""
    key = request.headers.get("X-API-Key", "")
    try:
        active = submission.is_key_active(key)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    if active:
        return jsonify(ok=True, data=SECRET_DATA)
    return jsonify(ok=False, error="無効または失効した API キーです")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
