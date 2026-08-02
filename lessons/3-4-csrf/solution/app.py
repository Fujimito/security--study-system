"""模範解答。

「セッションに紐づく正しい CSRF トークンが、リクエストにも載っているか」を確かめる。
別サイトの攻撃者はこのトークンを読めないので、一致させられない＝偽造リクエストを弾ける。

ポイント:
  - 提出トークンと、そのセッションの正解トークンが「一致する」ことを要求する
    （「入っているか」ではなく「正しいか」。空や適当な値は拒否）
  - 比較はタイミング攻撃を避けるため定数時間で（hmac.compare_digest）
  - 空トークンは無条件で拒否する
"""

import hmac


def check_csrf(expected_token, submitted_token):
    if not expected_token or not submitted_token:
        return False
    return hmac.compare_digest(expected_token, submitted_token)
