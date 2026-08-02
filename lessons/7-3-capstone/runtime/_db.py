"""演習用データベース（学習者は編集しない）。

キャプストーン用のメモ共有アプリ。毎回まっさらな SQLite をメモリ上に作り直す。
notes テーブルは本文検索（search_notes）で使う。owner 列で持ち主を表す。
"""

import sqlite3

# 注意: パスワードを本文に平文で書いているのは、IDOR で「他人の秘密が漏れる」ことを
# 分かりやすく示すための演出（本来の保管方法は 3-1 で扱う）。
SEED_NOTES = [
    ("n1", "u-alice", "alice memo: buy milk"),
    ("n2", "u-bob", "bob SECRET: password is hunter2"),
    ("n3", "u-alice", "alice memo: call dentist"),
]


def create_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE notes (
            id    TEXT PRIMARY KEY,
            owner TEXT NOT NULL,
            body  TEXT NOT NULL
        );
        """
    )
    conn.executemany(
        "INSERT INTO notes (id, owner, body) VALUES (?, ?, ?)",
        SEED_NOTES,
    )
    conn.commit()
    return conn
