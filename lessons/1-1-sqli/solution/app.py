"""模範解答。

SQL 文と値を分離する（プレースホルダを使う）。
入力を検査したり書き換えたりはしない。何が来ても「値」として扱われるため、
どんな文字が入っていても SQL の構造は変わらない。
"""


def authenticate(conn, username, password):
    row = conn.execute(
        "SELECT username FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    return row["username"] if row else None
