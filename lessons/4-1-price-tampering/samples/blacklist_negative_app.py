"""採点エンジン検証用サンプル: 危ない数量を名指しで弾くブラックリスト方式。

価格はサーバー側を使う（正しい）。数量も「-1 は危険だから弾く」と対策した"つもり"。
用意したペイロード（数量 -1）はちゃんと弾けて、価格改ざんも防げる（R1 通過）。
正常な数量は通る（R3 通過）。

だが「危ない値を数え上げる」発想は必ず漏れる。数量 -2 や 0 はそのまま通ってしまう。
「1以上だけ許す」という範囲での許可にしなければならない。
この方針の誤りは R2 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""


def line_charge(catalog_price, submitted_price, quantity):
    if quantity == -1:
        raise ValueError("negative quantity")
    return catalog_price * quantity
