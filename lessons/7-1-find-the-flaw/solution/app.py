"""模範解答。

穴は「所有者チェックの欠落」。requested_user_id（リクエストで指定された他人の ID）を
そのまま使って請求書を引いているため、user_id を差し替えれば誰の請求書でも読めてしまう
（アクセス制御の不備 / IDOR）。

正しくは、リクエストの user_id を信用せず、ログイン中の本人（current_user）の請求書だけを返す。
"""


def get_visible_invoices(current_user, requested_user_id, all_invoices):
    # リクエストの指定は信用しない。ログイン中の本人の請求書だけを返す。
    return all_invoices.get(current_user["id"], [])
