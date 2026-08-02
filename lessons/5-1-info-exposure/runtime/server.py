"""演習アプリのサーバー本体（学習者は編集しない）。

決済処理が内部エラーを起こしたとき、クライアントへ返すエラーメッセージを
app.client_error_message が組み立てる。

仕様の穴: 例外の内容やスタックトレースをそのままクライアントへ返すと、
内部のホスト名・SQL・ファイルパス・そして API キーのような秘密が漏れる。
サーバー側のログには詳細を残し、クライアントには汎用メッセージだけを返すのが正しい。
"""

import argparse
import logging
import os

from flask import Flask, jsonify

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# 本来は環境変数から読む秘密。ここでは演習のため既定値を持つ（→ 教材⑦で環境変数化を扱う）。
API_KEY = os.environ.get("PAYMENT_API_KEY", "sk_live_51HxSeCrEtKeYdoNotLeak")

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger("app")


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.get("/healthy-op")
def healthy_op():
    return jsonify(ok=True, message="正常に処理しました")


@flask_app.post("/pay")
def pay():
    try:
        # 決済ゲートウェイ接続を模した処理。内部エラーの例外文に秘密が混ざる想定。
        raise RuntimeError(
            f"payment gateway auth failed (key={API_KEY}, host=db-internal.prod:5432)"
        )
    except Exception as exc:  # noqa: BLE001
        # サーバー側のログには詳細を残す（ここは正しい。運用者だけが見る）。
        logger.error("payment processing failed", exc_info=True)
        try:
            message = submission.client_error_message(exc)
        except Exception as inner:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
            return jsonify(ok=False, error=f"{type(inner).__name__}: {inner}")
        # JSON API としてエラー結果を返す（ok=False）。返す「中身」に秘密を漏らさないことが主題。
        return jsonify(ok=False, error=message)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
