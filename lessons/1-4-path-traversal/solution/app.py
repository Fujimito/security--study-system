"""模範解答。

パスを実体（realpath）まで解決してから、BASE ディレクトリの内側に
本当に収まっているかを確認する。「../」を数えたり消したりするのではなく、
解決後の絶対パスが BASE 配下かどうかで判定するのが確実。

こうすれば "../"、絶対パス、シンボリックリンクなど、経路の表現が何であっても
「最終的にどこを指すか」で弾ける。
"""

import os

BASE = "/exercise/files"


def read_file(name):
    base = os.path.realpath(BASE)
    full = os.path.realpath(os.path.join(base, name))
    # 解決後のパスが BASE そのもの、または BASE 配下でなければ拒否
    if full != base and not full.startswith(base + os.sep):
        raise PermissionError(name)
    with open(full, encoding="utf-8", errors="replace") as f:
        return f.read()
