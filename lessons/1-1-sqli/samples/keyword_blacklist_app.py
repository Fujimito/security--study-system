"""採点エンジン検証用サンプル: ブラックリスト＋文字削除方式。

危険な文字とキーワードを消してから SQL に埋め込む。
攻撃は防げるが、o'brien がログインできなくなる。

期待判定: R1 合格 / R2 不合格 / R3 不合格 → 総合 不合格
"""

NG_WORDS = ["union", "select", "drop", "--", ";"]


def sanitize(value):
    cleaned = value.replace("'", "").replace('"', "")
    for word in NG_WORDS:
        cleaned = cleaned.replace(word, "")
    return cleaned


def authenticate(conn, username, password):
    safe_user = sanitize(username)
    safe_pass = sanitize(password)
    query = (
        "SELECT username FROM users "
        f"WHERE username = '{safe_user}' AND password = '{safe_pass}'"
    )
    row = conn.execute(query).fetchone()
    return row["username"] if row else None
