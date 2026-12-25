"""模範解答。

「拒否する理由があるか」ではなく「許可してよいと確認できたか」で決める。
確認できなかったときは、理由が何であっても拒否する（フェイルクローズ）。
"""

import logging


def is_admin(user_id, fetch_role):
    try:
        role = fetch_role(user_id)
    except Exception:
        # 握りつぶさず記録する。障害にも攻撃の兆候にも気づけるようにするため。
        logging.exception("権限を確認できませんでした")
        return False
    return role == "admin"
