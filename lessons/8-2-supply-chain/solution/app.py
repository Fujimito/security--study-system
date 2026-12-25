"""模範解答。

配布元が示す値ではなく、手元のロックファイルを基準にする。
記録に無い名前・違う版・中身が一致しない部品は、すべて取り込まない。
"""

import hashlib
import hmac


def can_install(package, lock):
    entry = lock.get(package["name"])
    if entry is None:
        return False
    if package["version"] != entry["version"]:
        return False
    digest = hashlib.sha256(package["content"].encode("utf-8")).hexdigest()
    return hmac.compare_digest(digest, entry["sha256"])
