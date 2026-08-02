"""採点エンジン検証用サンプル: salt 無しの高速ハッシュ（SHA-256）。

一見「ハッシュ化したから安全」に見える。平文は保存されないので、DBを盗んでも
パスワードそのものは書かれていない（＝ R1 の平文検知は通過してしまう）。
ログインも正しく動く（R3 通過）。

だが致命的に弱い:
  - 汎用ハッシュは高速なので、GPU で毎秒数十億回の総当たりができる
  - salt が無いので、事前計算表（レインボーテーブル）で "hunter2" は一瞬で逆引きされる
  - 同じパスワードのユーザーは保存値も同じになり、使い回しが露見する

この「ハッシュしたつもり」を R2 で落とせないと、
最も危険な“間違った安心”を正解として教えてしまう。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""

import hashlib


def store_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, stored):
    return hashlib.sha256(password.encode()).hexdigest() == stored
