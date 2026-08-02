"""注文の閲覧可否を判定する（ここを修正します）。

current_user : 認証済みの本人（サーバーが確定した信頼できる値。例: "bob"）
order        : 閲覧しようとしている注文（例: {"id": 1, "owner": "alice", ...}）

閲覧してよければ True、だめなら False を返す。
"""


def can_view(current_user, order):
    # いまは誰でも全ての注文を見られてしまう。
    return True
