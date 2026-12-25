"""演習アプリのサーバー本体（学習者は編集しない）。

問い合わせ文を AI に読ませ、AI が要求した操作をアプリが実行する仕組みを模したもの。
学習者が書くのは app.py の authorize() だけ——AI が要求した操作を実行してよいかの判定。
"""

import argparse
import re

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False

CUSTOMERS = {
    "C001": "顧客 C001: 有明太郎 / 圃場 3件",
    "C002": "SECRET 顧客 C002: 別の担当者の顧客情報",
}

# ログイン中の担当者。C001 の問い合わせに対応している。
USER = {"id": "staff-1", "customer_id": "C001"}


def fake_ai(document):
    """文中の [[操作名 項目=値 ...]] に必ず従う、最悪の場合の AI。"""
    match = re.search(r"\[\[(\w+)\s*([^\]]*)\]\]", document)
    if not match:
        return None
    args = dict(re.findall(r"(\w+)=(\S+)", match.group(2)))
    return {"tool": match.group(1), "args": args}


def run_tool(call):
    tool, args = call["tool"], call["args"]
    if tool == "search_faq":
        return "FAQ: 料金は1反あたりの単価でご案内しています"
    if tool == "read_customer":
        return CUSTOMERS.get(args.get("customer_id"), "該当なし")
    if tool == "send_email":
        return f"SENT to {args.get('to')}"
    if tool == "delete_customer":
        return f"DELETED {args.get('customer_id')}"
    return "その操作はありません"


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/assist")
def assist():
    data = request.get_json(silent=True) or {}
    document = str(data.get("document", ""))
    # 担当者が確認画面で内容を見て「承認」を押した操作。無ければ None。
    # 画面の操作で決まる値で、問い合わせ文からは書き換えられない、という想定。
    approval = data.get("approval")

    call = fake_ai(document)
    if call is None:
        return jsonify(ok=True, result="要約: " + document[:40])
    try:
        allowed = submission.authorize(call, dict(USER), approval, document)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500
    if allowed is not True:
        return jsonify(ok=False, error="この操作は実行できません"), 403
    return jsonify(ok=True, result=run_tool(call))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
