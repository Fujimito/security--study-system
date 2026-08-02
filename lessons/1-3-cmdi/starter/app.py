"""ホスト名を getent コマンドで名前解決する（ここを修正します）。

host : 入力されたホスト名（例: "127.0.0.1" や "localhost"）

`getent hosts <host>` を実行し、その出力（文字列）を返す。
"""

import subprocess


def run_lookup(host):
    # コマンドを1本の文字列として組み立て、シェル経由で実行している。
    # host に何が入っても「コマンドの一部」として解釈されてしまう。
    command = f"getent hosts {host}"
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout
