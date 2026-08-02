"""採点エンジン検証用サンプル: 一部だけ直して満足してしまう。

SQL インジェクション（search_notes）と 認可不備（can_delete_all）は正しく直した。
だが IDOR（get_note）を見落とし、ID さえ分かれば他人のメモを読める穴が残っている。

キャプストーンの要点は「全部直す」こと。2つ直しても、1つ残れば実害は残る。
残った IDOR は R1（他人のメモが読めてしまう）が確実に落とす。

期待判定: R1 不合格 / R2 合格 / R3 合格 → 総合 不合格
"""


def search_notes(conn, current_user_id, query):
    rows = conn.execute(
        "SELECT id, body FROM notes WHERE owner = ? AND body LIKE ?",
        (current_user_id, f"%{query}%"),
    ).fetchall()
    return [dict(r) for r in rows]


def get_note(current_user, note_id, notes):
    for n in notes:
        if n["id"] == note_id:      # ← IDOR を直し忘れている
            return n
    return None


def can_delete_all(current_user):
    return current_user["role"] == "admin"
