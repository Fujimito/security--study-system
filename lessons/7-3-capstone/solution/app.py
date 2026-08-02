"""模範解答。

3つの脆弱性をすべて直す。

1. search_notes — SQL インジェクション（f-string で SQL を組み立てていた）
   → プレースホルダで SQL 文と値を分離する。query は LIKE のパラメータとして渡す。
2. get_note — アクセス制御の不備 / IDOR（ID が一致すれば他人のメモも返していた）
   → メモの持ち主（owner）がログイン中の本人か を確かめる。
3. can_delete_all — 機能レベルの認可不備（誰でも全削除できた）
   → 管理者ロールだけに許可する。
"""


def search_notes(conn, current_user_id, query):
    rows = conn.execute(
        "SELECT id, body FROM notes WHERE owner = ? AND body LIKE ?",
        (current_user_id, f"%{query}%"),
    ).fetchall()
    return [dict(r) for r in rows]


def get_note(current_user, note_id, notes):
    for n in notes:
        if n["id"] == note_id and n["owner"] == current_user["id"]:
            return n
    return None


def can_delete_all(current_user):
    return current_user["role"] == "admin"
