"""模範解答。

閲覧してよいのは「その注文の所有者本人」だけ。
リソースが持つ owner と、認証済みの本人を突き合わせる。
これがアクセス制御の基本形（所有者ベースの認可）。
"""


def can_view(current_user, order):
    return order["owner"] == current_user
