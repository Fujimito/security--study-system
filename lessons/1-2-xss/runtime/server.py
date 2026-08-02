"""演習アプリのサーバー本体（学習者は編集しない）。

コメント掲示板を模した最小アプリ。投稿されたコメントを HTML に埋め込んで返す。
学習者が書くのは app.py の escape() だけ——コメント文字列を、
HTML に埋め込んでも安全な形に変換する処理である。
"""

import argparse

from flask import Flask, Response, jsonify, request

import app as submission

flask_app = Flask(__name__)

# コメントは HTML のテキスト文脈（<div>...</div> の中）に埋め込まれる。
# {comment} を submission.escape() の結果で置き換える。
PAGE = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><title>コメント掲示板</title></head>
<body>
  <h1>コメント掲示板</h1>
  <div id="comments">
    <div class="comment">{comment}</div>
  </div>
</body></html>"""


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/render")
def render():
    data = request.get_json(silent=True) or {}
    comment = data.get("comment", "")
    try:
        safe = submission.escape(comment)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    # format ではなく replace を使う（コメントに {} が含まれても壊れないように）
    html = PAGE.replace("{comment}", safe)
    return Response(html, mimetype="text/html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
