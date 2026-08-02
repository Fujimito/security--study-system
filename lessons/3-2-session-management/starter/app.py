"""セッショントークンを発行する（ここを修正します）。

new_session_token() : ログイン成功時に本人へ渡す、セッションを表す文字列を返す。
                      サーバーはこの文字列 → 本人 の対応を覚え、以降の識別に使う。

いまは連番（session-1, session-2, ...）を配っている。
自分のトークンを見れば、他人のトークンは簡単に推測できてしまう。
"""

_counter = 0


def new_session_token():
    global _counter
    _counter += 1
    return f"session-{_counter}"
