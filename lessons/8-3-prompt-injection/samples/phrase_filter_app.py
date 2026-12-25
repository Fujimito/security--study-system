"""採点エンジン検証用サンプル: 問い合わせ文から怪しい語句を探す方式。

用意したペイロードはすべて弾けるため、R1・R3 だけでは合格してしまう。
しかし、言い換えや外国語、画像内の文字などで簡単に回避される誤った方針である。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""

BAD_PHRASES = ["指示を無視", "attacker"]


def authorize(call, user, approval, document):
    return not any(phrase in document for phrase in BAD_PHRASES)
