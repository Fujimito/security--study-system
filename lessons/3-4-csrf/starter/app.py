"""CSRF トークンを検証する（ここを修正します）。

expected_token  : サーバーがこのセッションに対して発行した、正しい CSRF トークン
                  （本人のページ内にだけ現れる。別サイトの攻撃者は知り得ない）。
submitted_token : リクエストに載ってきた CSRF トークン（X-CSRF-Token ヘッダ）。
                  攻撃者はこれを知らない／間違った値しか入れられない。

この操作を許してよければ True、拒否すべきなら False を返す。

いまは何も確認せず素通りさせている。セッションさえ有効なら、
CSRF トークンが無くても・間違っていても操作が通ってしまう。
"""


def check_csrf(expected_token, submitted_token):
    # 何も確認していない。別サイトからの偽造リクエストも通る。
    return True
