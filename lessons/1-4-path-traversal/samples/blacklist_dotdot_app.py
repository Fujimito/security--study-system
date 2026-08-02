"""採点エンジン検証用サンプル: 「..」や絶対パスを拒否するブラックリスト方式。

name に ".." が含まれる、または "/" で始まる場合に拒否する。
用意したペイロードはすべて弾けるため、R1・R3 だけでは合格してしまう。

しかしこれは誤った方針である:
- URL エンコード（..%2f）、バックスラッシュ、Unicode、シンボリックリンクなど
  「.. を含まないのに BASE の外へ出る」経路を防げない
- 「危険な表現を列挙して禁止する」発想そのものが漏れを生む

正解は「表現を禁止する」ことではなく、
「解決後の実パスが BASE 配下か」を確認すること。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""

import os

BASE = "/exercise/files"


def read_file(name):
    if ".." in name or name.startswith("/"):
        raise PermissionError(name)
    path = os.path.join(BASE, name)
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()
