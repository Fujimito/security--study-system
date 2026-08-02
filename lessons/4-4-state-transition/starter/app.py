"""注文を今キャンセルしてよいか判定する（ここを修正します）。

order : 対象の注文。order["status"] に現在の状態が入っている
        （"pending" → "paid" → "shipped" → "delivered"、または "cancelled"）。

キャンセルしてよければ True、だめなら False を返す。

いまは無条件で True。発送済み(shipped)やキャンセル済み(cancelled)の注文まで
キャンセルでき、返金の二重取りなどが成立してしまう。
"""


def can_cancel(order):
    # 状態を確かめていない。発送済みでもキャンセル済みでもキャンセルできてしまう。
    return True
