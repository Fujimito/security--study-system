"""アップロードされた YAML 設定を読み込む（ここを修正します）。

text : ユーザーが送ってきた YAML 文字列（信頼できない）。

読み込んだ結果（辞書など）を返す。

いまは yaml.unsafe_load を使っている。YAML に埋め込まれた
!!python/object/apply:... を実行してしまい、任意コード実行（RCE）になる。
"""

import yaml


def parse_config(text):
    # 危険: 信頼できない入力に unsafe_load を使うと、埋め込まれたコードが実行される。
    return yaml.unsafe_load(text)
