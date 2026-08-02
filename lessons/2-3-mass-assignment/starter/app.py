"""更新してよい項目かを判定する（ここを修正します）。

field : リクエストのJSONに入っていた項目名（例: "display_name", "role"）

その項目を本人のプロフィールに反映してよければ True、だめなら False を返す。
"""


def is_updatable(field):
    # いまはどんな項目でも更新できてしまう。role すら書き換えられる。
    return True
