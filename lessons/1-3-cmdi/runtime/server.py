"""演習アプリのサーバー本体（学習者は編集しない）。

「ホスト名の名前解決を確認するツール」を模したアプリ。
入力されたホスト名を getent コマンドに渡して結果を返す。
学習者が書くのは app.py の run_lookup() だけ——コマンドをどう組み立て実行するか。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/lookup")
def lookup():
    data = request.get_json(silent=True) or {}
    host = data.get("host", "")
    try:
        output = submission.run_lookup(host)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(error=f"{type(exc).__name__}: {exc}"), 500
    # このツールは attack/採点の合否を自分では判定しない。
    # 実行結果をそのまま返し、「何が実行されたか」を見せる。
    return jsonify(output=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
