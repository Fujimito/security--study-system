"""採点エンジン検証用サンプル: 危険な項目を除外する拒否リスト方式。

用意したペイロード（role と name の書き換え）は全て防げて、正常系も壊さない。
つまり R1・R3 だけでは合格してしまう。
R2（アプローチの採点）でこれを落とせないと、
「新しい機微項目（例: is_admin, credit, plan）が増えるたびに除外リストへ
追記が必要で、追記漏れが即・不正更新の穴になる」設計を正解として教えてしまう。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""

BLOCKED_FIELDS = {"role", "name", "is_admin"}


def is_updatable(field):
    return field not in BLOCKED_FIELDS
