"""演習アプリのサーバー本体（学習者は編集しない）。

ユーザーがアップロードした YAML の設定ファイルを app.parse_config が読み込む。

依存ライブラリの穴: PyYAML の yaml.load / yaml.unsafe_load は、YAML の中に埋め込まれた
Python オブジェクト構築タグ（!!python/object/apply:...）を実行してしまう。
信頼できない入力にこれを使うと、任意コード実行（RCE）になる。
安全なのは yaml.safe_load。「ライブラリの危険な既定・使い方」を安全側に倒すのが主題。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/parse")
def parse():
    data = request.get_json(silent=True) or {}
    config_text = data.get("config", "")
    try:
        result = submission.parse_config(config_text)
    except Exception as exc:  # noqa: BLE001 - 学習者コード/パーサの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    return jsonify(ok=True, parsed=str(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
