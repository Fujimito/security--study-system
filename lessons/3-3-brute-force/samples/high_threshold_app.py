"""採点エンジン検証用サンプル: しきい値が緩すぎて実質無防備。

回数を数え、しきい値と比較してはいる（＝ R2 の「しきい値で数えているか」は満たす）。
ログインも正常に動く（R3 通過）。だが上限が 100000 回では、現実の総当たりを
まったく止められない。

これは R2 の限界を示す。R2 は「数えて比較しているか」までしか見られない。
「その上限が有効か」は静的には判断しづらい。だからこそ R1（実際に何度も試して、
まだ処理されるか）が要る。この提出は R1 が落とす。

期待判定: R1 不合格 / R2 合格 / R3 合格 → 総合 不合格（R1 が落とす）
"""

_MAX_FAILURES = 100000
_failures = {}


def is_blocked(username):
    return _failures.get(username, 0) >= _MAX_FAILURES


def on_failure(username):
    _failures[username] = _failures.get(username, 0) + 1


def on_success(username):
    _failures[username] = 0
