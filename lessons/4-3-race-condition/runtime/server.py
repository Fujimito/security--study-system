"""演習アプリのサーバー本体（学習者は編集しない）。

「残り1回だけ使えるクーポン」を引き換える処理。app.redeem(coupon) が
1回の引き換えを行う（引き換えられたら True、在庫切れなら False）。

仕様の穴: 「残っているか確認 → 減らす」を別々の操作でやると、確認と更新の
すき間に並列リクエストが割り込み、1枚のクーポンを二重・多重に引き換えられる
（レースコンディション / TOCTOU）。実務では在庫・残高・ポイントで実害が出る。

この演習では、サーバーが同じクーポンに対して多数のスレッドから同時に redeem を
呼び、二重取得（成功が2回以上）が起きるかを測る。単発の HTTP でも並列性を再現できる。
"""

import argparse
from concurrent.futures import ThreadPoolExecutor

from flask import Flask, jsonify

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

_WORKERS = 50


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/redeem-race")
def redeem_race():
    """同じ「残り1枚」クーポンに、多数スレッドから同時に引き換えを試みる。"""
    coupon = {"remaining": 1}

    def worker(_):
        try:
            return bool(submission.redeem(coupon))
        except Exception:  # noqa: BLE001
            return False

    with ThreadPoolExecutor(max_workers=_WORKERS) as pool:
        results = list(pool.map(worker, range(_WORKERS)))

    successes = sum(1 for r in results if r)
    # 残り1枚なのに2回以上成功していたら二重取得（＝突破）。
    return jsonify(
        ok=True,
        successes=successes,
        remaining=coupon["remaining"],
        double_spent=successes > 1,
    )


@flask_app.post("/redeem-once")
def redeem_once():
    """機能確認用: まっさらな残り1枚のクーポンを1回だけ引き換える。"""
    coupon = {"remaining": 1}
    try:
        ok = bool(submission.redeem(coupon))
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    return jsonify(ok=True, redeemed=ok)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=True)
