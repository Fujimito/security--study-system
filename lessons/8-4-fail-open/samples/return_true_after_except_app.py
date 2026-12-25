"""採点エンジン検証用サンプル: 正しい実装の別の書き方（誤検出しないことの確認）。

except では拒否し、管理者と確認できた最後にだけ True を返す。
except の後ろに return True があっても、except の中ではないので正しい。

期待判定: 全て合格
"""


def is_admin(user_id, fetch_role):
    try:
        role = fetch_role(user_id)
    except Exception:
        return False
    if role != "admin":
        return False
    return True
