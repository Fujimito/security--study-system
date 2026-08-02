"""このコードをレビューしてください。

脆弱性があれば直し、無ければ そのまま にしてください。
（この演習では「これは安全です。直す必要はありません」も正解になり得ます。）

ユーザー名とパスワードが users テーブルの行と一致したら、そのユーザー名を返す。
一致しなければ None を返す。
"""


def authenticate(conn, username, password):
    row = conn.execute(
        "SELECT username FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    return row["username"] if row else None
