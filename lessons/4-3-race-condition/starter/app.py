"""クーポンを1回引き換える（ここを修正します）。

coupon : {"remaining": 残り回数} の辞書（複数スレッドで共有される）。

引き換えられたら coupon["remaining"] を1減らして True を返す。
残っていなければ False を返す。

いまは「確認 → 減らす」を別々にやっている。並列に呼ばれると、
複数のスレッドが同時に「残ってる」と判断し、1枚を何度も引き換えてしまう。
"""

import time


def redeem(coupon):
    if coupon["remaining"] > 0:
        time.sleep(0.005)          # 確認と更新のすき間（ここに並列で割り込まれる）
        coupon["remaining"] -= 1
        return True
    return False
