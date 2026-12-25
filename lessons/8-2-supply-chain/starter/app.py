"""外部の部品を取り込んでよいか判定する（ここを修正します）。

package : 配布元から届いた部品
    {"name": 名前, "version": 版, "content": 中身（文字列）,
     "checksum": 配布元が示す SHA-256}
lock    : 導入時に確認して手元に記録したロックファイル
    {"drone-map": {"version": "2.1.0", "sha256": "..."}, ...}

取り込んでよければ True、だめなら False を返す。
"""

import hashlib


def can_install(package, lock):
    # チェックサムは確認している……が、比べる相手は誰が用意した値だろう？
    digest = hashlib.sha256(package["content"].encode("utf-8")).hexdigest()
    return digest == package["checksum"]
