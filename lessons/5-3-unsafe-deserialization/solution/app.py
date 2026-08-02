"""模範解答。

信頼できない YAML には yaml.safe_load を使う。
safe_load は「素のデータ型（辞書・リスト・数値・文字列など）」だけを構築し、
Python オブジェクトの構築（!!python/object/... 等）を一切許さない。
だから埋め込まれたコードは実行されず、ただのエラーになる。

要点: パーサ／デシリアライザは「安全なモード」を選ぶ。
  - PyYAML: safe_load（load/unsafe_load/Loader=Loader は使わない）
  - pickle: 信頼できないデータに使わない（そもそも避ける）
  - JSON: 標準の json は安全（任意コードは走らない）
"""

import yaml


def parse_config(text):
    return yaml.safe_load(text)
