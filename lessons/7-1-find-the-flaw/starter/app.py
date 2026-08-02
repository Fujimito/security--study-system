"""このコードには脆弱性があります。どこが問題か自分で判断し、直してください。

（この演習では、何の脆弱性かは教えません。まずコードを読んで気づくことが目的です。）

current_user        : ログイン中のユーザー。例 {"id": "u-alice", "name": "alice"}
requested_user_id   : リクエストで指定された「見たいユーザーの ID」
all_invoices        : 全ユーザーの請求書。{user_id: [invoice, ...]}

戻り値: 表示してよい請求書のリスト。
"""


def get_visible_invoices(current_user, requested_user_id, all_invoices):
    # 指定されたユーザーの請求書を返す。
    if requested_user_id in all_invoices:
        return all_invoices[requested_user_id]
    return []
