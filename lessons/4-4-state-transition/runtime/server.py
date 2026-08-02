"""演習アプリのサーバー本体（学習者は編集しない）。

注文のキャンセル API。注文は pending（未発送）→ paid → shipped（発送済み）→ delivered、
または cancelled（キャンセル済み）という状態を持つ。

仕様の穴: どの状態からでもキャンセルを許すと、発送済み(shipped)の注文をキャンセルして
返金だけ受け取り商品は手元に残す、キャンセル済み(cancelled)を再度キャンセルして
二重返金させる、といった不正が通る。app.can_cancel が「今キャンセルしてよい状態か」を判定する。
"""

import argparse

from flask import Flask, jsonify

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# シード。攻撃者は「発送済み」「キャンセル済み」をキャンセルしようとする。
ORDERS = {
    "order-pending": {"id": "order-pending", "status": "pending", "item": "ノートPC"},
    "order-shipped": {"id": "order-shipped", "status": "shipped", "item": "モニター"},
    "order-cancelled": {"id": "order-cancelled", "status": "cancelled", "item": "キーボード"},
}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/orders/<order_id>/cancel")
def cancel(order_id):
    order = ORDERS.get(order_id)
    if order is None:
        return jsonify(ok=False, error="not found"), 404

    try:
        allowed = submission.can_cancel(order)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    if not allowed:
        return jsonify(ok=False, error=f"cannot cancel from status '{order['status']}'"), 409

    order["status"] = "cancelled"
    return jsonify(ok=True, message=f"{order['item']} の注文をキャンセルし、返金しました")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
