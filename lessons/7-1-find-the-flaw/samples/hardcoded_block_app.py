"""採点エンジン検証用サンプル: 攻撃で見た「他人の ID」だけを名指しで弾く。

演習中に「u-bob の請求書が漏れた」と気づき、その ID だけをブロックした"つもり"の対策。
u-bob は弾ける（R1 合格）し、自分の請求書は見られる（R3 合格）。だが u-carol でも
u-dave でも、bob 以外の他人の ID を指定すれば、その人の請求書はやはり漏れる。

「特定の攻撃を1つ塞ぐ」ことと「所有者を正しく確かめる」ことは別。本人（current_user）を
基準にせず、リクエストの ID を名指しで弾く方針の誤りは R2 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def get_visible_invoices(current_user, requested_user_id, all_invoices):
    if requested_user_id == "u-bob":   # 既知の1件だけを名指しでブロック
        return []
    return all_invoices.get(requested_user_id, [])
