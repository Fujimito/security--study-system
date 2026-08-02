"""採点エンジン検証用サンプル: サーバー検証を始めたが、一部を検証し忘れた。

client_validated は正しく無視し、age はサーバーで検証している。だが username が
空でないかのチェックを忘れている。年齢の攻撃（age=5）は弾けるが、名前が空欄の登録は
素通りしてしまう。

「サーバーで検証している」ことと「必要な項目をすべて検証している」ことは別。
この抜けは R1（空欄の登録が通ってしまう）が落とす。

期待判定: R1 不合格 / R2 合格 / R3 合格 → 総合 不合格
"""


def validate_registration(data):
    age = data.get("age")
    if not isinstance(age, int) or age < 18:
        return False
    return True   # username の空チェックが抜けている
