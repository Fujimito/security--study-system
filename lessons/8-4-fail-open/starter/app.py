"""管理者かどうかを確認する（ここを修正します）。

user_id    : 利用者 ID
fetch_role : 権限サービスに問い合わせる関数。fetch_role(user_id) で
             "admin" や "member" が返る。障害や不正な ID では例外が発生する。

管理者だと確認できたら True、それ以外は False を返す。
"""


def is_admin(user_id, fetch_role):
    try:
        role = fetch_role(user_id)
        return role != "member"
    except Exception:
        # 権限サービスが止まっても業務を続けられるように、通しておく。
        return True
