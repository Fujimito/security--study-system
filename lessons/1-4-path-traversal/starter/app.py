"""公開ファイルを名前で読み出す（ここを修正します）。

name : 閲覧したいファイル名（例: "report.txt"）

files/ ディレクトリの中のファイルを読んで内容を返す。
読めない場合は FileNotFoundError、許可されない場合は PermissionError を送出する。
"""

import os

BASE = "/exercise/files"


def read_file(name):
    # BASE と name をつなげてそのまま開いている。
    # name に "../" や絶対パスが入ると、BASE の外のファイルも開けてしまう。
    path = os.path.join(BASE, name)
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()
