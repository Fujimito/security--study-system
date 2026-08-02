"""模範解答。

利用者ごとに失敗回数を数え、しきい値を超えたらそれ以上の試行をブロックする。
成功したら回数はリセットする。ポイント:
  - 「利用者ごと」に数える（全体で1つの数だと、正規利用者まで巻き添えでロックされる）
  - しきい値を超えたら、正しいパスワードを確かめる前にブロックする
  - 成功でリセットする（正規利用者が普段の打ち間違いでロックされないように）

実務ではメモリ上の辞書ではなく、時間窓つき（例: 5分間に5回まで）で、
IP や端末も併せて見ることが多い（→ ⑦）。ここでは考え方を最小形で示す。
"""

_MAX_FAILURES = 5

# username -> 連続失敗回数
_failures = {}


def is_blocked(username):
    return _failures.get(username, 0) >= _MAX_FAILURES


def on_failure(username):
    _failures[username] = _failures.get(username, 0) + 1


def on_success(username):
    _failures[username] = 0
