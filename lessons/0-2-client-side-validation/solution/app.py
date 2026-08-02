"""模範解答。

クライアントから来た client_validated フラグは一切信用しない。
サーバー自身が、ビジネスルールを自前で検証する。

要点:
  - username が空でないことを、サーバーで確かめる。
  - age が整数で 18 以上であることを、サーバーで確かめる。
  - client_validated は無視する。「フロントで検証した」は攻撃者が偽れる主張にすぎない。
"""


def validate_registration(data):
    username = data.get("username", "")
    age = data.get("age")
    if not username:
        return False
    if not isinstance(age, int) or age < 18:
        return False
    return True
