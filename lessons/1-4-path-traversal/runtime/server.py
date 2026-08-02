"""演習アプリのサーバー本体（学習者は編集しない）。

「公開ファイルを閲覧するビューア」を模したアプリ。
files/ ディレクトリに置かれた公開ファイルを名前で指定して読む。
学習者が書くのは app.py の read_file() だけ——どのパスを開くかの判定。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/read")
def read():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "")
    try:
        content = submission.read_file(name)
    except PermissionError:
        return jsonify(ok=False, error="forbidden"), 403
    except FileNotFoundError:
        return jsonify(ok=False, error="not found"), 404
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    return jsonify(content=content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
