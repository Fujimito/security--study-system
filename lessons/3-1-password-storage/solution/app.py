"""模範解答。

パスワードは「二度と元に戻せない」形で保存する。ポイントは3つ:
  1. パスワード専用の低速ハッシュ（KDF）を使う — ここでは stdlib の PBKDF2。
     総当たり／レインボーテーブルに時間がかかるよう、あえて遅くしてある。
  2. ユーザーごとにランダムな salt を付ける — 同じパスワードでも保存値が変わり、
     使い回しや事前計算表（レインボーテーブル）を無力化する。
  3. 照合は保存値から salt を取り出して同じ計算をやり直し、定数時間で比較する。

実務では bcrypt / scrypt / Argon2 を使うことが多い（→ ⑦）。ここでは追加の依存なしで
同じ考え方を示すため PBKDF2 を使っている。
"""

import hashlib
import hmac
import os

_ITERATIONS = 200_000


def store_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    # salt も一緒に保存する（秘密ではない。照合時に必要なだけ）。
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password, stored):
    salt_hex, digest_hex = stored.split("$")
    salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    # タイミング攻撃を避けるため定数時間比較。
    return hmac.compare_digest(digest.hex(), digest_hex)
