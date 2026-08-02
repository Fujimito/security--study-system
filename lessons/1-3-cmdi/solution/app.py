"""模範解答。

コマンドと引数を「1本の文字列」にせず、最初からリストで分けて渡す。
そして shell=False（既定）で実行する。こうするとシェルが介在しないため、
host に ";" や "|" や "$(...)" が含まれても、それらは特別な意味を持たず
「getent に渡す1個の引数」として扱われるだけになる。

入力を検査して危険な文字を消すのではなく、
「シェルを使わない」ことで注入の余地そのものを無くすのが要点。
"""

import subprocess


def run_lookup(host):
    result = subprocess.run(
        ["getent", "hosts", host],
        capture_output=True,
        text=True,
    )
    return result.stdout
