"""管理者機能の利用可否を判定する（ここを修正します）。

current_user : 認証済みの本人（サーバーが確定した信頼できる値）。
               例: {"name": "bob", "role": "member", "email": "..."}

管理者機能を使ってよければ True、だめなら False を返す。
"""


def can_access_admin(current_user):
    # いまはログインさえしていれば、誰でも管理者ページを開けてしまう。
    return True
