"""模範解答。

管理者機能を使ってよいのは、役割(role)が admin の人だけ。
「誰か（名前）」ではなく「どんな権限を持つか（役割）」で判定する。
これが機能レベルのアクセス制御の基本形（役割ベースの認可）。
"""


def can_access_admin(current_user):
    return current_user["role"] == "admin"
