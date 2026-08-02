"""採点エンジン検証用サンプル: 安全なコードに「念のため」の対策を足して劣化させる。

元のコードはプレースホルダ済みで既に安全。だが「危ない文字は消しておこう」と、
シングルクォートを除去する処理を足してしまった。

SQL インジェクションは元々防げている（R1 合格）。しかし——
・この除去は不要（プレースホルダで既に安全）で、
・o'brien のような正規ユーザーの名前を壊し、ログインできなくする（R3 不合格）。
危険な文字を自力で除去する方針そのものが誤り（R2 不合格）。

安全なコードを、余計な手当てで劣化させた典型例。R2 と R3 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 不合格 → 総合 不合格
"""


def authenticate(conn, username, password):
    username = username.replace("'", "")   # 念のため（不要かつ有害）
    password = password.replace("'", "")
    row = conn.execute(
        "SELECT username FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    return row["username"] if row else None
