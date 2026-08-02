"""ログイン試行の回数制限を実装する（ここを修正します）。

is_blocked(username)  : いまこの利用者のログインを止めるべきなら True。
on_failure(username)  : ログイン失敗が起きたときに呼ばれる（回数を数える場所）。
on_success(username)  : ログイン成功時に呼ばれる（数えた回数をリセットする場所）。

いまは制限が一切ない。攻撃者はパスワードを当たるまで何度でも試せる。
"""


def is_blocked(username):
    # 誰も止めない。何回失敗しても試行し放題。
    return False


def on_failure(username):
    pass


def on_success(username):
    pass
