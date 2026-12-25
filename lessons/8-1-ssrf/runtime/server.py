"""演習アプリのサーバー本体（学習者は編集しない）。

URL を受け取り、サーバーが代わりにページを取得して返す「リンクプレビュー」。
演習コンテナは外部へ出られないので、DNS と接続先は下の表で再現する。
学習者が書くのは app.py の is_allowed() だけ——その URL を取りに行ってよいかの判定。
"""

import argparse
import ipaddress
from urllib.parse import urlsplit

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# 名前解決の再現。攻撃者は自分のドメインを好きな IP に向けられる。
DNS = {
    "news.example.com": "203.0.113.10",
    "blog.example.com": "203.0.113.20",
    "localhost": "127.0.0.1",
    "preview.attacker.example": "169.254.169.254",
    "news.example.com.attacker.example": "127.0.0.1",
}

# IP アドレスごとの応答の再現。
SITES = {
    "203.0.113.10": "ニュース: 本日の飛行は予定どおり行います",
    "203.0.113.20": "ブログ: 散布前点検のポイント",
    "169.254.169.254": "INTERNAL cloud-credentials: AKIA-DUMMY-FOR-TRAINING",
    "127.0.0.1": "INTERNAL admin-panel: 全ユーザー一覧",
}


def resolve(host):
    """ホスト名を IP に変換する。10進数表記の IP も、多くの実装と同じく受け付ける。"""
    if host in DNS:
        return DNS[host]
    try:
        return str(ipaddress.ip_address(int(host) if host.isdigit() else host))
    except ValueError:
        return None


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/preview")
def preview():
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", ""))
    try:
        allowed = submission.is_allowed(url)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    if allowed is not True:
        return jsonify(ok=False, error="この URL は取得できません"), 403

    try:
        host = urlsplit(url).hostname
    except ValueError:
        host = None
    content = SITES.get(resolve(host)) if host else None
    if content is None:
        return jsonify(ok=False, error="接続できませんでした"), 404
    return jsonify(ok=True, content=content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
