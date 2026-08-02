"""ログイン処理（ここを修正します）。

ユーザー名とパスワードが users テーブルの行と一致したら、
そのユーザー名を返す。一致しなければ None を返す。
"""


def authenticate(conn, username, password):
    query = (
        "SELECT username FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    row = conn.execute(query).fetchone()
    return row["username"] if row else None
