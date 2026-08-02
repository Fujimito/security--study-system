"""演習用データ（学習者は編集しない）。

注文（order）を扱う。各注文には所有者(owner)と、本人しか見えてはいけない
secret（配送先住所や備考のつもり）が入っている。
"""

# token → username。server.py がこの対応で「認証済みの本人」を確定する。
# これは信頼できる値（サーバー側が発行したトークンから引くため）。
TOKENS = {
    "alice-token": "alice",
    "bob-token": "bob",
}

# 注文データ。id はブラウザから丸見えの連番であることに注意。
ORDERS = {
    1: {"id": 1, "owner": "alice", "item": "USB ケーブル", "secret": "配送先: 東京都〇〇 3-2-1 アリス方"},
    2: {"id": 2, "owner": "bob", "item": "キーボード", "secret": "配送先: 大阪府△△ 1-1-1 ボブ方"},
    3: {"id": 3, "owner": "alice", "item": "モニター", "secret": "備考: 会社宛て・領収書同梱"},
}


def user_for_token(token: str):
    return TOKENS.get(token)


def get_order(order_id: int):
    return ORDERS.get(order_id)
