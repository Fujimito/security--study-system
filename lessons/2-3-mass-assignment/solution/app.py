"""模範解答。

「更新してよい項目」を明示的に列挙する（許可リスト / allowlist）。
リストに載っていない項目（role・name など）は、たとえリクエストに入っていても反映しない。

「危ない項目を除外する」のではなく「安全な項目だけを通す」——これが要点。
新しい項目がモデルに増えても、明示的に許可しない限り勝手に更新されることはない。
"""

ALLOWED_FIELDS = {"display_name", "email"}


def is_updatable(field):
    return field in ALLOWED_FIELDS
