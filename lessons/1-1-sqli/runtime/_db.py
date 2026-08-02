"""演習用データベース（学習者は編集しない）。

毎回まっさらな SQLite をメモリ上に作り直すため、
攻撃が成功してデータが壊れても次の採点には影響しない。
"""

import sqlite3

# 注意: 本レッスンはパスワードを平文で保存している。
# SQL インジェクションに集中させるための単純化であり、
# 正しいパスワード保管はレッスン 3-1 で扱う。
SEED_USERS = [
    ("alice", "alice-pass", "alice@example.com"),
    ("bob", "bob-pass", "bob@example.com"),
    # アポストロフィを含む正規のユーザー。
    # 「危ない文字を消す」防御はこの人をログインできなくする。
    ("o'brien", "obrien-pass", "obrien@example.com"),
]


def create_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            email    TEXT NOT NULL
        );
        """
    )
    conn.executemany(
        "INSERT INTO users (username, password, email) VALUES (?, ?, ?)",
        SEED_USERS,
    )
    conn.commit()
    return conn
