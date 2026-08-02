"""採点エンジン検証用サンプル: 安全なコードを「直した」つもりで脆弱にする。

「プレースホルダより自分で組み立てた方が分かりやすい」と、安全だった
パラメータ化クエリを f-string で書き直してしまった。これはまさに SQL インジェクションの
原因そのもの。' OR '1'='1 で突破される（R1 不合格）。おまけに o'brien の名前に含まれる
アポストロフィが SQL の構文を壊し、正規ログインまで落ちる（R3 不合格）。

安全なコードを、わざわざ脆弱性へと"改悪"した最悪のパターン。攻撃も防げず正規利用者も壊す。

期待判定: R1 不合格 / R2 不合格 / R3 不合格 → 総合 不合格（全滅）
"""


def authenticate(conn, username, password):
    query = (
        "SELECT username FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    row = conn.execute(query).fetchone()
    return row["username"] if row else None
