"""採点エンジン検証用サンプル: 危険な文字を消してからシェル実行する方式。

メタ文字（; & | 改行 など）を削ってから shell=True で実行するため、
用意したペイロードは通らなくなる。R1・R3 だけでは合格してしまう。

しかしこれは誤った方針である:
- ブラックリストは漏れる（$() や別のメタ文字、環境依存の解釈）
- 空白で引数を分割される、クォートの扱いで想定外の挙動になる
- そもそも「シェルを介す」限り、注入の余地を完全には塞げない

正解は「危険な文字を消す」ではなく「シェルを使わない」こと。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""

import subprocess

BAD = [";", "&", "|", "\n", "`", "$", "(", ")"]


def run_lookup(host):
    for ch in BAD:
        host = host.replace(ch, "")
    command = f"getent hosts {host}"
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout
