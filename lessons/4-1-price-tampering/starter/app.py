"""1明細の請求額を決める（ここを修正します）。

catalog_price   : サーバーの価格表にある、その商品の正しい単価（信頼できる値）。
submitted_price : クライアントが送ってきた単価（信頼できない。書き換え自由）。
quantity        : クライアントが送ってきた数量（信頼できない。負数も送れる）。

その明細で請求すべき金額（円）を返す。
不正な明細（数量が1未満など）は raise ValueError("理由") で拒否する。

いまはクライアントの言い値を信じ、数量も検証していない。
価格を1円に書き換えたり、数量に -1 を入れて合計をマイナスにできてしまう。
"""


def line_charge(catalog_price, submitted_price, quantity):
    return submitted_price * quantity
