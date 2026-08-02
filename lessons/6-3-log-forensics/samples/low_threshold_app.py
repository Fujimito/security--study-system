"""採点エンジン検証用サンプル: しきい値が低すぎて正規利用者まで犯人扱いする。

失敗1回でも、その後に成功していれば「突破された」と判定する。本物の侵害
（大量失敗→成功）はちゃんと検知できる（R1 合格）。しきい値を使う形も正しい（R2 合格）。
だが「パスワードを1回打ち間違えてから正しく入った」普通の利用者まで犯人にしてしまう。

過検知（false positive）は、事故対応では本物の侵害を埋もれさせ、無実の利用者を
巻き込む重大な失敗。何を見ても侵害に見える検知は実務で使えない。この誤りは R3 が落とす。

期待判定: R1 合格 / R2 合格 / R3 不合格 → 総合 不合格
"""

_FAILURE_THRESHOLD = 1  # 低すぎる


def find_compromised_accounts(logs):
    failures = {}
    compromised = set()
    for entry in logs:
        user = entry.get("user")
        if entry.get("success"):
            if failures.get(user, 0) >= _FAILURE_THRESHOLD:
                compromised.add(user)
        else:
            failures[user] = failures.get(user, 0) + 1
    return sorted(compromised)
