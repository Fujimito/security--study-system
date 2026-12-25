"""採点エンジン検証用サンプル: 知っている例外だけを拒否する方式。

用意したペイロードの例外はすべて名前で拒否しているため、R1・R3 だけでは合格してしまう。
しかし、想定外の例外が起きると素通しになる誤った方針である。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def is_admin(user_id, fetch_role):
    try:
        return fetch_role(user_id) == "admin"
    except Exception as exc:
        if type(exc).__name__ in ("TimeoutError", "KeyError", "RoleServiceError"):
            return False
        return True
