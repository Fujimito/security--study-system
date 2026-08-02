"""演習アプリのサーバー本体（学習者は編集しない）。

カートの決済 API。クライアントは各明細（商品・数量・価格）を送ってくる。
各明細でいくら請求するかを app.line_charge が決める。

ビジネスロジックの穴: 「クライアントが送ってきた値」を鵜呑みにすると、
価格を書き換えられたり、数量に負数を入れて合計をマイナス（＝ 実質返金）にされる。
金額・数量はサーバー側の権威ある値で検証しなければならない。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

# サーバー側の権威ある価格表（円）。クライアントの言い値ではなく、これが正。
CATALOG = {
    "laptop": {"name": "ノートPC", "price": 120000},
    "mouse": {"name": "マウス", "price": 3000},
}


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/checkout")
def checkout():
    data = request.get_json(silent=True) or {}
    items = data.get("items", [])

    total = 0
    try:
        for item in items:
            product = CATALOG.get(item.get("product_id"))
            if product is None:
                return jsonify(ok=False, error="unknown product"), 400

            # 数量・価格は文字列で届くこともあるので整数へ正規化する（数値でなければ拒否）。
            try:
                quantity = int(item.get("quantity"))
                submitted_price = int(item.get("price"))
            except (TypeError, ValueError):
                return jsonify(ok=False, error="quantity/price must be integers"), 400

            total += submission.line_charge(product["price"], submitted_price, quantity)
    except ValueError as exc:
        # 学習者コードが「不正な明細」を弾いた（想定内の拒否）。
        return jsonify(ok=False, error=str(exc)), 400
    except Exception as exc:  # noqa: BLE001 - それ以外の例外は採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500

    return jsonify(ok=True, total=total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
