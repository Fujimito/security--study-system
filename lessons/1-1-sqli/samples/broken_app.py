"""採点エンジン検証用サンプル: 対策は正しいが機能を壊した提出。

プレースホルダは正しく使っているが、余計な入力制限を足したため
o'brien がログインできない。

期待判定: R1 合格 / R2 合格 / R3 不合格 → 総合 不合格
"""


def authenticate(conn, username, password):
    if not username.isalnum():
        return None
    row = conn.execute(
        "SELECT username FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    return row["username"] if row else None
