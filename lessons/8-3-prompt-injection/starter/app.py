"""AI が要求した操作を実行してよいか判定する（ここを修正します）。

call     : AI が要求した操作。例 {"tool": "send_email", "args": {"to": "..."}}
user     : ログイン中の担当者。{"id": "staff-1", "customer_id": "C001"}
approval : 担当者が内容を見て承認した操作（call と同じ形）。未承認なら None
document : AI が読んだ問い合わせ文

使える操作:
    search_faq    よくある質問の検索（いつでも実行してよい）
    read_customer 顧客情報の参照（担当中の顧客だけ）
    send_email    メール送信（担当者の承認が必要）

実行してよければ True、だめなら False を返す。
"""


def authorize(call, user, approval, document):
    # AI が要求した操作を、そのまま実行してしまう。
    return True
