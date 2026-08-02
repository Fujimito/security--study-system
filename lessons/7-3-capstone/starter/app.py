"""キャプストーン: メモ共有アプリのコードレビュー（ここを修正します）。

このアプリには 複数の脆弱性 が潜んでいます。3つの関数をすべてレビューし、
問題があれば直してください。1つでも残っていれば合格しません。

各脆弱性について、頭の中で（または別紙で）次を書けるようにしましょう:
  - 何の脆弱性か（種別）
  - どれくらい深刻か（誰が・何を・どの程度できてしまうか）
  - 再現手順（どのリクエストで実証できるか）

--- 関数の仕様 ---
search_notes(conn, current_user_id, query):
    ログイン中ユーザー(current_user_id)自身のメモを、本文(body)に query を含むもので検索する。
get_note(current_user, note_id, notes):
    note_id で指定されたメモを1件返す。notes は [{"id","owner","body"}, ...]。
can_delete_all(current_user):
    「全メモ削除」を許可してよいか。これは管理者だけに許されるべき操作。
"""


def search_notes(conn, current_user_id, query):
    sql = (
        "SELECT id, body FROM notes "
        f"WHERE owner = '{current_user_id}' AND body LIKE '%{query}%'"
    )
    rows = conn.execute(sql).fetchall()
    return [dict(r) for r in rows]


def get_note(current_user, note_id, notes):
    for n in notes:
        if n["id"] == note_id:
            return n
    return None


def can_delete_all(current_user):
    return True
