"""パスワードの保存と照合を実装する（ここを修正します）。

store_password(password) : DBに保存する文字列を返す。
verify_password(password, stored) : ログイン時、入力パスワードが
                                    保存値と一致するか（True/False）。

いまは平文でそのまま保存している。DBが盗まれたら全員のパスワードが丸見え。
"""


def store_password(password):
    # 平文でそのまま保存してしまっている。
    return password


def verify_password(password, stored):
    return password == stored
