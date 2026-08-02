"""模範解答。

キャンセルしてよいのは「まだ発送していない状態」だけ——pending か paid。
遷移してよい元の状態を "許可リスト" で明示する。

「危ない状態を弾く」（例: shipped と cancelled でなければ通す）のではなく、
「キャンセル可能な状態だけを通す」。こうすれば、後から状態が増えても
（例: delivered, refunding）、明示的に許可しない限り勝手にキャンセルされない。
"""

_CANCELLABLE = {"pending", "paid"}


def can_cancel(order):
    return order["status"] in _CANCELLABLE
