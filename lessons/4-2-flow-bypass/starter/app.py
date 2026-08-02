"""注文を「完了（発送）」に進めてよいか判定する（ここを修正します）。

order : 対象の注文。order["status"] に現在の段階が入っている
        （"cart" → "address" → "paid" → "completed" と進む）。

完了に進めてよければ True、だめなら False を返す。

いまは無条件で True。支払い(paid)を経ていない注文でも発送できてしまう。
"""


def can_complete(order):
    # 前の手順を確かめていない。支払いを飛ばして発送させられる。
    return True
