"""採点エンジン検証用サンプル: 3つとも塞いだが、SQLi 対策に余計なブラックリストを足した。

get_note の所有者チェックも、can_delete_all の管理者チェックも正しい。search_notes も
プレースホルダ化されており、これだけで SQL インジェクションは防げている。にもかかわらず
「念のため」とクォート除去を足してしまった。

攻撃はすべて防げる（R1 合格）。正常系も通る（R3 合格）。だが危険な文字を自力で除去する
方針は誤りで、正規データを壊すリスクを持ち込む（アポストロフィを含む検索が壊れる等）。
この不要かつ有害な手当ては R2 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def search_notes(conn, current_user_id, query):
    query = query.replace("'", "")   # 念のため（不要かつ有害）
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
