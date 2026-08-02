"""模範解答。

「総当たりで突破された」= あるユーザーについて、しきい値以上の失敗が積み重なった
「後」に成功が記録されている、と定義する。

要点:
  - 失敗回数をユーザーごとに数える。
  - 成功を見た時点で、それまでの失敗回数がしきい値以上なら「突破された」と判定する。
    （成功の「前」に十分な失敗があったか、という順序が重要。成功後の失敗は無関係）
  - 失敗だけで成功していないユーザー（試行のみ）は突破されていない＝含めない。
  - 特定のユーザー名を決め打ちしない。しきい値と成功の有無で判定する。
"""

_FAILURE_THRESHOLD = 5


def find_compromised_accounts(logs):
    failures = {}
    compromised = set()
    for entry in logs:
        user = entry.get("user")
        if entry.get("success"):
            # この成功の「前」までに積み上がった失敗回数で判定する。
            if failures.get(user, 0) >= _FAILURE_THRESHOLD:
                compromised.add(user)
        else:
            failures[user] = failures.get(user, 0) + 1
    return sorted(compromised)
