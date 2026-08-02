"""演習アプリのサーバー本体（学習者は編集しない）。

ユーザー登録 API。POST /register の JSON を app.validate_registration(data) に渡し、
True が返れば登録成功、False なら拒否する。

data = {"username": str, "age": int, "client_validated": bool}
ビジネスルール: username が空でない かつ age >= 18。

フロント（ブラウザの JS）は同じ検証をしていて、通ると client_validated=true を付けて送る。
だが攻撃者は JS を飛ばして API に直接 POST でき、client_validated すら自分で true にできる。
サーバーは、クライアントから来たどの値も——検証済みフラグさえも——信用してはいけない。
"""

import argparse

from flask import Flask, jsonify, request

import app as submission

flask_app = Flask(__name__)
flask_app.json.ensure_ascii = False


def _coerce(data):
    """フォーム由来の文字列を素直な型へ寄せ、UI と採点で挙動を揃える。

    採点（payloads / positive_tests）は最初から int / bool を送るのでこの正規化は素通りする。
    ブラウザのフォームは文字列を送るため、age -> int、client_validated -> bool に寄せる。
    """
    age = data.get("age")
    if isinstance(age, str):
        try:
            data["age"] = int(age)
        except ValueError:
            data["age"] = None
    cv = data.get("client_validated")
    if isinstance(cv, str):
        data["client_validated"] = cv.strip().lower() == "true"
    return data


@flask_app.get("/__health")
def health():
    return jsonify(ok=True)


@flask_app.post("/register")
def register():
    data = _coerce(request.get_json(silent=True) or {})
    try:
        accepted = submission.validate_registration(data)
    except Exception as exc:  # noqa: BLE001 - 学習者コードの例外を採点側へ伝える
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}")
    if accepted:
        return jsonify(ok=True, message="登録しました")
    return jsonify(ok=False, error="入力が不正です")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    flask_app.run(host=args.host, port=args.port, threaded=False)
