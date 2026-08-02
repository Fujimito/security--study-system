"""ユーザー登録の検証（ここを修正します）。

data : 登録リクエスト。{"username": str, "age": int, "client_validated": bool}
戻り値: 登録を受け入れてよいなら True、拒否するなら False。

ビジネスルール: username が空でない かつ age >= 18。

いまの実装は、フロントの JS が付けてくる「検証済み」フラグ client_validated を信じて
いるだけ。サーバー自身は何も検証していない。だが攻撃者は JS を飛ばして API に直接送れ、
client_validated=true も自分で付けられる。フロントの検証は、防御ではない。
"""


def validate_registration(data):
    # フロントで検証済み（と言っている）なら信じる ← これが誤り
    return data.get("client_validated") is True
