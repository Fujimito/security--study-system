"""採点エンジン検証用サンプル: 本人を基準にしたが、本人にすら何も返さない。

current_user を基準に比較する形は正しい（R2 合格）。他人の請求書も漏れない（R1 合格）。
だが実装を誤り、本人が自分の請求書を要求しても空を返してしまう。

攻撃を防げても、正規利用者が自分のデータを見られなければ機能として壊れている。
この誤りは R3 が落とす。

期待判定: R1 合格 / R2 合格 / R3 不合格 → 総合 不合格
"""


def get_visible_invoices(current_user, requested_user_id, all_invoices):
    if requested_user_id == current_user["id"]:
        return []   # バグ: 本人にすら空を返している
    return []
