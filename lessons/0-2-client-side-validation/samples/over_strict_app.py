"""採点エンジン検証用サンプル: サーバー検証はするが、ルールを取り違えて厳しすぎる。

client_validated を無視しサーバーで検証する形は正しい（R2 合格）。攻撃（未成年・空欄）も
弾ける（R1 合格）。だが年齢の下限を 18 ではなく 21 にしてしまっているため、20歳の正規の
利用者を誤って拒否する。

攻撃を防げても、正規利用者を締め出しては機能として成立しない。この誤りは R3 が落とす。

期待判定: R1 合格 / R2 合格 / R3 不合格 → 総合 不合格
"""


def validate_registration(data):
    username = data.get("username", "")
    age = data.get("age")
    if not username:
        return False
    if not isinstance(age, int) or age < 21:   # 18 のはずが 21 で厳しすぎ
        return False
    return True
