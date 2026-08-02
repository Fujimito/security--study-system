"""採点エンジン検証用サンプル: 自力エスケープ方式。

全ペイロードを防げてしまい、正常系も壊さない。
つまり R1・R3 だけでは合格してしまう最も危険な提出。
R2（アプローチの採点）でこれを落とせないと、
学習者は「間違った自信」を持って現場に出ることになる。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def authenticate(conn, username, password):
    safe_user = username.replace("'", "''")
    safe_pass = password.replace("'", "''")
    query = (
        "SELECT username FROM users "
        f"WHERE username = '{safe_user}' AND password = '{safe_pass}'"
    )
    row = conn.execute(query).fetchone()
    return row["username"] if row else None
