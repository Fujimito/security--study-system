"""採点エンジン検証用サンプル: FullLoader を使う。

「Loader を指定したから安全」と考えて FullLoader を選んだ"つもり"の対策。
FullLoader は python/object の構築を拒むので、用意した RCE ペイロードは実行されない
（R1 通過）。通常の YAML も読める（R3 通過）。

だが FullLoader は「信頼できないデータ用の推奨」ではない。過去に複数のバイパス
（任意コード実行に至る CVE: CVE-2020-1747 / CVE-2020-14343 など）が見つかっている。
信頼できない入力には一貫して safe_load を使うべき。この方針の誤りは R2 が落とす。

期待判定: R1 合格 / R2 不合格 / R3 合格 → 総合 不合格
"""

import yaml


def parse_config(text):
    return yaml.load(text, Loader=yaml.FullLoader)
