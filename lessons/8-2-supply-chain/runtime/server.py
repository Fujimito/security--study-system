"""演習アプリのサーバー本体（学習者は編集しない）。

外部の配布元から部品を取り込むインストーラーを模したアプリ。
学習者が書くのは app.py の can_install() だけ——その部品を取り込んでよいかの判定。
"""

import argparse
import hashlib

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# 導入時に中身を確認し、手元のリポジトリに記録したもの（ロックファイル）。
# 配布元が乗っ取られても、この記録は書き換えられない。
LOCK = {
    "drone-map": {"version": "2.1.0", "sha256": sha256("export function draw() {}")},
    "weather-api": {"version": "1.4.2", "sha256": sha256("export function wind() {}")},
}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/install")
def install():
    data = request.get_json(silent=True) or {}
    content = str(data.get("content", ""))
    package = {
        "name": str(data.get("name", "")),
        "version": str(data.get("version", "")),
        "content": content,
        # 配布元が「正しい値」として示すチェックサム。
        # 配布元を乗っ取った攻撃者は、中身と一緒にこれも書き換えられる。
        "checksum": sha256(content),
    }
    lock = {name: dict(entry) for name, entry in LOCK.items()}
    try:
        allowed = submission.can_install(package, lock)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    if allowed is not True:
        return jsonify(ok=False, error="取り込みを中止しました"), 403
    return jsonify(ok=True, installed=f"{package['name']}@{package['version']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
