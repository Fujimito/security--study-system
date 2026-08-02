"""模範解答。

「確認 → 減らす」を分割不可能（アトミック）にする。ロックで囲めば、
ある瞬間にこの区間へ入れるスレッドは1つだけになり、二重取得を防げる。

要点:
  - 「確認して、なければ何もしない・あれば減らす」を1つの不可分な操作にする
  - ロック（排他制御）はチェックの前から更新の後までを丸ごと囲む
    （チェックだけ／更新だけを囲んでも、すき間が残れば意味がない）

実務では DB の行ロックや、条件付き UPDATE（残数 > 0 の行だけ1減算し、
影響行数が1かを見る）、あるいはユニーク制約で二重を弾く、といった方法を使う。
"""

import threading
import time

_lock = threading.Lock()


def redeem(coupon):
    with _lock:
        if coupon["remaining"] > 0:
            time.sleep(0.005)      # すき間があってもロック内なので割り込まれない
            coupon["remaining"] -= 1
            return True
        return False
