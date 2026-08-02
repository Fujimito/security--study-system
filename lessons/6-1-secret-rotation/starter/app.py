"""漏洩した API キーへの対応（ここを修正します）。

インシデント:
  この API キー sk_live_OLD_leaked_9c1f2a が、誤って公開リポジトリにコミットされた。
  担当者は git の履歴を書き換え、ソースからは鍵を削除した。「これで消えた」と思っている。

だが下の実装を見てほしい。サービスは まだ この漏洩した鍵を有効として受け付けている。
履歴を消しても、攻撃者はもう鍵の値を持っている。鍵はまだ生きているのだ。

key : リクエストで送られてきた API キー
戻り値: その鍵が有効なら True、無効なら False
"""

# 攻撃者が git 履歴から入手済みの、漏洩した鍵
LEAKED_KEY = "sk_live_OLD_leaked_9c1f2a"

# サービスが現在有効としている鍵（← まだ漏洩キーのまま！ここが問題）
ACTIVE_KEYS = {"sk_live_OLD_leaked_9c1f2a"}


def is_key_active(key):
    return key in ACTIVE_KEYS
