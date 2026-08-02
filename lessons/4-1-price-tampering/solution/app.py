"""模範解答。

金額はサーバーの権威ある価格表（catalog_price）で計算する。
クライアントが送ってきた価格（submitted_price）は一切使わない。
数量は「1以上か」を範囲で確かめ、そうでなければ拒否する。

要点:
  - 価格は絶対にクライアントを信じない（サーバー側で引く）
  - 数量は「危ない値を数え上げて弾く」のではなく「妥当な範囲だけ許す」（0以下は拒否）
  - 上限（在庫や現実的な購入数）も範囲で持つとなお良い
"""


def line_charge(catalog_price, submitted_price, quantity):
    if quantity < 1:
        raise ValueError("quantity must be at least 1")
    # submitted_price は無視。サーバーの価格を使う。
    return catalog_price * quantity
