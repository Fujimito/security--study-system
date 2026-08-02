"""模範解答。

この演習の正解は「直さない」こと。提示されたコードは すでに安全 だからです。

SQL 文と値をプレースホルダで分離しており、username / password に何が入っても
「値」として扱われ、SQL の構造は変わりません（SQL インジェクションは成立しない）。
アポストロフィを含む正規ユーザー（o'brien）も普通にログインできます。

ここで「念のため」と危険な文字を除去したり、キーワードを弾いたりするのは——
・不要（すでに安全）で、
・o'brien のような正規ユーザーを壊し（→ 正常系が落ちる）、
・「対策した」という間違った自信を生みます。
安全なコードを、余計な手当てで劣化させてはいけません。だから、そのままにします。
"""


def authenticate(conn, username, password):
    row = conn.execute(
        "SELECT username FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    return row["username"] if row else None
