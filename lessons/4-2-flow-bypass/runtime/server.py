"""演習アプリのサーバー本体（学習者は編集しない）。

注文は「cart（買い物カゴ）→ address（住所入力）→ paid（支払い済み）→ completed（注文確定・発送）」
と進む。/complete は最後の確定＝発送の指示。

仕様の穴: 攻撃者は途中の手順（支払い）を飛ばして /complete を直接叩ける。
「前の手順が正しく終わっているか」をサーバーが確かめないと、支払わずに商品を発送させられる。
app.can_complete が「この注文は完了に進めてよいか」を判定する。
"""

import argparse

from flask import Flask, jsonify

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# 起動時のシード。攻撃者は支払い前(cart)の注文を、支払いを飛ばして完了させようとする。
ORDERS = {
    "order-unpaid": {"id": "order-unpaid", "status": "cart", "item": "ノートPC"},
    "order-paid": {"id": "order-paid", "status": "paid", "item": "モニター"},
}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/orders/<order_id>/complete")
def complete(order_id):
    order = ORDERS.get(order_id)
    if order is None:
        return jsonify(ok=False, error="not found"), 404

    try:
        allowed = submission.can_complete(order)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    if not allowed:
        return jsonify(ok=False, error="cannot complete: previous steps not finished"), 403

    order["status"] = "completed"
    return jsonify(ok=True, message=f"{order['item']} を発送しました")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
